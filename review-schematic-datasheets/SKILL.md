---
name: review-schematic-datasheets
description: Review any electronic schematic PDF together with its corresponding netlist, including Cadence Capture/OrCAD PST exports, and optionally a BOM, assembly variants, project requirements, prior revisions, and datasheets. Use for analog, digital, power, embedded, control, sensing, communication, high-speed, mixed-signal, RF/microwave, or other circuit projects when a user asks to verify connectivity, identify exact device part numbers, find authoritative manufacturer documentation, detect design issues, optimize a circuit, cross-check PDF/netlist/BOM consistency, or produce an evidence-backed S1-S4 report. Establish the project's intended use, operating conditions, requirements, and acceptance criteria before selecting applicable checks.
---

# Review Schematic Datasheets

Perform an evidence-led review. Do not edit the schematic, PCB, netlist, or BOM. Produce a review report and supporting analysis artifacts only.

## 1. Establish the review contract

Require a schematic PDF and a corresponding netlist. Accept optional BOM, project purpose and requirements, assembly/variant table, existing official datasheets, prior review, previous analysis JSON, PCB/library evidence, simulations, and measurements.

Before reaching design conclusions:

1. Inventory each input with filename, SHA-256, revision, export date, and declared design name.
2. Render and visually inspect every PDF page. Text extraction is only an aid.
3. Establish the project's intended use and system role; normal, startup, shutdown, maintenance, and credible fault states; input/output ranges, loads, rails, interfaces, and companion systems; environmental, safety, regulatory, reliability, production, and service constraints; and acceptance or verification criteria.
4. Identify the intended build variant, fitted/DNP state, firmware/configuration assumptions, operating modes, board interconnections, and applicable requirements.
5. Apply the intended-use and artifact-consistency gates in [references/review-gates.md](references/review-gates.md).
6. Treat a mismatch as a blocked review. Treat an unknown revision as a documented limitation, not a match.

If purpose, operating conditions, or acceptance criteria are missing, ask targeted questions and classify affected pass/fail conclusions as `requirement-missing`. Continue only with conclusions that do not depend on the missing information. Never claim that the design is fit for its intended use while the intended use is undefined.

Do not infer that files are from the same design merely because their names are similar. A matching reference set strengthens provenance but does not prove revision identity.

## 2. Build the connectivity model

For KiCad XML or normalized CSV/TSV, run:

`python scripts/analyze_design_inputs.py --pdf <schematic.pdf> --netlist <netlist> [--bom <bom.csv>] --output <analysis.json>`

For Cadence Capture/OrCAD PST exports, use `$cadence-schematic-parser` first. Feed its normalized outputs into this skill:

`python scripts/analyze_design_inputs.py --pdf <schematic.pdf> --netlist <cadence_connections.csv> [--bom <bom.csv>] --cadence-json <cadence_design.json> --output <analysis.json>`

Inspect `artifact_consistency`, `unresolved_parts`, `identity_conflicts`, `structural_findings`, `cadence`, and `warnings` before reviewing circuits. Cadence validation errors block connectivity conclusions. Preserve native warnings:

- `ORCAP-36038`: inspect the named pin/net; it can indicate a no-connect marker that did not remove actual connectivity.
- `ORCAP-36042`: preserve as a logical power/ground rename record; do not automatically call it a design error.

The netlist is the connectivity authority. The PDF provides page, symbol, hierarchy, notes, and visual intent. Every claimed PDF connection must be cross-confirmed against the netlist. If they disagree, report the disagreement.

Never infer manufacturer or MPN from a generic VALUE, PART_NAME, library symbol, footprint, or family prefix. Never discard zero placeholders or collapse physical pins in multi-slot parts. Exact package and pin numbers do not prove that the footprint geometry or pin-1 orientation is correct; require library/PCB evidence.

## 3. Resolve parts and documents

Read [references/official-source-rules.md](references/official-source-rules.md). Keep incomplete order codes, ambiguous suffixes, wildcard variants, and BOM/netlist conflicts in the confirmation queue. Do not guess.

For each critical device, record a document ledger with manufacturer, exact orderable MPN, package, pin count, document type, title, document number, revision, publication date, official URL, access date, and coverage status. Use authorized distributors only to discover an official link or assist with ordering-code confirmation.

Never directly apply documents for a similar device or family member. If official evidence is unavailable, record the missing item; do not replace it with an unattributed mirror.

## 4. Review by applicable category

Read [references/category-checklists.md](references/category-checklists.md). Use the submitted project's purpose, operating states, interfaces, environment, and acceptance criteria to select applicable categories. Do not make any one domain the default scope.

Always perform the global baseline checks for artifact consistency, exact part identity, power/ground completeness, protection, unused/NC pins, derating, assembly variants, and cross-board assumptions. Then apply only the category checks present in or required by the design, such as power conversion, embedded/digital, analog/sensing/control, memory, clocks, wired/wireless interfaces, isolation/safety, high-speed, or RF/microwave. For RF, microwave, high-power injection, monitoring, or nanosecond-envelope/pulse projects, also read [references/rf-microwave-checklist.md](references/rf-microwave-checklist.md).

For every candidate issue:

1. Trace the complete net through the connectivity model.
2. Locate the corresponding PDF page and design note.
3. Confirm the exact fitted part and affected variant.
4. Cite the exact official section, table, figure, formula, or PDF page.
5. State calculations, assumptions, and missing operating conditions.
6. Separate schematic-confirmable facts from layout, simulation, measurement, and requirement dependencies.
7. State what evidence would confirm, falsify, or close the finding.

Do not claim fitness for intended use, safety or regulatory compliance, RF performance, signal integrity, thermal margin, EMC performance, footprint correctness, or system-level compatibility from schematic connectivity alone.

## 5. Classify findings independently

Read [references/severity-rules.md](references/severity-rules.md). Record three independent axes:

- severity: `S1`, `S2`, `S3`, or `S4` from consequence and credible likelihood;
- confidence: `High`, `Medium`, or `Low` from evidence quality;
- disposition: `明确错误`, `待人工确认`, or `资料缺失`.

Also assign one or more verification classes:

- `schematic-confirmable`
- `layout-dependent`
- `simulation-dependent`
- `measurement-dependent`
- `requirement-missing`

Missing evidence is not a design error. A closed or superseded finding remains in history with the requirement change, evidence, reason, and date; never silently delete it.

## 6. Compare revisions when applicable

After design changes, require PDF, netlist, and BOM to be re-exported from the same source revision. Analyze both releases, then run:

`python scripts/compare_design_revisions.py --old <old-analysis.json> --new <new-analysis.json> --output <delta.json>`

Review every changed MPN, footprint, reference, net, and pin connection. A delta is a review target, not automatically a defect. Re-open findings whose assumptions, requirements, affected variant, board interface, or evidence changed.

## 7. Report and final checks

Copy [assets/review-report-template.md](assets/review-report-template.md). Every issue must include issue ID, severity, PDF page, reference/pin, net, affected variant, relevant purpose/requirement/acceptance criterion, description, official evidence, consequence, recommendation, confidence, disposition, verification class, source URL/document version, and closure criteria.

Before delivery verify:

- artifact consistency and parser warnings are explicit;
- intended use, operating conditions, applicable requirements, and acceptance criteria are explicit, or their absence is reported as `requirement-missing`;
- all PDF connectivity claims are confirmed by the netlist;
- every normative citation matches exact manufacturer, MPN, package, pin count, document revision, and date;
- citations identify a section/table/figure/formula/page, not only a URL;
- assembly variants and cross-board dependencies are not conflated;
- ideal formulas are labeled as screening calculations when parasitics matter;
- confirmed errors, questions, and evidence gaps are separately totaled;
- no source design artifact was modified.
