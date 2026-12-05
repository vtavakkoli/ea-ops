"""Import the semantic inventory of an ArchiMate Open Exchange XML model.

No lossless round-trip claim: views, styling, multilingual alternatives and
extensions are not imported. Unsupported content is counted in the manifest.
"""
from pathlib import Path
import hashlib
import json
import yaml
from defusedxml.ElementTree import parse
from eaops.core import load_repository, validate

def local(tag):
    return tag.rsplit("}",1)[-1]

def children(node,name):
    return [child for child in node if local(child.tag)==name]

def attr(node,name):
    return next((v for k,v in node.attrib.items() if local(k)==name),None)

def label(node,name):
    return next((c.text for c in children(node,name) if c.text),None)

def props(node,definitions):
    result={}
    for group in children(node,"properties"):
        for p in children(group,"property"):
            key=p.get("propertyDefinitionRef")
            if not key:
                raise ValueError("property has no definition reference")
            values=[c.text or "" for c in children(p,"value")]
            # Preserve stable definition ID and values rather than overwriting
            # two different property definitions sharing the same display name.
            result[key]=values[0] if len(values)==1 else values
    return result

def canonical_element_type(typ):
    return "Junction" if typ in {"AndJunction", "OrJunction"} else typ

def import_exchange(source,output):
    source,output=Path(source),Path(output)
    if output.exists():
        raise FileExistsError(output)
    root=parse(source,forbid_dtd=True,forbid_entities=True,forbid_external=True).getroot()
    if local(root.tag)!="model" or "opengroup.org/xsd/archimate/" not in root.tag:
        raise ValueError("expected Open Group ArchiMate exchange model")
    definitions={}
    for group in children(root,"propertyDefinitions"):
        for d in children(group,"propertyDefinition"):
            definitions[d.get("identifier")]=label(d,"name")
    objects=[]; edges=[]; ids=set(); unnamed=[]; normalized_junctions=[]
    for group,kind,records in [("elements","element",objects),("relationships","relationship",edges)]:
        for parent in children(root,group):
            for item in children(parent,kind):
                oid=item.get("identifier"); typ=attr(item,"type")
                if not oid or not typ or oid in ids:
                    raise ValueError(f"missing ID/type or duplicate ID: {oid!r}")
                ids.add(oid)
                record={"id":oid,"type":typ.split(":")[-1]}
                if kind=="element":
                    name=label(item,"name")
                    if not name: unnamed.append(oid)
                    record["name"]=name or oid
                else:
                    record.update(source=item.get("source"),target=item.get("target"))
                description=label(item,"documentation")
                if description: record["description"]=description
                properties=props(item,definitions)
                if kind=="relationship" and attr(item,"accessType"):
                    properties["accessType"]=attr(item,"accessType").lower()
                if kind=="element" and record["type"] in {"AndJunction","OrJunction"}:
                    original=record["type"]
                    record["type"]=canonical_element_type(original)
                    properties["junctionType"]="and" if original=="AndJunction" else "or"
                    normalized_junctions.append({"id":oid,"source_type":original,"target_type":"Junction","junctionType":properties["junctionType"]})
                if properties: record["properties"]=properties
                records.append(record)
    if not objects:
        raise ValueError("exchange model contains no elements")
    output.mkdir(parents=True)
    for path,data in [(output/"eaops.yaml",{"name":label(root,"name") or source.stem,
                        "metamodel":{"builtin":"archimate-3.2"}}),
                      (output/"model"/"elements.yaml",objects),
                      (output/"relationships"/"relationships.yaml",edges)]:
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(yaml.safe_dump(data,sort_keys=False,allow_unicode=True),encoding="utf-8")
    repo=load_repository(output)
    issues=[x.as_dict() for x in validate(repo)]
    manifest={"input_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
              "input_elements":len(objects),"output_elements":len(repo.objects),
              "input_relationships":len(edges),"output_relationships":len(repo.relationships),
              "unnamed_elements_using_id":unnamed,"property_definitions":definitions,
              "normalized_junctions":normalized_junctions,
              "unimported_view_count":sum(local(x.tag)=="view" for x in root.iter()),
              "unimported_organization_count":sum(local(x.tag)=="organizations" for x in root.iter()),
              "issues":issues,"scope":"semantic inventory only; no lossless exchange or schema conformance claim"}
    (output/"import-manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    return manifest

def main():
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source"); p.add_argument("output")
    a=p.parse_args()
    result=import_exchange(a.source,a.output)
    print(json.dumps(result,indent=2))
    if any(x["severity"]=="error" for x in result["issues"]):
        raise SystemExit(1)

if __name__=="__main__":
    main()
