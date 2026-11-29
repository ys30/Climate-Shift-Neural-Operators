"""E1 v5.68: leakage-safe, native-grid event-day threshold sensitivity kernel.

Pure NumPy routines; no future-target data in threshold selection. This is
an ANALYSIS COMPONENT, not a claim of a successful v5.68 climate experiment.
Input temperature arrays must be original archived source forecasts.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Sequence
import numpy as np

@dataclass(frozen=True)
class OperatingPoint:
    tp: float
    fp: float
    fn: float
    tn: float

    @property
    def recall(self) -> float:
        return self.tp / (self.tp + self.fn) if self.tp + self.fn else float("nan")

    @property
    def fpr(self) -> float:
        return self.fp / (self.fp + self.tn) if self.fp + self.tn else float("nan")

    @property
    def precision(self) -> float:
        return self.tp / (self.tp + self.fp) if self.tp + self.fp else float("nan")


def qualifying_event_days(exceedance: np.ndarray, min_days: int = 3) -> np.ndarray:
    """Return all days belonging to >=min_days consecutive exceeding days.

    Time dimension is axis 0; grid shape follows. Events must never wrap
    between years or between independently evaluated 91-day windows.
    """
    v = np.asarray(exceedance, dtype=bool)
    if v.ndim < 1 or min_days < 1:
        raise ValueError("expected time-first array and positive run length")
    out = np.zeros_like(v, dtype=bool)
    # Run lengths ending at each time: vectorized over native grid.
    lengths = np.zeros(v.shape[1:], dtype=np.int32)
    for t in range(v.shape[0]):
        lengths = np.where(v[t], lengths + 1, 0)
        if np.any(lengths >= min_days):
            for k in range(min_days):
                out[t-k] |= lengths >= min_days
    # Extend qualifying runs forward, including runs already >=min_days.
    for t in range(1, len(v)):
        out[t] |= out[t-1] & v[t]
    return out


def event_confusion(
    reference_tas: np.ndarray,
    forecast_tas: np.ndarray,
    reference_threshold: np.ndarray,
    latitudes_degrees: np.ndarray,
    *,
    offset_kelvin: float = 0.0,
    min_days: int = 3,
) -> OperatingPoint:
    """Area-weighted qualified event-day confusion, no time interpolation.

    [time,latitude,longitude] arrays, with threshold broadcastable to TAS.
    Monthly Historical threshold must already be mapped to each target day.
    """
    ref = np.asarray(reference_tas, dtype=np.float64)
    pred = np.asarray(forecast_tas, dtype=np.float64)
    th = np.asarray(reference_threshold, dtype=np.float64)
    lat = np.asarray(latitudes_degrees, dtype=np.float64)
    if ref.ndim != 3 or pred.shape != ref.shape or lat.shape != (ref.shape[1],):
        raise ValueError("expected original [day,latitude,longitude] grids")
    if ref.shape[0] != 91:
        raise ValueError("source replay requires original 91-day summer")
    if not np.all(np.isfinite(ref)) or not np.all(np.isfinite(pred)) or not np.all(np.isfinite(th)):
        raise ValueError("missing values require explicit source-level handling")
    if not np.all(np.isfinite(lat)) or np.any(np.abs(lat) > 90):
        raise ValueError("invalid latitude grid")
    if not np.isfinite(offset_kelvin):
        raise ValueError("invalid threshold offset")
    if not np.all(np.isfinite(np.broadcast_to(th, ref.shape))):
        raise ValueError("invalid historical threshold broadcast")
    weights = np.cos(np.deg2rad(lat))[None, :, None]
    ref_hot = qualifying_event_days(ref > th, min_days=min_days)
    pred_hot = qualifying_event_days((pred + offset_kelvin) > th, min_days=min_days)
    def count(mask: np.ndarray) -> float:
        return float(np.sum(mask * weights, dtype=np.float64))
    return OperatingPoint(
        tp=count(ref_hot & pred_hot), fp=count(~ref_hot & pred_hot),
        fn=count(ref_hot & ~pred_hot), tn=count(~ref_hot & ~pred_hot),
    )


def assert_nonoverlapping_dates(train_dates: Sequence[str], calibration_dates: Sequence[str],
                                historical_test_dates: Sequence[str], future_dates: Sequence[str]) -> None:
    splits = [set(x) for x in (train_dates, calibration_dates, historical_test_dates, future_dates)]
    if any(not x for x in splits):
        raise ValueError("all four time partitions must be non-empty")
    for i in range(len(splits)):
        for j in range(i + 1, len(splits)):
            if splits[i] & splits[j]:
                raise ValueError("LEAKAGE: split dates overlap")
    if max(splits[0]) >= min(splits[1]) or max(splits[1]) >= min(splits[2]):
        raise ValueError("Historical splits must be chronological")


def select_historical_offset(
    offsets: Sequence[float],
    historical_points: Sequence[OperatingPoint],
    *,
    fpr_budget: float
) -> tuple[float, OperatingPoint]:
    """Calibrate ONLY on Historical points supplied by caller.

    Caller must independently validate provenance, splits and source checksums.
    No fallback: a budget without feasible candidates is a BLOCKED result.
    """
    if len(offsets) == 0 or len(offsets) != len(historical_points):
        raise ValueError("offset and operating-point grid mismatch")
    if not np.isfinite(fpr_budget) or not 0 <= fpr_budget <= 1:
        raise ValueError("invalid FPR budget")
    viable = []
    for offset, op in zip(offsets, historical_points):
        if not np.isfinite(offset) or not np.isfinite(op.recall) or not np.isfinite(op.fpr):
            raise ValueError("non-finite calibration metrics")
        if op.fpr <= fpr_budget:
            viable.append((float(offset), op))
    if not viable:
        raise ValueError("BLOCKED: no Historical offset meets FPR budget")
    # Max Recall, then smallest absolute change, then lower FPR, then offset.
    return sorted(viable, key=lambda item: (-item[1].recall, abs(item[0]),
                                           item[1].fpr, item[0]))[0]


def assert_calibration_not_checkpoint_selected(
    calibration_years: Sequence[int],
    historical_training_years: Sequence[int],
    checkpoint_selection_years: Sequence[int],
) -> None:
    """Fail closed when reusing original train/validation years for calibration.

    Original AWI/BCC/CAMS frozen FNOs trained on 1980–2004 and selected
    checkpoints using 2005–2014. A new threshold calibration requires a
    source-proven, independent Historical window not touched by either.
    """
    sets = [set(years) for years in (
        calibration_years, historical_training_years, checkpoint_selection_years
    )]
    if any(not vals for vals in sets):
        raise ValueError("Calibration provenance requires explicit nonempty year sets")
    if any(not isinstance(year, (int, np.integer)) or isinstance(year, (bool, np.bool_))
           or not 1850 <= year <= 2100 for vals in sets for year in vals):
        raise ValueError("Year provenance must use four-digit native calendar years")
    if sets[0] & sets[1]:
        raise ValueError("LEAKAGE: calibration overlaps original model training")
    if sets[0] & sets[2]:
        raise ValueError("LEAKAGE: calibration overlaps original checkpoint selection")
    if sets[1] & sets[2]:
        raise ValueError("Invalid original model training/checkpoint selection provenance")
