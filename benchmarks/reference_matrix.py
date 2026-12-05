"""Compare the pinned Archi implementation with a separate published draft table.

Direct and all (direct or derivable) permissions are compared separately.
This is a third-party cross-check, not certification or a direct reproduction
of the official Open Group standard.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path
from eaops.core import load_repository, valid_relationship_types
from eaops.archimate_matrix import load_relationship_matrix
from benchmarks.public_interoperability import download

URL="https://meta.linked.archi/archimate3/relationship-tables/"
CODES={"a":"Access","c":"Composition","f":"Flow","g":"Aggregation","i":"Assignment",
       "n":"Influence","o":"Association","r":"Realization","s":"Specialization","t":"Triggering","v":"Serving"}

class Tables(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables=[];self.table=None;self.row=None;self.cell=None;self.depth=0
    def handle_starttag(self,tag,attrs):
        if tag=="table":
            self.depth+=1
            if self.depth==1:self.table=[]
        elif self.depth==1 and tag=="tr": self.row=[]
        elif self.depth==1 and tag in ("td","th") and self.row is not None:self.cell=[]
    def handle_data(self,data):
        if self.cell is not None:self.cell.append(data)
    def handle_endtag(self,tag):
        if self.depth==1 and tag in ("td","th") and self.cell is not None:
            self.row.append(" ".join("".join(self.cell).split()));self.cell=None
        elif self.depth==1 and tag=="tr" and self.row is not None:
            self.table.append(self.row);self.row=None
        elif tag=="table" and self.depth:
            self.depth-=1
            if self.depth==0:self.tables.append(self.table);self.table=None

def normalized(text):return "".join(c for c in text if c.isalnum()).lower()

def compare(raw,root):
    repo=load_repository(root)
    names=set(repo.metamodel["elementTypes"])
    aliases={normalized(n):n for n in names|{"Relationship"}}
    p=Tables();p.feed(raw.decode("utf-8-sig"))
    chosen=None
    for table in p.tables:
        for i,row in enumerate(table):
            if len(row)>50 and len(set(aliases.get(normalized(x)) for x in row[1:])-{None})>50:
                chosen=(table,i);break
        if chosen:break
    if not chosen:raise ValueError("complete reference matrix header not found; source format changed")
    table,i=chosen
    cols=[aliases.get(normalized(x)) for x in table[i][1:]]
    if any(x is None for x in cols) or len(cols)!=len(set(cols)):raise ValueError("unknown or duplicate reference columns")
    cells={}
    for row in table[i+1:]:
        if not row:continue
        name=aliases.get(normalized(row[0]))
        if not name:continue
        if name in cells or len(row)!=len(cols)+1:raise ValueError(f"incomplete/duplicate row {name}")
        cells[name]=row[1:]
    if set(cells)!=set(cols):raise ValueError("reference rows and columns differ")
    common=sorted(names&set(cols))
    if len(common)<55:raise ValueError("insufficient common element coverage")
    all_allowed=set();direct=set()
    for s in common:
        for t,cell in zip(cols,cells[s]):
            if t not in common:continue
            for char in cell.replace(" ",""):
                if char in ("-","—","–","·","∅"):continue
                kind=CODES.get(char.lower())
                if not kind:raise ValueError(f"unrecognized reference code {char!r} in {s}/{t}")
                triple=(s,kind,t);all_allowed.add(triple)
                if char.isupper():direct.add(triple)
    _,matrix=load_relationship_matrix(repo.metamodel["relationshipMatrix"])
    actual={(s,k,t) for s in common for t in common for k in valid_relationship_types(repo,s,t,matrix) if k in CODES.values()}
    universe=len(common)**2*len(CODES)
    def score(reference):
        return {"tp":len(actual&reference),"tn":universe-len(actual|reference),
                "implementation_only":len(actual-reference),"reference_only":len(reference-actual),
                "implementation_only_triples":sorted(actual-reference),"reference_only_triples":sorted(reference-actual)}
    return {"reference":URL,"reference_sha256":hashlib.sha256(raw).hexdigest(),
            "reference_status":"independent published draft representation of Appendix B.5; not the normative original",
            "reference_attribution":"Kalin Maldzhanski / Linked.Archi, ArchiMate 3.2 Relationship Tables, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/); adapted to comparison triples",
            "tested_element_types":common,"excluded_implementation_types":sorted(names-set(common)),
            "excluded_reference_types":sorted(set(cols)-set(common)),
            "triple_universe":universe,"against_direct":score(direct),"against_direct_or_derived":score(all_allowed),
            "note":"Disagreements are observations, not automatically implementation defects. Junction and relationship endpoints outside common element types are excluded."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",default=".");p.add_argument("--html",type=Path)
    p.add_argument("--output",required=True,type=Path)
    a=p.parse_args()
    raw=a.html.read_bytes() if a.html else download(URL)
    report=compare(raw,a.root)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.with_suffix(".source.html").write_bytes(raw)
    a.output.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if not k.startswith("against_")},indent=2))
    for label in ("against_direct","against_direct_or_derived"):
        print(label,{k:v for k,v in report[label].items() if isinstance(v,int)})
    # A completed comparison is evidence even when differences exist.
    return 0
if __name__=="__main__":raise SystemExit(main())
