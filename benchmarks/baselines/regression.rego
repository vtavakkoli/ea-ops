package eaops.regression
import rego.v1
ids := {o.id | some o in input.objects} | {r.id | some r in input.relationships}
errors contains ["MISSING_SOURCE", r.id] if {
 some r in input.relationships
 not r.source in ids
}
errors contains ["MISSING_TARGET", r.id] if {
 some r in input.relationships
 not r.target in ids
}
errors contains ["INVALID_RELATIONSHIP", r.id] if {
 some r in input.relationships
 some s in input.objects
 some t in input.objects
 s.id == r.source
 t.id == r.target
 not r.type in object.get(input.allowed, concat("|", [s.type,t.type]), [])
}
errors contains ["DUPLICATE_ID", id] if {
 some id in {o.id | some o in input.objects}
 count([o | some o in input.objects; o.id == id]) > 1
}
required := {
 "ApplicationComponent": ["BENCH-APP-REQUIRED", ["owner","lifecycle"]],
 "BusinessProcess": ["BENCH-PROC-REQUIRED", ["owner","lifecycle","criticality"]],
 "DataObject": ["BENCH-DATA-REQUIRED", ["owner","classification"]],
 "Requirement": ["BENCH-REQ-REQUIRED", ["owner","status"]]
}
errors contains [rule[0], o.id] if {
 some o in input.objects
 rule := required[o.type]
 some p in rule[1]
 object.get(object.get(o,"properties",{}),p,"") in ["",null,false,0]
}
errors contains ["BENCH-LIFECYCLE", o.id] if {
 some o in input.objects
 o.type == "ApplicationComponent"
 value := object.get(object.get(o,"properties",{}),"lifecycle",null)
 value != null
 not value in ["active","strategic","tolerate","migrate","eliminate"]
}
