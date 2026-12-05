# Supplemental evaluation

The supplemental suite preserves the completed full-run results and measures only the remaining interoperability and historical comparison experiments.

    docker compose build research
    docker compose run --rm research supplement-smoke
    docker compose run --rm research supplement

The full supplement defaults to 30 repetitions, three warmups and three scales (100, 1,000 and 10,000 objects), for both association-heavy and heterogeneous graphs. Both historical and current implementations run sequentially in fresh child processes on the same host and identical generated YAML; alternating order reduces systematic order effects. Validation, structural impact and report stages are timed independently of YAML loading. Output hashes are compared; speedup is withheld when paired outputs differ. Timeout observations are retained, not extrapolated. Larger old report runs can exceed the time budget; use --legacy-sizes and --legacy-timeout to change the protocol, and label that change.

The two public models are ArchiSurance and ArchiMetal, downloaded from the publicly available ArchiPulse sample directory at commit 6af0d88a9de427d968d893a5dfc9d08ca5d5e5d6. Git blob checks pin the bytes. The sample models are third-party material, not covered automatically by EA-Ops licensing. No XML or converted inventories are redistributed in the result bundle; semantic identity/type/endpoint preservation, model composition, omitted views, and aggregate validation findings are measured. AndJunction and OrJunction are mapped explicitly to Junction plus the junctionType property, and the conversion is counted in the report. If network access is restricted, place the pinned files in research-inputs/public-models/ with filenames archisurance.xml and ArchiMetal.xml.

The relationship cross-check uses Linked.Archi's separate draft representation of Appendix B.5 (Kalin Maldzhanski, CC BY 4.0), comparing direct and direct-or-derived permissions separately on the common element vocabulary. The source snapshot, attribution and SHA-256 are retained. The comparison is not official normative certification; junctions or relationship endpoints outside the common vocabulary are excluded and discrepancies are reported rather than silently corrected. A local copy can be supplied as research-inputs/reference-matrix.html. A verified official allowed-triple CSV can additionally be supplied as research-inputs/matrix.csv with its provenance in matrix-source.txt; this separate optional audit is not marked completed unless executed.

The supplement writes a report.html, report.json, status.json, environment.json, individual experiment files, logs, SHA-256 manifest and a ZIP under research-results/. Open report.html locally or load report.json into the EA-Ops tools page. Review any tracked-source.patch before sharing.

## Archival

A source release and archive DOI must be created by an authorized maintainer through a repository release and a connected archival account such as Zenodo. Archive the exact tested source commit and approved result bundle(s); verify the deposited metadata, software license, third-party attribution and checksums before publishing. Cite the resulting real DOI only after it has been minted. The existing preprint DOI is not a software DOI.

The `Publish research software release` manual workflow accepts an exact tested main-branch commit and a fresh `v0.4.0` tag, generates a source ZIP with checksum, and publishes a GitHub Release. Connect the repository to Zenodo before triggering a release if using Zenodo's GitHub integration. Publishing the research data separately requires reviewing the result ZIP and third-party rights; use the archive UI to upload approved result bundles. No token is stored in this repository.
