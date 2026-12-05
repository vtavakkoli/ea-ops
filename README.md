<p align="center">
  <a href="https://vtavakkoli.github.io/ea-ops/"><img src="docs/assets/ea-ops-banner.svg" width="100%" alt="EA-Ops — Enterprise Architecture as Code. Model, validate, analyze, review and publish."></a>
</p>

<h1 align="center">EA-Ops</h1>
<p align="center"><strong>Git-native enterprise architecture repository validation, analysis and publication.</strong></p>

<p align="center">
  <a href="https://github.com/vtavakkoli/ea-ops/releases/tag/v0.4.0"><img alt="GitHub release" src="https://img.shields.io/github/v/release/vtavakkoli/ea-ops?label=Release&amp;color=2563eb"></a>
  <a href="https://doi.org/10.5281/zenodo.24871711"><img alt="Zenodo DOI" src="https://zenodo.org/badge/github/1365979902.svg"></a>
  <a href="LICENSE"><img alt="Apache-2.0 license" src="https://img.shields.io/badge/License-Apache--2.0-31587b"></a>
  <a href="pyproject.toml"><img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&amp;logoColor=white"></a>
  <a href="research/matched/README.md"><img alt="Docker Compose research" src="https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&amp;logoColor=white"></a>
  <a href="docs/modeling-guide.md"><img alt="ArchiMate 3.2 profile" src="https://img.shields.io/badge/ArchiMate-3.2%20profile-087f8c"></a>
</p>

<p align="center">
  <a href="https://github.com/vtavakkoli/ea-ops/actions/workflows/ci.yml"><img alt="Framework CI" src="https://github.com/vtavakkoli/ea-ops/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <a href="https://github.com/vtavakkoli/ea-ops/actions/workflows/pages.yml"><img alt="Product website deployment" src="https://github.com/vtavakkoli/ea-ops/actions/workflows/pages.yml/badge.svg?branch=main"></a>
  <a href="https://github.com/vtavakkoli/ea-ops/actions/workflows/tools-browser.yml"><img alt="Browser tests" src="https://github.com/vtavakkoli/ea-ops/actions/workflows/tools-browser.yml/badge.svg?branch=main"></a>
  <a href="https://github.com/vtavakkoli/ea-ops/actions/workflows/docker-research-smoke.yml"><img alt="Container research smoke" src="https://github.com/vtavakkoli/ea-ops/actions/workflows/docker-research-smoke.yml/badge.svg?branch=main"></a>
  <a href="https://github.com/vtavakkoli/ea-ops/actions/workflows/supplement-smoke.yml"><img alt="Supplemental smoke" src="https://github.com/vtavakkoli/ea-ops/actions/workflows/supplement-smoke.yml/badge.svg?branch=main"></a>
</p>

<p align="center">
  <a href="https://github.com/vtavakkoli/ea-ops/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/vtavakkoli/ea-ops?style=flat&amp;logo=github"></a>
  <a href="https://github.com/vtavakkoli/ea-ops/forks"><img alt="GitHub forks" src="https://img.shields.io/github/forks/vtavakkoli/ea-ops?style=flat&amp;logo=github"></a>
  <a href="https://github.com/vtavakkoli/ea-ops/issues"><img alt="Open issues" src="https://img.shields.io/github/issues/vtavakkoli/ea-ops"></a>
  <a href="https://github.com/vtavakkoli/ea-ops/commits/main/"><img alt="Last commit" src="https://img.shields.io/github/last-commit/vtavakkoli/ea-ops/main"></a>
  <a href="https://doi.org/10.48550/arXiv.2609.30593"><img alt="arXiv preprint" src="https://img.shields.io/badge/arXiv-2609.30593-b31b1b?logo=arxiv"></a>
</p>

<p align="center">
  <a href="https://vtavakkoli.github.io/ea-ops/"><strong>Website</strong></a> ·
  <a href="https://vtavakkoli.github.io/ea-ops/portal.html"><strong>Live architecture portal</strong></a> ·
  <a href="https://vtavakkoli.github.io/ea-ops/tools.html"><strong>Data converter</strong></a> ·
  <a href="https://vtavakkoli.github.io/ea-ops/tools.html#report"><strong>Reports</strong></a> ·
  <a href="#quick-start"><strong>Quick start</strong></a> ·
  <a href="#citation"><strong>Cite EA-Ops</strong></a>
</p>

---

## Overview

EA-Ops applies the operating model of modern software engineering to enterprise architecture. Architecture facts are stored as versioned YAML; deterministic checks validate the model; pull requests serve as architecture change requests; and the approved source generates an interactive portal and architecture reports.

**Git handles collaboration and access. EA-Ops handles architecture semantics and configurable validation policies.** No database or frontend build pipeline is required to use the generated portal.

## Explore the workspace

| Workspace | What it provides |
| --- | --- |
| [Architecture portal](https://vtavakkoli.github.io/ea-ops/portal.html) | Searchable catalogs, process views, application and technology landscapes, diagrams and governance findings. |
| [Data converter](https://vtavakkoli.github.io/ea-ops/tools.html) | Import ArchiMate Open Exchange XML or CSV catalogs; preview validation findings and export a Git-ready repository ZIP. |
| [Research reports](https://vtavakkoli.github.io/ea-ops/tools.html#report) | Inspect supplemental research JSON, download findings and print reports as PDF. |
| [Metroville reference architecture](https://github.com/vtavakkoli/ea-ops-example) | A fictional digital permit service with cross-layer dependencies, governance rules and controlled change scenarios. |

The browser converter processes files locally without uploading them. The portal uses fictional sample data; browser drafts remain local until exported and reviewed in Git.

## Core capabilities

| Capability | Description |
| --- | --- |
| Architecture as Code | YAML objects, relationships, views and configurable metamodel packs. |
| Deterministic validation | IDs, references, relationship compatibility and configurable property rules. |
| Dependency analysis | Structural, typed, directional, depth-bounded and change-aware impact policies. |
| Git-native governance | Review changes through pull requests, CI validation and semantic snapshot comparison. |
| Interactive architecture | ArchiMate-aware diagrams, search, filtering, favorites, SVG export and editable layouts. |
| Interoperability | Semantic inventory import from Open Exchange XML, CSV conversion and repository export. |
| Reproducible research | Docker experiments, raw observations, provenance, summary statistics and reports. |

## Architecture delivery workflow

```mermaid
flowchart LR
    A["Model<br/>YAML objects & relationships"] --> B["Validate<br/>Metamodel & rules"]
    B --> C["Analyze<br/>Dependencies & changes"]
    C --> D["Review<br/>Git pull request"]
    D --> E["Publish<br/>Approved architecture"]
    E --> F["Portal & reports"]
```

The repository is the source of truth; the published workspace is derived from it.

## Quick start

Requirements: Python 3.10+ and Git. The research suite additionally uses Docker Compose v2.

```bash
git clone --branch v0.4.0 https://github.com/vtavakkoli/ea-ops.git
cd ea-ops
python -m pip install -e .
eaops validate examples/sample-enterprise
eaops summary examples/sample-enterprise
eaops impact examples/sample-enterprise --id app.crm
eaops report examples/sample-enterprise -o reports/sample-architecture-report.md
eaops build examples/sample-enterprise -o site
eaops tools examples/sample-enterprise -o site/tools.html
```

Open `site/index.html` for the generated portal or `site/tools.html` for the converter and report viewer. The [live tools](https://vtavakkoli.github.io/ea-ops/tools.html) require no installation.

## Architecture model

```text
eaops.yaml       # Repository configuration and metamodel
model/           # Architecture objects
relationships/   # Typed graph edges
views/           # View definitions and optional layout positions
rules/           # Configurable governance policies
```

**Object**

```yaml
id: process.customer-onboarding
type: BusinessProcess
name: Customer Onboarding
properties:
  owner: Customer Operations
  lifecycle: active
  criticality: critical
```

**Relationship**

```yaml
id: rel.crm-onboarding
type: Serving
source: app.crm
target: process.customer-onboarding
```

**Governance rule**

```yaml
id: OWNER-001
target: {type: BusinessProcess}
require: {properties: [owner]}
severity: error
message: Every business process must have an accountable owner.
```

EA-Ops uses a pinned Archi 3.2 relationship matrix. Its supported notation includes business, application, technology, physical, strategy, motivation and implementation/migration concepts. The [modeling guide](docs/modeling-guide.md) documents the full supported vocabulary, relationship notation, process events, document representations and interactive layout editing.

## Architecture validation in CI

Use the reusable action in an architecture repository:

```yaml
name: Architecture validation
on: [push, pull_request]
permissions:
  contents: read
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: vtavakkoli/ea-ops@v0.4.0
        with:
          root: .
```

Configure required checks and approvals through GitHub branch protection. EA-Ops supplies validation and architecture impact information; GitHub controls permissions and collaboration.

## Reproducible research

The full protocol evaluates two synthetic graph families at five scales with matched repetitions, and includes fault injection, impact contracts, OPA comparison, Git workflow experiments and the Metroville reference model.

| Protocol | Configuration |
| --- | ---: |
| Maximum architecture objects | 100,000 |
| Maximum relationships | 200,000 |
| Full-run measured scalability repetitions | 300 |
| Fault-injection cases | 240 |
| Git workflow trials | 120 |
| Controlled Metroville changes | 10 |

These are protocol configurations, not a blanket claim of architecture quality or real-world effectiveness.

```bash
docker compose build research
docker compose run --rm research smoke
docker compose run --rm research full

# Additional interoperability and paired legacy experiments
docker compose run --rm research supplement-smoke
docker compose run --rm research supplement
```

Results are saved under `research-results/` with logs, environment metadata, status and checksums. The supplement generates `report.html` and `report.json`, with explicit disclosure of any skipped inputs or timeouts. Review source patches before sharing bundles.

- [Full evaluation protocol](research/matched/README.md)
- [Supplemental experiments](research/matched/supplement.md)
- [Evaluation scope and limitations](research/matched/evaluation-scope.md)
- [Historical observations](research/revision/README.md)

## Documentation

| Guide | Description |
| --- | --- |
| [Daily architecture workflow](docs/daily-workflow.md) | Search, navigate, prepare reviews and export architecture context. |
| [Architecture modeling and notation](docs/modeling-guide.md) | Supported concepts, relationship properties and layout editing. |
| [Impact policy](docs/impact-policy.md) | Traversal semantics, assumptions and limitations. |
| [Research and reproducibility](research/matched/README.md) | Run and interpret the Docker evaluation. |
| [Changelog](CHANGELOG.md) | Software changes and release history. |

## Citation

**Software development:** Vahid Tavakkoli and Kabeh Mohsenzadegan.

| Resource | Persistent identifier |
| --- | --- |
| EA-Ops 0.4.0 software archive | [10.5281/zenodo.24871712](https://doi.org/10.5281/zenodo.24871712) |
| Software collection (all versions) | [10.5281/zenodo.24871711](https://doi.org/10.5281/zenodo.24871711) |
| Associated research preprint | [10.48550/arXiv.2609.30593](https://doi.org/10.48550/arXiv.2609.30593) |
| Versioned source release | [GitHub v0.4.0](https://github.com/vtavakkoli/ea-ops/releases/tag/v0.4.0) |

```bibtex
@software{tavakkoli2026eaops,
  author    = {Tavakkoli, Vahid and Mohsenzadegan, Kabeh},
  title     = {EA-Ops: Git-native Enterprise Architecture Operations},
  version   = {0.4.0},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24871712},
  url       = {https://doi.org/10.5281/zenodo.24871712}
}
```

See [CITATION.cff](CITATION.cff) for project citation metadata. The published software archive is separate from the research result bundles; creator metadata on the existing Zenodo record should be aligned with the project credits if necessary.

## Project status and contribution

EA-Ops is an alpha reference implementation. The built-in profile checks supported relationships against the pinned Archi 3.2 matrix; it does not claim complete normative ArchiMate conformance, organizational deployment effectiveness or Open Group certification. The importer preserves semantic inventory rather than lossless diagram exchange.

Future work includes stricter normative rule packs, richer architecture ownership review, cross-repository composition, decision records and signed package publication.

See [CONTRIBUTING.md](CONTRIBUTING.md), [GOVERNANCE.md](GOVERNANCE.md) and [SECURITY.md](SECURITY.md). Report bugs and feature requests in [GitHub Issues](https://github.com/vtavakkoli/ea-ops/issues).

## License

[Apache License 2.0](LICENSE). See [NOTICE](NOTICE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). ArchiMate is a trademark of The Open Group. EA-Ops is not affiliated with or endorsed by The Open Group.

<p align="center"><strong>One architecture repository. Reviewed changes. Reproducible views.</strong></p>
