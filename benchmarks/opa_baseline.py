"""Fixed eight-fault Rego v1 baseline; not a full policy-language comparison."""
import argparse
import csv
import json
from pathlib import Path
import subprocess
import tempfile
import time
import yaml
from eaops.core import load_repository, validate
from eaops.archimate_matrix import load_relationship_matrix

POLICY=Path(__file__).parent/"baselines"/"regression.rego"

def records(folder):
    result=[]
    for p in sorted(folder.rglob("*.yaml")):
        data=yaml.safe_load(p.read_text(encoding="utf-8"))
        if isinstance(data,list): result.extend(data)
        elif isinstance(data,dict): result.append(data)
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path)
    p.add_argument("--opa",default="opa")
    a=p.parse_args()
    version=subprocess.check_output([a.opa,"version"],text=True)
    truth_files=sorted(a.root.rglob("ground_truth.json"))
    if not truth_files: raise SystemExit("no regression manifests")
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)/"input.json"
        for path in truth_files:
            truth=json.loads(path.read_text())
            expected={(x["code"],x["object_id"]) for x in truth["expected_errors"]}
            start=time.perf_counter()
            repo=load_repository(path.parent)
            actual={(i.code,i.object_id) for i in validate(repo) if i.severity=="error"}
            ea_time=time.perf_counter()-start
            _,matrix=load_relationship_matrix(repo.metamodel["relationshipMatrix"])
            start=time.perf_counter()
            payload={"objects":records(path.parent/"model"),
                     "relationships":records(path.parent/"relationships"),
                     "allowed":{"|".join(k):sorted(v) for k,v in matrix.items()}}
            target.write_text(json.dumps(payload),encoding="utf-8")
            prepare=time.perf_counter()-start
            start=time.perf_counter()
            raw=subprocess.check_output([a.opa,"eval","--format=json","--data",str(POLICY),
                                         "--input",str(target),"data.eaops.regression.errors"],text=True)
            opa_time=time.perf_counter()-start
            baseline={tuple(x) for x in json.loads(raw)["result"][0]["expressions"][0]["value"]}
            rows.append({"fault":truth["fault_type"],"trial":path.parent.name,
                         "eaops_exact":actual==expected,"opa_exact":baseline==expected,
                         "eaops_load_validate_s":ea_time,"opa_prepare_s":prepare,
                         "opa_process_eval_s":opa_time,"opa_end_to_end_s":prepare+opa_time,
                         "opa_missing":json.dumps(sorted(expected-baseline)),
                         "opa_extra":json.dumps(sorted(baseline-expected))})
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    a.output.with_suffix(".version.txt").write_text(version)
    if not all(r["eaops_exact"] and r["opa_exact"] for r in rows):
        raise SystemExit("baseline discrepancy: see CSV")
if __name__=="__main__":
    main()
