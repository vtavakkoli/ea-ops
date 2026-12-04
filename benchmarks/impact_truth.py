"""Predeclared synthetic outage/review cases, not a second traversal oracle."""
from copy import deepcopy
from pathlib import Path
from eaops.core import RepositoryModel, impact
from eaops.compare import change_impact

def evaluate():
    # Contract: a process requires its named serving service; service depends
    # on its implementation; an unrelated service is only associated.
    # A data reader depends on data availability, not vice versa.
    specs={"app":"ApplicationComponent","service":"ApplicationService",
           "process":"BusinessProcess","peer":"ApplicationComponent","data":"DataObject",
           "reader":"ApplicationFunction","next":"BusinessProcess"}
    repo=RepositoryModel(Path("."),{},objects={i:{"id":i,"type":t,"name":i,
           "properties":{"owner":"A","lifecycle":"active"}} for i,t in specs.items()})
    for j,(s,t,k,p) in enumerate([
        ("app","service","Realization",{}),("service","process","Serving",{}),
        ("process","next","Triggering",{}),("app","peer","Association",{}),
        ("reader","data","Access",{"accessType":"read"})]):
        rid=str(j); repo.relationships[rid]={"id":rid,"source":s,"target":t,"type":k,"properties":p}
    cases=[
        ("implementation_outage","app","lifecycle","eliminate",{"app","service","process","next"}),
        ("service_outage","service","lifecycle","eliminate",{"service","process","next"}),
        ("data_unavailable","data","lifecycle","eliminate",{"data","reader"}),
        ("ownership_handoff","service","owner","B",{"service","process"}),
    ]
    rows=[]
    for case,seed,key,value,truth in cases:
        target=deepcopy(repo)
        target.objects[seed]["properties"][key]=value
        policies={p:impact(target,{seed},**kwargs) for p,kwargs in [
            ("undirected",{}),("typed",{"profile":"dependency"}),
            ("typed_1hop",{"profile":"dependency","max_depth":1}),
            ("typed_2hop",{"profile":"dependency","max_depth":2})]}
        policies["change_aware"]=change_impact(repo,target)
        for policy,result in policies.items():
            actual=set(result["impacted"]); tp=len(actual&truth); fp=len(actual-truth); fn=len(truth-actual)
            rows.append({"case":case,"policy":policy,"expected":sorted(truth),"actual":sorted(actual),
                         "tp":tp,"fp":fp,"fn":fn,"precision":tp/len(actual) if actual else 0,
                         "recall":tp/len(truth),"f1":2*tp/(len(actual)+len(truth)),
                         "missed":sorted(truth-actual),"jaccard":tp/len(actual|truth)})
    return rows
