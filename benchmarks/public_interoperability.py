"""Retrieve pinned public exchange examples; evaluate semantic inventory preservation.

The source models remain third-party material. Only aggregate findings and
provenance are written by default; neither source XML nor converted inventory
is included in publication bundles.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import tempfile
import time
from urllib.request import Request, urlopen
from defusedxml.ElementTree import parse
from eaops.exchange import import_exchange, children, attr
from eaops.core import load_repository, validate

BASE="https://raw.githubusercontent.com/DisruptiveWorks/archipulse/6af0d88a9de427d968d893a5dfc9d08ca5d5e5d6/examples/"
MODELS={
    "archisurance":("archisurance.xml","12b76d6f26974923eadaf03d8737dc64e06c44f3"),
    "archimetal":("ArchiMetal.xml","ace2a521297bd34307c46d0287167206284269de"),
}
def download(url, limit=20_000_000):
    with urlopen(Request(url,headers={"User-Agent":"EA-Ops research 0.4.0"}),timeout=60) as response:
        data=response.read(limit+1)
    if len(data)>limit: raise ValueError("input exceeds download size limit")
    return data

def evaluate(model, path, output):
    root=parse(path,forbid_dtd=True,forbid_entities=True,forbid_external=True).getroot()
    expected_elements={e.get("identifier"):attr(e,"type").split(":")[-1]
                       for g in children(root,"elements") for e in children(g,"element")}
    expected_edges={e.get("identifier"):(attr(e,"type").split(":")[-1],e.get("source"),e.get("target"))
                    for g in children(root,"relationships") for e in children(g,"relationship")}
    t=time.perf_counter()
    manifest=import_exchange(path,output)
    elapsed=time.perf_counter()-t
    repo=load_repository(output)
    def semantic_type(e):
        if e["type"]=="Junction":
            mode=(e.get("properties") or {}).get("junctionType")
            if mode=="and":return "AndJunction"
            if mode=="or":return "OrJunction"
        return e["type"]
    actual_elements={i:(semantic_type(e) if expected_elements.get(i) in {"AndJunction","OrJunction"} else e["type"]) for i,e in repo.objects.items()}
    actual_edges={i:(e["type"],e["source"],e["target"]) for i,e in repo.relationships.items()}
    errors=Counter(i.code for i in validate(repo) if i.severity=="error")
    warnings=Counter(i.code for i in validate(repo) if i.severity=="warning")
    return {"model":model,"namespace":root.tag.split("}")[0].lstrip("{"),
            "source_sha256":manifest["input_sha256"],"elements":len(expected_elements),
            "relationships":len(expected_edges),"elements_preserved":sum(actual_elements.get(i)==v for i,v in expected_elements.items()),
            "relationships_preserved":sum(actual_edges.get(i)==v for i,v in expected_edges.items()),
            "semantic_inventory_exact":expected_elements==actual_elements and expected_edges==actual_edges,
            "element_types":dict(Counter(expected_elements.values())),
            "relationship_types":dict(Counter(x[0] for x in expected_edges.values())),
            "views_not_imported":manifest["unimported_view_count"],
            "organizations_not_imported":manifest["unimported_organization_count"],
            "normalized_junction_count":len(manifest["normalized_junctions"]),
            "validation_errors_by_code":dict(errors),"validation_warnings_by_code":dict(warnings),
            "import_and_validation_seconds":elapsed,
            "scope":"identity, semantic type (And/Or Junction normalized to Junction plus kind), relationship endpoint preservation; not lossless diagram exchange"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",required=True,type=Path)
    p.add_argument("--local-models",type=Path,help="Use authorized local XMLs with matching pinned filenames/bytes")
    args=p.parse_args()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        for name,(filename,expected) in MODELS.items():
            row={"model":name,"source_url":BASE+filename,"expected_git_blob_sha":expected}
            try:
                data=(args.local_models/filename).read_bytes() if args.local_models else download(BASE+filename)
                actual=hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()
                if actual!=expected: raise ValueError("pinned model Git blob mismatch")
                path=tmp/filename;path.write_bytes(data)
                row.update(evaluate(name,path,tmp/name))
                row["status"]="completed"
            except Exception as exc:
                row.update(status="failed",error=str(exc))
            rows.append(row)
            args.output.write_text(json.dumps({"models":rows},indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"models":rows},indent=2))
    return 0 if all(r.get("semantic_inventory_exact") for r in rows) else 1

if __name__=="__main__":
    raise SystemExit(main())
