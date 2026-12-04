# Coverage and evidence status

No confidential organizational data is included. An authorized future study would be welcome, but disclosure permission has not been granted.

- Matched benchmark: one host, 30 measured repetitions, both graph families. Separate YAML loading, loaded validation, and report/portal generation including revalidation. Collect full raw results before publication.
- Impact: fixed synthetic contracts with expected sets, precision/recall/F1 and false negatives. These are not expert-validated real business outcomes.
- OPA: fixed regression catalog, external Rego v1 baseline. Measure preparation and process startup separately. Not a complete comparison of arbitrary policy expressiveness.
- Git: single model file versus per-object serialization, local merge conflicts and gate latency. Not hosted PR latency or incremental validation.
- Importer: semantic inventory only; independently sourced public model evaluation remains necessary.
- Matrix audit: requires independently sourced exhaustive reference table, not a copy of the tested Archi matrix.
- Remaining: full runs, Metroville rerun and richer independently labeled scenarios, matched legacy timing, Archi/jArchi and other baselines, public datasets, independent reference, publication figures and manuscript, archival DOI.

Commands after installation:
```sh
python -m benchmarks.git_workflow --size 1000 --repetitions 30 --output /tmp/git-review.json
python -m benchmarks.opa_baseline --root PATH_TO_FAULT_CASES --output /tmp/opa.csv
python -m eaops.exchange PUBLIC_MODEL.xml /tmp/imported-model
python -m benchmarks.matrix_audit --reference REFERENCE.csv --source 'Independent reference provenance' --output /tmp/matrix.json
```
