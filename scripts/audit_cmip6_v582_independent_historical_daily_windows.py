"""v5.82 strict calendar/source-integrity preflight for new Historical daily blocks.

No climate experiment or correction is run. This only checks whether an
externally exported Historical-native daily TAS cohort can legitimately
support separate contiguous correction-fit and validation windows.

Required inputs are source-exported files/metadata, NOT existing sparse
2005–2014 frozen-checkpoint selection data. The only accepted windows:
1960–1969 CALIBRATION and 1970–1979 HOLDOUT; both precede the frozen
1980–2004 training years and 2005–2014 checkpoint-selection years.
This backwards-Historical sampling is a methodological limitation and
is not a prospective chronological validation.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
import numpy as np

STATUS="v582_INDEPENDENT_PRE1980_CONTIGUOUS_HISTORICAL_NATIVE_SOURCE_PREFLIGHT_ONLY"
CALIBRATION=(1960,1969)
HOLDOUT=(1970,1979)
FORBIDDEN_YEARS=tuple(range(1980,2015))
CALENDARS={"AWI":"proleptic_gregorian","BCC":"noleap","CAMS":"gregorian"}
MEMBERS={"AWI":"r1i1p1f1","BCC":"r1i1p1f1","CAMS":"r2i1p1f1"}

def sha256(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda:f.read(1<<20),b""):h.update(block)
    return h.hexdigest()

def native_days(start,end,calendar):
    """Exact ISO dates, including or excluding leap days per source calendar."""
    import cftime
    if calendar=="proleptic_gregorian":
        cls=cftime.DatetimeProlepticGregorian
    elif calendar in ("gregorian","standard"):
        cls=cftime.DatetimeGregorian
    elif calendar in ("noleap","365_day"):
        cls=cftime.DatetimeNoLeap
    else:raise ValueError("Unknown native GCM calendar")
    left=cls(start,1,1);right=cls(end+1,1,1)
    startn=cftime.date2num(left,"days since 1850-01-01",calendar=calendar)
    endn=cftime.date2num(right,"days since 1850-01-01",calendar=calendar)
    days=cftime.num2date(np.arange(int(startn),int(endn)), "days since 1850-01-01",
                        calendar=calendar,only_use_cftime_datetimes=True)
    return np.array([f"{d.year:04d}-{d.month:02d}-{d.day:02d}" for d in days])

def verify(gcm,calibration_file,holdout_file,source_metadata_file,out):
    if gcm not in CALENDARS:raise ValueError("Only original AWI/BCC/CAMS model sources")
    metadata=json.loads(Path(source_metadata_file).read_text())
    if metadata.get("GCM")!=gcm or metadata.get("experiment")!="historical":
        raise ValueError("Source identity/experiment mismatch: no SSP data permitted")
    if metadata.get("native_calendar")!=CALENDARS[gcm]:
        raise ValueError("Source native calendar mismatch")
    if metadata.get("source_member_id")!=MEMBERS[gcm] or metadata.get("grid_label")!="gn":
        raise ValueError("Unexpected native GCM member/grid")
    # Source store identity must be tied to an immutable catalog and never
    # replaced by an arbitrarily named local file.
    if (not metadata.get("source_catalog_sha256") or
        not metadata.get("source_store") or
        "/historical/" not in metadata["source_store"] or
        "/day/tas/" not in metadata["source_store"] or
        not metadata.get("source_store_contains_only_historical_TAS")):
        raise ValueError("Unverified historical native daily source")
    manifests=[]
    gridshape=None;latitudes=None;longitudes=None
    for label,path,(start,end) in [
      ("correction_fit",calibration_file,CALIBRATION),
      ("untouched_validation",holdout_file,HOLDOUT)]:
        with np.load(path,allow_pickle=False) as z:
            required={"native_dates","daily_TAS_K","latitude_degrees",
                      "longitude_east_degrees","source_id"}
            if not required.issubset(set(z.files)):
                raise ValueError("Missing native daily source/evidence fields")
            dates=np.asarray(z["native_dates"]).astype("U10")
            tas=np.asarray(z["daily_TAS_K"])
            lat=np.asarray(z["latitude_degrees"])
            lon=np.asarray(z["longitude_east_degrees"])
            g=np.asarray(z["source_id"]).item()
            if g!=gcm:raise ValueError("Cross-GCM source contamination")
        expected=native_days(start,end,CALENDARS[gcm])
        if not np.array_equal(dates,expected):
            raise ValueError(f"{label}: duplicate, missing, unsorted or wrong calendar days")
        if tas.ndim!=3 or tas.shape[0]!=len(dates) or tas.shape[1:]!=(len(lat),len(lon)):
            raise ValueError("Native TAS arrays must contain full contiguous daily 3D fields")
        if not np.isfinite(tas).all() or not 150.<float(tas.min())<=float(tas.max())<350.:
            raise ValueError("Invalid Kelvin Historical native source")
        if (lat.ndim!=1 or lon.ndim!=1 or not np.isfinite(lat).all()
                or not np.isfinite(lon).all() or len(np.unique(lat))!=len(lat)
                or len(np.unique(lon))!=len(lon)):
            raise ValueError("Invalid geographic source coordinates")
        if gridshape is None:
            gridshape=tas.shape[1:];latitudes=lat.copy();longitudes=lon.copy()
        if (tas.shape[1:]!=gridshape or not np.array_equal(lat,latitudes)
                or not np.array_equal(lon,longitudes)):
            raise ValueError("Calibration and untouched validation must share native grid and exact coordinates")
        years=np.array([int(date[:4]) for date in dates])
        if any(int(year) in FORBIDDEN_YEARS for year in years):
            raise ValueError("Overlaps existing frozen train/selection years")
        manifests.append({"role":label,"years":[start,end],"daily_source_days":len(dates),
                          "source_file_sha256":sha256(path),
                          "native_first_day":dates[0],"native_last_day":dates[-1],
                          "common_native_shape":list(gridshape),
                          "latitude_sha256":hashlib.sha256(lat.tobytes()).hexdigest(),
                          "longitude_sha256":hashlib.sha256(lon.tobytes()).hexdigest()})
    d={
      "status":STATUS,"GCM":gcm,"original_source_CI_completed":False,
      "historical_source_metadata_sha256":sha256(source_metadata_file),
      "historical_source_catalog_sha256":metadata["source_catalog_sha256"],
      "native_calendar":CALENDARS[gcm],
      "calibration_source_years":list(CALIBRATION),
      "untouched_validation_years":list(HOLDOUT),
      "prior_frozen_training_years":[1980,2004],
      "prior_checkpoint_selection_years":[2005,2014],
      "neither_block_used_in_original_training_or_checkpoint_selection":True,
      "both_blocks_before_original_training_years":True,
      "chronological_forward_transfer_claimed":False,
      "heldout_future_SSP_outcomes_opened":False,
      "correction_parameters_fit":False,
      "forecast_model_evaluated":False,
      "source_files":manifests,
      "limitations":"Source coverage preflight only. Earlier pre-training decades are not temporally representative of future warming. Verification of provenance needs immutable catalog/source export and Original Historical checkpoints."
    }
    target=Path(out)
    if target.exists():raise FileExistsError("Refuse overwrite of source preflight manifest")
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(d,indent=2)+"\n")
    return d

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--gcm",choices=tuple(CALENDARS),required=True)
    for key in ("calibration-file","holdout-file","source-metadata-file","output"):
        p.add_argument("--"+key,required=True)
    a=p.parse_args()
    print(json.dumps(verify(a.gcm,a.calibration_file,a.holdout_file,
                             a.source_metadata_file,a.output),indent=2))
