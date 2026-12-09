"""v6.50 reproducible staging ZIP for a *future* permanent research deposit.

This creates a SHA256-verified staging bundle from checked-out tracked code,
manuscripts, original Actions artifacts, trained sensitivity checkpoints and
figures. It DOES NOT create a DOI or claim publication/authorization.
"""
from __future__ import annotations
import argparse,hashlib,json,subprocess,zipfile
from pathlib import Path,PurePosixPath

BUNDLE="E1_v650_submission_reproducibility_STAGING_NOT_DOI.zip"
REQUIRED_ORIGINAL=("v626-original","v627-original","v638-prevalence",
                   "v650-alert-counts","v613-primary-checkpoints","v639-checkpoints",
                   "v647-conditional-bias","v648-publication-figures")
SOURCE_PREFIXES=("src/","scripts/","tests/",".github/workflows/","manuscript/","docs/")
FILES_EXPLICIT=("README.md","pyproject.toml","requirements.txt","setup.py",
                "setup.cfg","LICENSE","CITATION.cff","environment.yml")
STATUS="V650_STAGING_ONLY_NOT_PERMANENT_DEPOSIT"

def digest(blob:bytes)->str:
    return hashlib.sha256(blob).hexdigest()

def collect(source:Path,original:Path,commit_file:Path,env_file:Path):
    if not source.is_dir() or not original.is_dir():
        raise ValueError("Missing original source or source artifacts")
    git=subprocess.run(["git","-C",str(source),"ls-files","-z"],
                        stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
    paths={}
    for name in git.stdout.decode().split("\0"):
        if not name:continue
        if (name.startswith(SOURCE_PREFIXES) or name in FILES_EXPLICIT):
            p=source/name
            if p.is_symlink() or not p.is_file():raise ValueError("Git source file missing/symlink "+name)
            paths["repository/"+name]=p.read_bytes()
    if not any(k.endswith("CLIMATE_SHIFT_FNO_HISTORICAL_PRIMARY_V649_SUBMISSION_CANDIDATE_2026-12-09.md") for k in paths):
        raise ValueError("Missing staged v6.49 original primary")
    for x in REQUIRED_ORIGINAL:
        folder=original/x
        if not folder.is_dir():raise ValueError("Missing original source artifact "+x)
        files=[p for p in folder.rglob("*") if p.is_file()]
        if not files:raise ValueError("Original source artifact is empty "+x)
        for p in files:
            if p.is_symlink():raise ValueError("Symlink in original archive")
            rel=p.relative_to(folder).as_posix()
            paths["original_actions_artifacts/"+x+"/"+rel]=p.read_bytes()
    # Verify authentic original v6.13 primary model bytes against the immutable
    # successful training manifest BEFORE accepting them into this staging ZIP.
    primary=original/"v613-primary-checkpoints"
    manifest_path=primary/"v613_full_1980_2004_Historical_JJA_FNO_twoGCM_2005_2014_validation.json"
    if not manifest_path.is_file():
        raise ValueError("Original primary v613 training manifest absent")
    original_m=json.loads(manifest_path.read_bytes())
    if (original_m.get("all_70_original_full_Historical_JJA_years_used") is not True
        or original_m.get("fixed_v612_architecture_optimizer_epochs_seed") is not True
        or original_m.get("SSP_future_TAS_chunks_read")!=0
        or len(original_m.get("GCM_results",[]))!=2
        or {x["GCM"] for x in original_m["GCM_results"]}!={"CESM2","CNRM-CM6-1"}):
        raise ValueError("Original primary v613 scientific status changed")
    for record in original_m["GCM_results"]:
        cp=primary/record["checkpoint_file"]
        if not cp.is_file() or cp.is_symlink() or digest(cp.read_bytes())!=record["checkpoint_SHA256"]:
            raise ValueError("Original primary checkpoint SHA256 mismatch")
    paths["reproduction/checked_out_git_commit.txt"]=commit_file.read_bytes()
    paths["reproduction/CI_runner_pip_freeze_NOT_a_lockfile.txt"]=env_file.read_bytes()
    return paths

def create(source,original,commit,env,output):
    files=collect(Path(source),Path(original),Path(commit),Path(env))
    output=Path(output)
    if output.exists():raise FileExistsError("Never overwrite staged provenance source")
    output.mkdir(parents=True)
    out=output/BUNDLE
    checks=[{"path":name,"sha256":digest(data),"bytes":len(data)}
            for name,data in sorted(files.items())]
    c=Path(commit).read_text().strip()
    if len(c)!=40 or not all(x in "0123456789abcdef" for x in c):
        raise ValueError("Missing commit hash")
    manifest={"status":STATUS,"source_git_commit":c,
      "source_repository":"ys30/Climate-Shift-Neural-Operators",
      "archive_type":"SHA256-verified staging bundle; not a persistent DOI or complete independent replay",
      "ci_runner_pip_freeze_is_not_a_dependency_lock":True,
      "source_code_included_as_git_tracked_files":True,
      "v613_primary_Historical_frozen_checkpoints_included":True,
      "v639_training_sensitivity_checkpoints_separately_included":True,
      "original_1970s_archive_output_included":True,
      "original_v613_primary_checkpoint_run":47878039126,
      "original_v613_primary_checkpoint_sha256_matches_original_train_manifest":True,
      "full_original_climate_temperature_arrays_NOT_included":True,
      "independent_2060s_SSP_validation":False,
      "earlier_Historical_assessment_not_blind":True,
      "source_artifact_runs":{"v626":48112916699,"v627":48113724766,
        "v638":48376259566,"v650":48408505747,
        "v613":47878039126,"v639":48383106380,
        "v647":48394039140,"v648":48395431493},
      "known_open_gates":["permanent independent DOI",
        "original source TAS access/terms","complete references and author declarations",
        "forward-time validation for any future generalization claim"],
      "file_count":len(checks),"files":checks}
    blob=json.dumps(manifest,indent=2,ensure_ascii=False).encode()+b"\n"
    with zipfile.ZipFile(out,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
        for name,data in sorted(files.items()):
            z.writestr(name,data)
        z.writestr("reproduction/SHA256_MANIFEST.json",blob)
    (output/"staging_zip_sha256.txt").write_text(digest(out.read_bytes())+"  "+BUNDLE+"\n")
    (output/"staging_manifest_copy.json").write_bytes(blob)
    print("STAGED",out,"files",len(checks),"sha256",digest(out.read_bytes()))
    verify(out)
    return manifest

def verify(path):
    z=Path(path)
    with zipfile.ZipFile(z) as archive:
        names=archive.namelist()
        if len(names)!=len(set(names)) or "reproduction/SHA256_MANIFEST.json" not in names:
            raise ValueError("Duplicate entry or missing in-ZIP checksums")
        manifest=json.loads(archive.read("reproduction/SHA256_MANIFEST.json"))
        if manifest.get("status")!=STATUS:
            raise ValueError("Archive mislabeled as permanent/released")
        records={r["path"]:r for r in manifest["files"]}
        if set(records)!=(set(names)-{"reproduction/SHA256_MANIFEST.json"}):
            raise ValueError("Archive member list differs from manifest")
        for name,rec in records.items():
            path=PurePosixPath(name)
            if path.is_absolute() or ".." in path.parts:
                raise ValueError("Unsafe ZIP member path")
            data=archive.read(name)
            if len(data)!=rec["bytes"] or digest(data)!=rec["sha256"]:
                raise ValueError("Source SHA mismatch in "+name)
        if len(records)!=manifest["file_count"]:
            raise ValueError("Wrong archive file count")
        print("PASS SHA256",len(records),"members, original source and staging-only claims")
        return manifest

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--source-root",default=".")
    p.add_argument("--original-artifacts",default="archive-input")
    p.add_argument("--git-commit-file",default="archive-commit.txt")
    p.add_argument("--runner-env-file",default="archive-python-runner-pip-freeze.txt")
    p.add_argument("--output-dir",default="results/v650-archive")
    p.add_argument("--verify-only")
    a=p.parse_args()
    if a.verify_only:verify(a.verify_only)
    else:create(a.source_root,a.original_artifacts,a.git_commit_file,a.runner_env_file,a.output_dir)
if __name__=="__main__":main()
