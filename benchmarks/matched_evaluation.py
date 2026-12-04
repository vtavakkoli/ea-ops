"""Sequential evaluation on one host. No private input or fabricated results."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import platform
import statistics
import resource
import shutil
import sys
import subprocess
import tempfile
import time
import yaml
from benchmarks.environment import collect
from benchmarks.generate_model import generate_repository
from benchmarks.heterogeneous import generate
from benchmarks.inject_faults import FAULTS, inject_fault
from benchmarks.evaluate_accuracy import evaluate
from benchmarks.impact_truth import evaluate as impact_truth
from eaops.core import load_repository, validate, impact
from eaops.render import render_report
from eaops.repository_portal import render_portal

def git(*args):
    return subprocess.check_output(["git",*args],text=True).strip()

def dump(path,value):
    path.write_text(json.dumps(value,indent=2)+"\n",encoding="utf-8")

def timed(fn):
    start=time.perf_counter()
    result=fn()
    return result,time.perf_counter()-start

def run(root,output,reps,warmups,seed):
    rows=[]
    for i in range(-warmups,reps):
        repo,load=timed(lambda:load_repository(root))
        issues,val=timed(lambda:validate(repo))
        if any(x.severity=="error" for x in issues):
            raise RuntimeError(str([x.as_dict() for x in issues[:5]]))
        first="app.000000" if "app.000000" in repo.objects else "obj.0000000"
        row={"repetition":i+1,"objects":len(repo.objects),"relationships":len(repo.relationships),
             "load_s":load,"validate_loaded_s":val,"gate_s":load+val}
        for label,options in [("undirected",{}),("typed",{"profile":"dependency"}),
                              ("bounded",{"profile":"dependency","max_depth":2})]:
            result,elapsed=timed(lambda:impact(repo,{first},**options))
            row[label+"_s"]=elapsed
            row[label+"_size"]=len(result["impacted"])
        with tempfile.TemporaryDirectory() as tmp:
            _,row["report_loaded_including_revalidation_s"]=timed(lambda:render_report(repo,Path(tmp)/"report.md"))
            _,row["portal_loaded_including_revalidation_s"]=timed(lambda:render_portal(repo,Path(tmp)/"site"))
        row["process_peak_rss_mib"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024*1024 if sys.platform=="darwin" else 1024)
        if i>=0:
            print(f"{root.name}: repetition {i+1}/{reps}, gate {row['gate_s']:.3f}s",flush=True)
            rows.append(row)
            with output.open("w",newline="",encoding="utf-8") as f:
                w=csv.DictWriter(f,fieldnames=list(row)); w.writeheader(); w.writerows(rows)
        del repo
    summary={}
    for k in rows[0]:
        if k.endswith("_s"):
            vals=[r[k] for r in rows]
            summary[k]={"n":len(vals),"median":statistics.median(vals),
                        "mean":statistics.mean(vals),"stdev":statistics.stdev(vals) if len(vals)>1 else None,
                        "p95":sorted(vals)[max(0,(95*len(vals)+99)//100-1)]}
    return summary

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",required=True,type=Path)
    p.add_argument("--sizes",nargs="+",type=int,default=[100,1000,10000,50000,100000])
    p.add_argument("--repetitions",type=int,default=30)
    p.add_argument("--warmups",type=int,default=3)
    p.add_argument("--fault-seeds",type=int,default=30)
    p.add_argument("--smoke",action="store_true")
    p.add_argument("--fault-output",type=Path,help="Preserve generated fault fixtures for external baselines")
    a=p.parse_args()
    if a.smoke:
        a.sizes=[100]; a.repetitions=2; a.warmups=1; a.fault_seeds=2
    if a.repetitions<1 or a.warmups<0 or a.fault_seeds<1:
        p.error("invalid repetitions")
    source_status=git("-c","core.filemode=false","status","--porcelain","--untracked-files=no")
    if source_status:
        print("Warning: tracked source changes present; recording provenance and continuing.",flush=True)
    a.output.mkdir(parents=True,exist_ok=False)
    env=collect()
    env.update(source_was_modified=bool(source_status),tracked_source_status=source_status,commit=git("rev-parse","HEAD"),python_version=platform.python_version(),
               pyyaml=yaml.__version__,repetitions=a.repetitions,warmups=a.warmups,
               sizes=a.sizes,fault_seeds=a.fault_seeds,smoke=a.smoke)
    dump(a.output/"environment.json",env)
    if source_status:
        (a.output/"tracked-source.patch").write_bytes(subprocess.check_output(["git","-c","core.filemode=false","diff","--binary","HEAD","--"]))
    dump(a.output/"impact-truth.json",impact_truth())
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        for seed in range(1,a.fault_seeds+1):
            clean=generate_repository(tmp/"clean",100,seed=seed)
            for fault in FAULTS:
                inject_fault(clean,tmp/"faults"/fault/str(seed),fault)
        rows,totals=evaluate(tmp/"faults")
        dump(a.output/"regression.json",{"rows":rows,"totals":totals})
        if totals["exact_matches"]!=totals["trials"]:
            raise RuntimeError("regression mismatch")
        if a.fault_output is not None:
            shutil.copytree(tmp/"faults",a.fault_output)
        for size in a.sizes:
            for family in ("association","heterogeneous"):
                print(f"Benchmark {family}: {size} objects",flush=True)
                root=tmp/f"{family}-{size}"
                if family=="association":
                    generate_repository(root,size,seed=42)
                else:
                    dump(a.output/f"composition-{family}-{size}.json",generate(root,size))
                summary=run(root,a.output/f"{family}-{size}.csv",a.repetitions,a.warmups,42)
                dump(a.output/f"{family}-{size}-summary.json",summary)
    manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(a.output.iterdir())}
    dump(a.output/"sha256.json",manifest)

if __name__=="__main__":
    main()
