"""Deterministic, modular, cross-layer benchmark; no organizational data."""
from pathlib import Path
import random
from collections import Counter
import yaml
from eaops.core import load_repository, validate
from eaops.archimate_matrix import load_relationship_matrix

TYPES = ("ApplicationComponent", "ApplicationService", "BusinessProcess",
         "BusinessRole", "DataObject", "Node", "TechnologyService", "ApplicationFunction")
# Each module has fixed semantic motifs, plus seeded intra/inter-module links.
MOTIFS = ((0,1,"Realization"), (1,2,"Serving"), (3,2,"Assignment"),
          (0,4,"Access"), (5,6,"Realization"), (6,0,"Serving"),
          (0,7,"Assignment"), (7,1,"Realization"))
def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(value, sort_keys=False), encoding="utf-8")

def generate(root, size, seed=42):
    root = Path(root)
    if size < 16 or root.exists():
        raise ValueError("use a new path and at least 16 objects")
    write(root/"eaops.yaml", {"name":"Synthetic cross-layer architecture",
          "metamodel":{"builtin":"archimate-3.2"}})
    mm = load_repository(root).metamodel
    _, matrix = load_relationship_matrix(mm["relationshipMatrix"])
    objs = [{"id":f"obj.{i:07d}", "type":TYPES[i % len(TYPES)],
             "name":f"Synthetic {TYPES[i % len(TYPES)]} {i}",
             "properties":{"owner":f"Team-{i//8%17}", "lifecycle":"active",
                           "criticality":"normal", "classification":"internal"}}
            for i in range(size)]
    edges = {}
    def add(a,b,kind):
        if a==b or max(a,b)>=size or kind not in matrix.get((objs[a]["type"],objs[b]["type"]),()):
            return
        edges[a,b,kind] = {"type":kind,"source":objs[a]["id"],"target":objs[b]["id"]}
        if kind=="Access":
            edges[a,b,kind]["properties"]={"accessType":"read"}
    for i in range(0,size,8):
        for a,b,k in MOTIFS:
            add(i+a,i+b,k)
    rng = random.Random(seed)
    buckets = {t:[i for i in range(j,size,8)] for j,t in enumerate(TYPES)}
    choices = [(s,t,k) for s in TYPES for t in TYPES
               for k in sorted(matrix.get((s,t),()))
               if k in {"Serving","Realization","Assignment","Access","Composition","Aggregation",
                        "Flow","Triggering","Association","Influence"}]
    for _ in range(size*20):
        if len(edges)>=2*size:
            break
        s,t,k=rng.choice(choices)
        add(rng.choice(buckets[s]),rng.choice(buckets[t]),k)
    if len(edges)!=2*size:
        raise RuntimeError("could not reach requested relationship density")
    rels=[dict(id=f"rel.{i:07d}",**e) for i,e in enumerate(edges.values())]
    write(root/"model"/"objects.yaml",objs)
    write(root/"relationships"/"edges.yaml",rels)
    write(root/"rules"/"rules.yaml",{"rules":[{"id":"OWNER","target":{"type":"ApplicationComponent"},
          "require":{"properties":["owner"]},"severity":"error"}]})
    repo=load_repository(root)
    errors=[i.as_dict() for i in validate(repo) if i.severity=="error"]
    if errors:
        raise RuntimeError(str(errors[:5]))
    return {"objects":size,"relationships":len(rels),"types":dict(Counter(o["type"] for o in objs)),
            "relationship_types":dict(Counter(r["type"] for r in rels))}
