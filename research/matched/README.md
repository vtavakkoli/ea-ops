# EA-Ops 0.4.0 research protocol

## Container workflow

On a dedicated host with Docker Compose v2:

```sh
docker compose build research
docker compose run --rm research smoke
docker compose run --rm research full
```

The smoke run uses small models and two repetitions; the full run measures 300 repetitions across five sizes (100 to 100,000 objects) and two graph families, with three warmups per size and 240 injected regression cases. It also executes the OPA baseline, synthetic impact contracts, Git workflow measurements, the pinned Metroville scenarios and roadmap. Tests and measurements run sequentially in one container; no GPU is needed. Avoid competing workloads and record the Docker host's hardware and resource limits.

Tracked source modifications do not block execution; the suite records their status and a patch for reproducibility. Review patches before sharing results, and use a clean checkout for final publication measurements when possible.

Outputs and ZIP bundles are written to research-results/ on the host. Each stage has logs and status; partial bundles are saved if a stage fails. A failed stage causes a nonzero exit; optional inputs that were not supplied are explicitly recorded as not run. The matrix cache verifies downloaded bytes against the pinned Git blob identity. The first run and Metroville checkout require network access.

For optional independent evaluation, place authorized public ArchiMate Exchange XML files in research-inputs/public-models/, and an independently sourced exhaustive CSV of allowed triples (columns source,relationship,target) in research-inputs/matrix.csv with provenance in research-inputs/matrix-source.txt. Never use confidential organizational records. Optional checks remain unmeasured when inputs are missing.

## Measurement boundaries

The gate is YAML loading plus validation. Report and portal stages start with a loaded model and include revalidation but exclude YAML parsing. The full-gate measurement is not a remote pull-request latency measurement. Peak RSS is cumulative process high-water, not an isolated per-stage memory estimate. Metadata records the source commit, Python version, CPU, memory, cgroup limits and result hashes. A Docker image tag alone does not pin the entire underlying hardware environment.

See [evaluation scope](evaluation-scope.md) for limitations. Historical results remain in their original directories.
