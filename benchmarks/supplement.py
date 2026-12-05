"""Run remaining interoperability and matched legacy experiments only.

Keeps existing full-run measurements untouched. Creates a complete local
HTML/JSON report and a ZIP even when an individual experiment fails.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import html
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from benchmarks.environment import collect
import eaops

def dump(path,value):
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")

def report(root,status,environment):
    sections=[]
    def add(title,rows):
        sections.append({"title":title,"rows":[{"label":k,"value":v} for k,v in rows]})
    add("Execution",[(name,entry["state"]+(" — "+entry["reason"] if entry.get("reason") else "")) for name,entry in status.items()])
    add("Environment",[(k,environment.get(k)) for k in ("framework_version","commit","mode","cpu","memory_mb","platform","python","source_was_modified")])
    if (root/"public-models.json").exists():
        for model in json.loads((root/"public-models.json").read_text())["models"]:
            add("Public model · "+model["model"],[(k,model[k]) for k in ("status","source_url","source_sha256","elements","relationships","elements_preserved","relationships_preserved","semantic_inventory_exact","normalized_junction_count","views_not_imported","validation_errors_by_code","import_and_validation_seconds","error") if k in model])
    if (root/"reference-matrix.json").exists():
        m=json.loads((root/"reference-matrix.json").read_text())
        add("Relationship reference",[(k,m[k]) for k in ("reference","reference_status","reference_sha256","triple_universe","excluded_implementation_types","excluded_reference_types")])
        for k in ("against_direct","against_direct_or_derived"):
            add(k.replace("_"," ").title(),[(name,val) for name,val in m[k].items() if isinstance(val,int)])
    if (root/"normative-audit.json").exists():
        m=json.loads((root/"normative-audit.json").read_text())
        add("Supplied independent table audit",[(k,m[k]) for k in ("reference_source","reference_sha256","triples","tp","tn","fp","fn","scope")])
    if (root/"legacy"/"summary.json").exists():
        for item in json.loads((root/"legacy"/"summary.json").read_text()):
            add("Legacy comparison · "+item["family"]+" · "+str(item["size"])+" · "+item["stage"],
                [(k,item[k]) for k in ("paired_completed","paired_result_equal","median_paired_speedup","legacy","current")])
    states=[x["state"] for x in status.values()]
    data={"title":"EA-Ops supplemental research report","model":"EA-Ops 0.4.0 supplemental evaluation",
          "scope":"Independent public model inventory preservation, third-party relationship table cross-check and same-host paired legacy comparison. Not an official normative certification or organizational effectiveness study. Read the raw result files before reporting findings.",
          "completed":states.count("passed"),"failed":states.count("failed"),"not_run":states.count("not_run"),"sections":sections}
    dump(root/"report.json",data)
    def esc(x):return html.escape(str(x),quote=True)
    sections_html=[]
    for section in sections:
        rows="".join("<tr><th>"+esc(r["label"])+"</th><td>"+esc(json.dumps(r["value"],ensure_ascii=False) if isinstance(r["value"],(dict,list)) else r["value"])+"</td></tr>" for r in section["rows"])
        sections_html.append("<section><h2>"+esc(section["title"])+"</h2><table>"+rows+"</table></section>")
    page="""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>EA-Ops research report</title><style>
    *{box-sizing:border-box}body{margin:0;background:#f4f7fb;color:#18324f;font:15px/1.5 system-ui,sans-serif}header{background:#102541;color:white;padding:28px}main{max-width:1100px;margin:auto;padding:24px}h1{margin:0}section{background:#fff;border:1px solid #d6e1ef;border-radius:12px;padding:20px;margin:16px 0}h2{font-size:19px;margin:0 0 12px}table{border-collapse:collapse;width:100%;table-layout:fixed}th,td{text-align:left;padding:9px;border-bottom:1px solid #dfe8f3;vertical-align:top;overflow-wrap:anywhere}th{width:37%;background:#f2f6fc}button{padding:10px 16px;background:#2457a5;color:#fff;border:0;border-radius:7px;cursor:pointer}.cards{display:flex;flex-wrap:wrap;gap:12px}.cards div{min-width:120px;background:white;border:1px solid #d6e1ef;padding:15px;border-radius:9px}.cards b{font-size:27px;display:block}@media print{body{background:white}header{background:white;color:#18324f;padding:0}main{padding:0}section{break-inside:avoid;border:0;padding:8px}button{display:none}}@media(max-width:600px){main{padding:12px}section{padding:12px}th{width:40%}}</style></head><body><header><h1>EA-Ops | Supplemental research</h1><p>Measured evidence · Version 0.4.0</p></header><main>"""
    page+="<p>"+esc(data["scope"])+"</p><div class='cards'>"+"".join("<div><b>"+str(data[k])+"</b>"+k.replace("_"," ").title()+"</div>" for k in ("completed","failed","not_run"))+"</div><p><button onclick='window.print()'>Print / Save PDF</button></p>"+"".join(sections_html)+"</main></body></html>"
    (root/"report.html").write_text(page,encoding="utf-8")

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--smoke",action="store_true")
    p.add_argument("--output-root",type=Path,default=Path("/results"))
    p.add_argument("--inputs",type=Path,default=Path("/inputs"))
    p.add_argument("--legacy-sizes",nargs="+",type=int,default=[100,1000,10000])
    p.add_argument("--legacy-repetitions",type=int,default=30)
    p.add_argument("--legacy-warmups",type=int,default=3)
    p.add_argument("--legacy-timeout",type=float,default=180)
    a=p.parse_args(argv)
    if a.smoke:a.legacy_sizes=[100];a.legacy_repetitions=2;a.legacy_warmups=1
    if a.legacy_repetitions<1 or a.legacy_warmups<0 or a.legacy_timeout<=0:p.error("invalid legacy protocol")
    root=(a.output_root/("eaops-040-supplement-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ"))).resolve()
    root.mkdir(parents=True,exist_ok=False)
    status={}
    def write_status():dump(root/"status.json",status)
    def run(name,cmd):
        print("=== "+name+" ===",flush=True);status[name]={"state":"running","command":cmd};write_status()
        try:
            with (root/(name+".log")).open("w",encoding="utf-8") as log:
                with subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors="replace") as proc:
                    for line in proc.stdout:
                        print(line,end="",flush=True);log.write(line);log.flush()
                    code=proc.wait()
            status[name].update(state="passed" if code==0 else "failed",returncode=code)
        except Exception as exc:status[name].update(state="failed",reason=str(exc))
        write_status()
    def skip(name,reason):
        status[name]={"state":"not_run","reason":reason};write_status()
    py=sys.executable
    environment=collect()
    source_status=subprocess.check_output(["git","-c","core.filemode=false","status","--porcelain","--untracked-files=no"],text=True).strip()
    environment.update(framework_version=eaops.__version__,mode="supplement-smoke" if a.smoke else "supplement",
                       commit=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
                       source_was_modified=bool(source_status),tracked_source_status=source_status)
    for filename in ("cpu.max","memory.max","cpuset.cpus.effective"):
        f=Path("/sys/fs/cgroup")/filename
        if f.exists():environment[filename]=f.read_text().strip()
    dump(root/"environment.json",environment)
    if source_status:
        (root/"tracked-source.patch").write_bytes(subprocess.check_output(["git","-c","core.filemode=false","diff","--binary","HEAD","--"]))
    try:
        run("tests",[py,"-m","pytest","-p","no:cacheprovider","tests","-q"])
        models=a.inputs/"public-models"
        public=[py,"-m","benchmarks.public_interoperability","--output",str(root/"public-models.json")]
        if (models/"archisurance.xml").exists() and (models/"ArchiMetal.xml").exists():public.extend(["--local-models",str(models)])
        run("public-models",public)
        reference=[py,"-m","benchmarks.reference_matrix","--output",str(root/"reference-matrix.json")]
        if (a.inputs/"reference-matrix.html").exists():reference.extend(["--html",str(a.inputs/"reference-matrix.html")])
        run("reference-matrix",reference)
        csv=a.inputs/"matrix.csv";provenance=a.inputs/"matrix-source.txt"
        if csv.is_file() and provenance.is_file() and provenance.read_text().strip():
            run("normative-audit",[py,"-m","benchmarks.matrix_audit","--reference",str(csv),"--source",provenance.read_text().strip(),"--output",str(root/"normative-audit.json")])
        else:skip("normative-audit","No separately verified official reference CSV supplied; third-party cross-check is separate.")
        run("legacy-matched",[py,"-m","benchmarks.legacy_matched","--output",str(root/"legacy"),"--sizes",*[str(x) for x in a.legacy_sizes],"--repetitions",str(a.legacy_repetitions),"--warmups",str(a.legacy_warmups),"--timeout",str(a.legacy_timeout)])
    finally:
        report(root,status,environment)
        manifest={str(f.relative_to(root)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(root.rglob("*")) if f.is_file() and f.name!="sha256.json"}
        dump(root/"sha256.json",manifest)
        archive=shutil.make_archive(str(root),"zip",root_dir=root.parent,base_dir=root.name)
        print("Research bundle: "+archive,flush=True)
    return 1 if any(x["state"]=="failed" for x in status.values()) else 0
if __name__=="__main__":raise SystemExit(main())
