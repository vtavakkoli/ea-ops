"""Synthetic Git experiment: serialization layout, conflict and gate latency."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import time
import yaml
from benchmarks.generate_model import generate_repository
from eaops.core import load_repository, validate

def run(root,*args,check=True):
    return subprocess.run(["git","-C",str(root),*args],text=True,capture_output=True,check=check)

def trial(root,size,layout,overlap):
    generate_repository(root,size)
    model=root/"model"/"model.yaml"
    if layout=="per-object":
        objects=yaml.safe_load(model.read_text());model.unlink()
        for o in objects:
            (root/"model"/(o["id"]+".yaml")).write_text(yaml.safe_dump(o,sort_keys=False))
    run(root,"init","-b","main")
    run(root,"config","user.email","research@example.invalid")
    run(root,"config","user.name","Synthetic experiment")
    run(root,"add",".");run(root,"commit","-m","Baseline")
    def modify(oid,owner):
        path=model if layout=="per-file" else root/"model"/(oid+".yaml")
        raw=yaml.safe_load(path.read_text())
        record=next(o for o in raw if o["id"]==oid) if isinstance(raw,list) else raw
        record["properties"]["owner"]=owner
        path.write_text(yaml.safe_dump(raw,sort_keys=False))
        run(root,"add",".");run(root,"commit","-m","Change owner")
    run(root,"switch","-c","proposal")
    modify("app.000000","Proposal")
    diff=run(root,"diff","--numstat","main...proposal").stdout
    start=time.perf_counter()
    issues=validate(load_repository(root))
    gate=time.perf_counter()-start
    run(root,"switch","main")
    modify("app.000000" if overlap else "app.000001","Concurrent")
    start=time.perf_counter()
    result=run(root,"merge","--no-edit","proposal",check=False)
    merge=time.perf_counter()-start
    conflicts=run(root,"diff","--name-only","--diff-filter=U").stdout.splitlines()
    if result.returncode and not conflicts: raise RuntimeError(result.stderr)
    return {"size":size,"layout":layout,"same_object":overlap,
            "diff_numstat":diff,"full_gate_s":gate,"merge_s":merge,
            "conflicting_files":conflicts,"errors":len([i for i in issues if i.severity=="error"])}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--size",type=int,default=1000)
    p.add_argument("--repetitions",type=int,default=3)
    p.add_argument("--output",required=True,type=Path)
    a=p.parse_args()
    if a.size<10 or a.repetitions<1: p.error("invalid size or repetitions")
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        for i in range(a.repetitions):
            for layout in ("per-file","per-object"):
                for overlap in (False,True):
                    rows.append(dict(repetition=i+1,**trial(Path(tmp)/str(len(rows)),a.size,layout,overlap)))
    a.output.write_text(json.dumps(rows,indent=2)+"\n")
if __name__=="__main__":
    main()
