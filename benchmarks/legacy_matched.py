"""Same-host paired comparison of the archived implementation and current one.

Run both implementations in fresh child processes using the same model,
Python environment, policy and repeated alternated order. A bounded report
timeout is an explicit censored observation, not an extrapolated runtime.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import tarfile
import time
from benchmarks.generate_model import generate_repository
from benchmarks.heterogeneous import generate
from benchmarks.environment import collect

LEGACY="d3ba12e3105b9edbe294d98059e611ccefb8820b"
WORKER="""import hashlib,json,sys,time
from pathlib import Path
from eaops.core import load_repository,validate,impact
from eaops.render import render_report
root=Path(sys.argv[1]); stage=sys.argv[2]; seed=sys.argv[3]; output=Path(sys.argv[4])
t=time.perf_counter(); repo=load_repository(root); load=time.perf_counter()-t
t=time.perf_counter()
if stage=='validate':
    result=sorted((i.severity,i.code,i.object_id or '') for i in validate(repo))
elif stage=='impact':
    result=sorted(impact(repo,{seed})['impacted'])
else:
    render_report(repo,output); result=hashlib.sha256(output.read_bytes()).hexdigest()
elapsed=time.perf_counter()-t
print(json.dumps({'load_s':load,'stage_s':elapsed,'result_sha256':hashlib.sha256(json.dumps(result,sort_keys=True).encode()).hexdigest()}))
"""
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",required=True,type=Path)
    p.add_argument("--sizes",nargs="+",type=int,default=[100,1000,10000])
    p.add_argument("--repetitions",type=int,default=30)
    p.add_argument("--warmups",type=int,default=3)
    p.add_argument("--timeout",type=float,default=180)
    a=p.parse_args()
    if a.repetitions<1 or a.warmups<0 or a.timeout<=0:p.error("invalid protocol")
    a.output.mkdir(parents=True,exist_ok=False)
    root=Path(__file__).resolve().parents[1]
    env=collect();env.update(legacy_commit=LEGACY,current_commit=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
                             sizes=a.sizes,repetitions=a.repetitions,warmups=a.warmups,timeout_s=a.timeout)
    (a.output/"environment.json").write_text(json.dumps(env,indent=2)+"\n")
    rows=[]; fields=["family","size","stage","implementation","repetition","warmup","status","load_s","stage_s","worker_wall_s","result_sha256","error"]
    def save():
        with (a.output/"raw.csv").open("w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp);old=tmp/"legacy"
        # Read only the pinned source tree; no local clone or ownership-sensitive .git transport.
        old.mkdir()
        archive=tmp/"legacy-source.tar"
        with archive.open("wb") as stream:
            subprocess.run(["git","-c",f"safe.directory={root}","-C",str(root),"archive","--format=tar",LEGACY,"src"],stdout=stream,check=True)
        with tarfile.open(archive) as source:
            source.extractall(old,filter="data")
        if not (old/"src"/"eaops"/"core.py").is_file():raise RuntimeError("legacy source archive is incomplete")
        for size in a.sizes:
            for family in ("association","heterogeneous"):
                model=tmp/f"{family}-{size}"
                if family=="association":generate_repository(model,size,seed=42)
                else:generate(model,size,seed=42)
                seed="app.000000" if family=="association" else "obj.0000000"
                print(f"Matched legacy comparison: {family}, {size}",flush=True)
                for stage in ("validate","impact","report"):
                    for i in range(-a.warmups,a.repetitions):
                        order=("legacy","current") if i%2==0 else ("current","legacy")
                        for implementation in order:
                            src=old/"src" if implementation=="legacy" else root/"src"
                            childenv=dict(os.environ,PYTHONPATH=str(src))
                            row=dict(family=family,size=size,stage=stage,implementation=implementation,repetition=i+1,warmup=i<0)
                            start=time.perf_counter()
                            try:
                                proc=subprocess.run([sys.executable,"-c",WORKER,str(model),stage,seed,str(tmp/"report.md")],
                                    cwd=tmp,env=childenv,text=True,capture_output=True,timeout=a.timeout)
                                row.update(status="completed" if proc.returncode==0 else "failed")
                                if proc.returncode==0:row.update(json.loads(proc.stdout.strip().splitlines()[-1]))
                                else:row["error"]=proc.stderr[-1500:]
                            except subprocess.TimeoutExpired:row["status"]="timeout"
                            row["worker_wall_s"]=time.perf_counter()-start
                            rows.append(row);save()
    summary=[]
    for size in a.sizes:
        for family in ("association","heterogeneous"):
            for stage in ("validate","impact","report"):
                selected=[r for r in rows if r["size"]==size and r["family"]==family and r["stage"]==stage and not r["warmup"]]
                pairs=[]; equal=0
                for rep in range(1,a.repetitions+1):
                    by={r["implementation"]:r for r in selected if r["repetition"]==rep and r["status"]=="completed"}
                    if len(by)==2:
                        pairs.append(by["legacy"]["stage_s"]/max(by["current"]["stage_s"],1e-12))
                        equal+=by["legacy"]["result_sha256"]==by["current"]["result_sha256"]
                item={"size":size,"family":family,"stage":stage,"paired_completed":len(pairs),"paired_result_equal":equal,
                      "median_paired_speedup":statistics.median(pairs) if pairs and equal==len(pairs) else None}
                for impl in ("legacy","current"):
                    subset=[r for r in selected if r["implementation"]==impl]
                    completed=[r["stage_s"] for r in subset if r["status"]=="completed"]
                    item[impl]={"completed":len(completed),"timeouts":sum(r["status"]=="timeout" for r in subset),
                                "failed":sum(r["status"]=="failed" for r in subset),
                                "median_loaded_stage_s":statistics.median(completed) if completed else None}
                summary.append(item)
    (a.output/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    return 1 if any(r["status"]=="failed" for r in rows) else 0
if __name__=="__main__":raise SystemExit(main())
