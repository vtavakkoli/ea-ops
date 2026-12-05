# Architecture modeling and notation

[Return to EA-Ops](../README.md)

## ArchiMate 3.2 notation-aware portal

The generated repository portal renders architecture elements according to their semantic type instead of drawing every object as a generic rectangle. It includes a built-in **Notation** page so architects can inspect the supported visual vocabulary directly in the generated site.

The profile now covers the element families used by the ArchiMate 3.2 reference cards:

- **Strategy** — Resource, Capability, Value Stream, Course of Action
- **Business** — Actor, Role, Collaboration, Interface, Process, Function, Interaction, Event, Service, Object, Contract, Representation, Product
- **Application** — Component, Collaboration, Interface, Function, Interaction, Process, Event, Service, Data Object
- **Technology & Physical** — Node, Device, System Software, Collaboration, Interface, Path, Communication Network, Function, Process, Interaction, Event, Service, Artifact, Equipment, Facility, Distribution Network, Material
- **Motivation** — Stakeholder, Driver, Assessment, Goal, Outcome, Principle, Requirement, Constraint, Meaning, Value
- **Implementation & Migration** — Work Package, Deliverable, Implementation Event, Plateau, Gap
- **Composite / connector concepts** — Grouping, Location and Junction

Relationship rendering follows the ArchiMate visual grammar for **Composition, Aggregation, Assignment, Realization, Serving, Access, Influence, Triggering, Flow, Specialization and Association**. Junctions are stored by EA-Ops as graph nodes so relationship routing can remain representable in YAML.

Relationship presentation properties can make the notation more precise:

```yaml
- id: rel.read-customer
  type: Access
  source: process.review-customer
  target: data.customer
  properties:
    accessType: read       # access | read | write | read-write

- id: rel.driver-goal
  type: Influence
  source: driver.digital-first
  target: goal.self-service
  properties:
    strength: "++"

- id: rel.context
  type: Association
  source: capability.service-delivery
  target: stakeholder.customer
  properties:
    directed: true
```

For Access, EA-Ops keeps the model direction from behavior/active structure to passive structure while the visual arrow reflects `read`, `write` or `read-write` access.

## Process events and documents

EA-Ops keeps the semantic model ArchiMate-based. A process event is modeled as a `BusinessEvent`; a document-like human-readable form is modeled as a `Representation` rather than inventing a document element type.

```yaml
- id: event.payment-window-opened
  type: BusinessEvent
  name: Payment Window Opened
  properties:
    owner: Finance
    eventKind: timer

- id: representation.decision-letter
  type: Representation
  name: Permit Decision Letter
  properties:
    owner: Permit Office
    format: PDF
```

`eventKind` is an **EA-Ops presentation extension**, not a new ArchiMate element type. The interactive portal recognizes `message`, `timer`, `signal`, `manual`, and `error` and adds a small visual cue while retaining the semantic event type.

## Interactive layouts as code

Views can keep architect-curated coordinates in Git:

```yaml
id: view.permit-process
name: Permit Process
root: process.submit-permit
layout:
  direction: LR
  positions:
    event.request-received: {x: 120, y: 235}
    process.submit-permit: {x: 340, y: 235}
    representation.application-pdf: {x: 340, y: 540}
```

The generated portal supports:

- layered automatic layout for process, application, data and technology context;
- drag-and-drop movement of architecture objects with relationship rerouting;
- grid snapping, zoom controls and architect-curated Git positions;
- automatic browser-local draft persistence while an architect experiments;
- **Reset to Git** to restore committed coordinates;
- **Auto layout** to recalculate a clean layout;
- **Copy layout YAML** and **Download YAML** to persist coordinates;
- **Edit view in GitHub** to open the actual view file and commit the exported layout through the normal Git/PR workflow.

The Git repository remains the source of truth. Browser-local positioning is intentionally a draft until the exported `layout.positions` is committed and reviewed.

See the [daily workflow](daily-workflow.md) and [impact policy](impact-policy.md) for additional guidance.
