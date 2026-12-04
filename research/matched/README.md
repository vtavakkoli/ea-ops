# EA-Ops 0.4.0 matched research protocol

Run from a clean checkout on a dedicated Linux host, with one Python environment and no competing jobs:
```sh
python -m pip install -e . PyYAML==6.0.2
python -m benchmarks.matched_evaluation --output /tmp/eaops-smoke --smoke
python -m benchmarks.matched_evaluation --output /tmp/eaops-final
```

The full protocol uses 30 measured repetitions, three warmups, five scales and two graph families in a single sequential process; it also repeats the eight regression checks on 30 topology variants. Record host isolation and hardware metadata separately; use the exact same host for legacy comparisons. All stages checkpoint raw measurements; outputs contain a source commit and hashes. Do not mix smoke results with the paper. Report/portal times include revalidation of the loaded repository but exclude YAML parsing. The stage called gate is load plus validate; it is not an end-to-end remote CI latency.

Impact cases use fixed, declared synthetic service availability and ownership contracts, with manually specified expected sets, not an oracle implementing the same graph traversal. These are small controlled scenarios, not a general business-impact ground truth. Owner handoff and bounded propagation intentionally expose misses. Extend with independently labeled cases before claiming practical effectiveness.

No confidential organizational data is required or included. Public model exchange/import, an independent normative matrix comparison, matched legacy/competitor performance, Metroville full rerun, Git workflow evaluation and archival deposit still require separate evidence. Do not claim completion until results are collected.
