"""Run a reproducible research suite, preserving partial outputs and logs."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import eaops
from benchmarks.environment import collect

PYTHON=sys.executable
EXAMPLE_COMMIT="d7c09e867577e6aa41fb288c25a5c076c740886a"

def main():
    if len(sys.argv)>1 and sys.argv[1] in ("supplement","supplement-smoke"):
        from benchmarks.supplement import main as supplement
        args=sys.argv[2:]+(["--smoke"] if sys.argv[1]=="supplement-smoke" else [])
        return supplement(args)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["smoke","full"],nargs="?",default="full")
    parser.add_argument("--output-root",type=Path,default=Path("/results"))
    parser.add_argument("--inputs",type=Path,default=Path("/inputs"))
    parser.add_argument("--example-commit",default=EXAMPLE_COMMIT)
    args=parser.parse_args()
    if eaops.__version__ != "0.4.0" or version("ea-ops") != eaops.__version__:
        raise SystemExit("expected EA-Ops 0.4.0; rebuild the image")
    source_status=subprocess.check_output(["git","-c","core.filemode=false","status","--porcelain","--untracked-files=no"],text=True).strip()
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    root=(args.output_root/f"eaops-040-{args.mode}-{stamp}").resolve()
    root.mkdir(parents=True,exist_ok=False)
    status={}
    def write_status():
        (root/"status.json").write_text(json.dumps(status,indent=2)+"\n")
    def step(name,command,cwd=None):
        print(f"=== {name} ===",flush=True)
        status[name]={"state":"running","command":command};write_status()
        try:
            with (root/f"{name}.log").open("w",encoding="utf-8") as log:
                with subprocess.Popen(command,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                                      text=True,encoding="utf-8",errors="replace",bufsize=1) as proc:
                    for line in proc.stdout:
                        print(line,end="",flush=True);log.write(line);log.flush()
                    code=proc.wait()
            status[name].update(state="passed" if code==0 else "failed",returncode=code)
        except Exception as exc:
            status[name].update(state="failed",error=str(exc))
        write_status()
        return status[name]["state"]=="passed"
    def skip(name,reason):
        status[name]={"state":"not_run","reason":reason};write_status()
    env=collect()
    env.update(source_was_modified=bool(source_status),tracked_source_status=source_status,framework_version=eaops.__version__,framework_commit=subprocess.check_output(
        ["git","rev-parse","HEAD"],text=True).strip(),mode=args.mode,
        example_commit=args.example_commit,opa=subprocess.check_output(["opa","version"],text=True))
    for filename in ("cpu.max","memory.max","cpuset.cpus.effective"):
        p=Path("/sys/fs/cgroup")/filename
        if p.exists():env[filename]=p.read_text().strip()
    (root/"suite-environment.json").write_text(json.dumps(env,indent=2)+"\n")
    if source_status:
        diff=subprocess.check_output(["git","-c","core.filemode=false","diff","--binary","HEAD","--"], stderr=subprocess.STDOUT)
        (root/"tracked-source.patch").write_bytes(diff)
    try:
        # Tests and baseline setup are separate from performance measurements.
        step("tests",[PYTHON,"-m","pytest","-p","no:cacheprovider","tests","-q"])
        match=[PYTHON,"-m","benchmarks.matched_evaluation","--output",str(root/"matched"),
               "--fault-output",str(root/"fault-cases")]
        if args.mode=="smoke":match.append("--smoke")
        step("matched",match)
        if (root/"fault-cases").exists():
            step("opa",[PYTHON,"-m","benchmarks.opa_baseline","--root",str(root/"fault-cases"),
                        "--output",str(root/"opa.csv")])
        else:skip("opa","fault generation did not complete")
        step("git-review",[PYTHON,"-m","benchmarks.git_workflow","--size","100" if args.mode=="smoke" else "1000",
                           "--repetitions","2" if args.mode=="smoke" else "30",
                           "--output",str(root/"git-review.json")])
        with tempfile.TemporaryDirectory() as tmp:
            example=Path(tmp)/"metroville"
            if step("metroville-clone",["git","clone","--no-checkout","https://github.com/vtavakkoli/ea-ops-example.git",str(example)]) and step(
                "metroville-checkout",["git","-C",str(example),"checkout","--detach",args.example_commit]):
                step("metroville-scenarios",[PYTHON,"research/run_scenarios.py","--base",".","--scenarios","research/scenarios",
                      "--output",str(root/"metroville.csv"),"--patch-dir",str(root/"metroville-patches")],cwd=example)
                step("metroville-roadmap",[PYTHON,"research/run_roadmap.py","--output",str(root/"roadmap")],cwd=example)
            else:skip("metroville-scenarios","example checkout failed")
        models=sorted((args.inputs/"public-models").glob("*.xml"))
        if models:
            for i,model in enumerate(models,1):
                step(f"exchange-{i}",[PYTHON,"-m","eaops.exchange",str(model),str(root/f"imported-{i}")])
        else:skip("public-exchange","supply independently obtained public XML models in research-inputs/public-models")
        reference=args.inputs/"matrix.csv"
        provenance=args.inputs/"matrix-source.txt"
        if reference.is_file() and provenance.is_file() and provenance.read_text().strip():
            step("matrix-audit",[PYTHON,"-m","benchmarks.matrix_audit","--reference",str(reference),
                  "--source",provenance.read_text().strip(),"--output",str(root/"matrix.json")])
        else:skip("matrix-audit","supply independent complete allowed-triple CSV and its provenance")
    finally:
        manifest={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in sorted(root.rglob("*")) if p.is_file() and p.name!="sha256.json"}
        (root/"sha256.json").write_text(json.dumps(manifest,indent=2)+"\n")
        bundle=shutil.make_archive(str(root),"zip",root_dir=root.parent,base_dir=root.name)
        print(f"Research bundle: {bundle}",flush=True)
    return 1 if any(x["state"]!="passed" for k,x in status.items() if x["state"]!="not_run" or k=="metroville-scenarios") else 0

if __name__=="__main__":
    raise SystemExit(main())
