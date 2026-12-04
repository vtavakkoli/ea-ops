"""Audit every known element-pair and relation against a separately supplied table.

Input CSV is the independently sourced exhaustive allowed-triple list with
columns source,relationship,target. Absence means deny only if the caller
has verified that the input table is complete for the tested vocabulary.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from eaops.core import load_repository, valid_relationship_types
from eaops.archimate_matrix import load_relationship_matrix

def audit(root,reference,source):
    repo=load_repository(root)
    _,matrix=load_relationship_matrix(repo.metamodel["relationshipMatrix"])
    types=sorted(repo.metamodel["elementTypes"])
    kinds=set(repo.metamodel["relationshipTypes"])
    with Path(reference).open(newline="",encoding="utf-8-sig") as f:
        truth={(r["source"],r["relationship"],r["target"]) for r in csv.DictReader(f)}
    if not truth or any(s not in types or t not in types or k not in kinds for s,k,t in truth):
        raise ValueError("empty reference or unknown reference vocabulary")
    actual=set()
    for s in types:
        for t in types:
            actual.update((s,k,t) for k in valid_relationship_types(repo,s,t,matrix) if k in kinds)
    universe=len(types)**2*len(kinds)
    return {"reference_source":source,"reference_sha256":hashlib.sha256(Path(reference).read_bytes()).hexdigest(),
            "triples":universe,"tp":len(actual&truth),"tn":universe-len(actual|truth),
            "fp":len(actual-truth),"fn":len(truth-actual),"unexpected_allowed":sorted(actual-truth),
            "unexpected_denied":sorted(truth-actual),
            "scope":"known element endpoints only; caller must verify completeness and independence of reference"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",default="."); p.add_argument("--reference",required=True)
    p.add_argument("--source",required=True); p.add_argument("--output",required=True,type=Path)
    a=p.parse_args()
    result=audit(a.root,a.reference,a.source)
    a.output.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    if result["fp"] or result["fn"]:
        raise SystemExit(1)
if __name__=="__main__":
    main()
