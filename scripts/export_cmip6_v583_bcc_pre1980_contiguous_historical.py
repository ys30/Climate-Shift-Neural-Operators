"""v5.83 real BCC pre-1980 Historical-only full-daily TAS source export.

Native noleap calendar, source catalog pinned to earlier v5.1 successful
Historical export; 1960-1969 correction-fit and 1970-1979 untouched
Historical validation. No fitting, no forecasts, no SSP access.
The decades are earlier than original frozen training and are NOT
prospective chronological validation.
"""
from __future__ import annotations
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from scripts.audit_cmip6_bcc_regional_pairs import get_model
from scripts.audit_cmip6_awi_daily_pairs import contiguous_span
from scripts.audit_cmip6_v582_independent_historical_daily_windows import (
    native_days,verify,sha256
)

STATUS="v583_BCC_ACTUAL_PRE1980_NATIVE_HISTORICAL_DAILY_CALIBRATION_HOLDOUT_SOURCE_ONLY"

def extract(manifest,previous_historical_json,output_dir):
    import fsspec,xarray as xr,cftime
    old=json.loads(Path(previous_historical_json).read_text())
    catalog=json.loads(Path(manifest).read_text())
    src=get_model(catalog)["historical"]["store"]
    if (old.get("status")!="v51_bcc_historical_only_noleap_native_pairs_verified_no_training"
        or old.get("source")!=src or
        old.get("source_catalog_sha256")!=catalog["catalog_sha256"] or
        old.get("native_grid_shape")!=[23,23] or
        old.get("member_id")!="r1i1p1f1" or old.get("grid_label")!="gn" or
        not src.startswith("gs://cmip6/") or
        "/BCC-CSM2-MR/" not in src or
        "/historical/" not in src or "/day/tas/" not in src):
        raise ValueError("Original source is not the fixed v5.1 verified BCC Historical catalog")
    root=Path(output_dir)
    if root.exists():raise FileExistsError("Refuse overwrite of BCC source-native evidence")
    ds=xr.open_zarr(fsspec.get_mapper(src,anon=True,token="anon"),
                    consolidated=True,decode_times=False,chunks=None,mask_and_scale=True)
    try:
        tas=ds["tas"]
        if tas.attrs.get("units")!="K" or set(tas.dims)!={"time","lat","lon"}:
            raise ValueError("Not native Historical daily Kelvin TAS")
        la=np.asarray(ds["lat"].values,dtype=float)
        lo=np.asarray(ds["lon"].values,dtype=float)%360
        ilat=contiguous_span(la,25.,50.)
        ilon=contiguous_span(lo,235.,260.)
        lat=la[ilat];lon=lo[ilon]
        if (len(lat),len(lon))!=(23,23) or not np.allclose(
            [lat.min(),lat.max()],old["regional_latitude_bounds"],atol=1e-8) or not np.allclose(
            [lon.min(),lon.max()],old["regional_east_longitude_bounds"],atol=1e-8):
            raise ValueError("BCC original verified grid geometry mismatch")
        t=ds["time"]
        calendar=str(t.attrs.get("calendar",t.encoding.get("calendar","standard")))
        if calendar not in ("noleap","365_day"):
            raise ValueError("BCC native Historical must use noleap days")
        units=str(t.attrs.get("units",""))
        if "days since" not in units:raise ValueError("Native CF day units missing")
        numeric=np.asarray(t.values,dtype=float)
        if numeric.ndim!=1 or not np.all(np.diff(numeric)>0):
            raise ValueError("Nonmonotonic original native Historical time")
        regions=[]
        for role,(start,end),fname in [
            ("correction_fit",(1960,1969),"BCC_1960_1969_historical_native_daily_TAS.npz"),
            ("untouched_validation",(1970,1979),"BCC_1970_1979_historical_native_daily_TAS.npz")
        ]:
            expected=native_days(start,end,"noleap")
            left=cftime.date2num(cftime.DatetimeNoLeap(start,1,1),units,calendar=calendar)
            right=cftime.date2num(cftime.DatetimeNoLeap(end+1,1,1),units,calendar=calendar)
            # Daily CF numeric times may carry a constant non-midnight
            # timestamp (e.g. 12:00), even when their native dates are
            # precisely consecutive. Decode original calendar *dates*
            # instead of demanding numeric equality to midnight.
            i=int(np.searchsorted(numeric,left))
            if i and i<len(numeric):
                earlier=float(numeric[i-1])
                if earlier>=left and earlier<left+1:
                    i-=1
            j=i+len(expected)
            index=numeric[i:j]
            native=cftime.num2date(index,units,calendar=calendar,
                only_use_cftime_datetimes=True)
            actual=np.asarray([f"{v.year:04d}-{v.month:02d}-{v.day:02d}"
                for v in native],dtype="U10")
            delta=np.diff(index)
            if (len(index)!=len(expected) or
                not np.array_equal(actual,expected) or
                not np.allclose(delta,1.,rtol=0,atol=1e-7)):
                info={
                    "role":role,"requested_dates":[expected[0],expected[-1]],
                    "available_CF_time_count":int(len(numeric)),
                    "source_start":str(cftime.num2date(numeric[0],units,calendar=calendar)),
                    "source_end":str(cftime.num2date(numeric[-1],units,calendar=calendar)),
                    "actual_count":len(actual),
                    "actual_first":actual[0] if len(actual) else None,
                    "actual_last":actual[-1] if len(actual) else None,
                    "first_wrong_native_date":next((
                       [int(k),str(actual[k]),str(expected[k])]
                       for k in range(min(len(actual),len(expected)))
                       if actual[k]!=expected[k]),None),
                    "first_nonunit_native_gap":next((
                       [int(k),float(v)] for k,v in enumerate(delta)
                       if not np.isclose(v,1.,rtol=0,atol=1e-7)),None)
                }
                raise ValueError("Historical source native daily date coverage fails: "+
                                 json.dumps(info,sort_keys=True))
            data=np.asarray(tas.isel(time=slice(i,j),lat=ilat,lon=ilon).values,dtype=np.float32)
            if data.shape!=(len(expected),23,23) or not np.isfinite(data).all():
                raise ValueError("Historical temperature grid or source daily coverage invalid")
            if float(data.min())<=150 or float(data.max())>=350:
                raise ValueError("Implausible Historical Kelvin daily values")
            root.mkdir(parents=True,exist_ok=True)
            out=root/fname
            np.savez_compressed(out,
                native_dates=expected,
                daily_TAS_K=data,
                latitude_degrees=lat,
                longitude_east_degrees=lon,
                source_id=np.asarray("BCC"))
            regions.append({"role":role,"file":fname,"sha256":sha256(out),
                            "days":int(len(expected)),
                            "first":expected[0],"last":expected[-1]})
        meta={
            "GCM":"BCC","experiment":"historical","native_calendar":"noleap",
            "source_member_id":"r1i1p1f1","grid_label":"gn",
            "source_catalog_sha256":catalog["catalog_sha256"],
            "source_store":src,"source_store_contains_only_historical_TAS":True,
            "original_v51_historical_source_sha256":sha256(previous_historical_json),
            "original_v51_historical_status":old["status"],
            "source_calendar_raw":calendar,
            "only_Historical_daily_TAS_opened":True,
            "SSP_source_opened":False,
            "frozen_model_trained_or_refit":False
        }
        meta_path=root/"BCC_historical_native_source_provenance.json"
        meta_path.write_text(json.dumps(meta,indent=2)+"\n")
        audit=verify("BCC",root/regions[0]["file"],root/regions[1]["file"],
                     meta_path,root/"BCC_v583_contiguous_Historical_preflight.json")
        if (audit["correction_parameters_fit"] is not False or
            audit["chronological_forward_transfer_claimed"] is not False):
            raise ValueError("Scientific scope changed")
        result={
            "status":STATUS,"model":"BCC-CSM2-MR",
            "original_verified_historical_source":old["status"],
            "calendar":calendar,"native_shape":[23,23],
            "historical_windows":regions,
            "preflight_sha256":sha256(root/"BCC_v583_contiguous_Historical_preflight.json"),
            "original_v51_catalog_sha256":catalog["catalog_sha256"],
            "future_SSP_data_read":False,
            "model_predictions_or_corrections_performed":False,
            "historical_backwards_time_transfer_not_prospective":True
        }
        (root/"BCC_v583_actual_historical_source_manifest.json").write_text(
            json.dumps(result,indent=2)+"\n")
        return result
    finally:ds.close()

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ("manifest","previous-historical-json","output-dir"):
        p.add_argument("--"+name,required=True)
    args=p.parse_args()
    print(json.dumps(extract(args.manifest,args.previous_historical_json,args.output_dir),indent=2))
