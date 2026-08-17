# review-schematic-datasheets

Codex Skill for evidence-led review of schematic PDFs, connectivity netlists, BOMs, exact manufacturer documents, and applicable RF/microwave verification evidence.

## Capabilities

- Cross-checks PDF, netlist, BOM, revision, reference set, and exact-part identity.
- Accepts KiCad XML and normalized CSV/TSV connectivity.
- Integrates with `cadence-schematic-parser` through `cadence_connections.csv` and `cadence_design.json`.
- Keeps confirmed errors separate from questions and missing authoritative evidence.
- Adds assembly-variant, cross-board, layout/simulation/measurement, and RF/microwave review gates.
- Produces S1–S4 findings with exact document citations and closure criteria.
- Compares two analysis releases at component, identity, net, and physical-pin level.

## Repository layout

```text
review-schematic-datasheets/
  SKILL.md
  agents/openai.yaml
  assets/review-report-template.md
  references/
  scripts/analyze_design_inputs.py
  scripts/compare_design_revisions.py
tests/
docs/review-schematic-datasheets-使用说明.docx
tools/build_usage_guide.py
```

## Local validation

```powershell
python -m unittest discover -s tests -v
python C:\Users\lenovo\.codex\skills\.system\skill-creator\scripts\quick_validate.py review-schematic-datasheets
```

## Installation

Copy the `review-schematic-datasheets` directory into the active Codex skills directory, then restart or reopen the Codex session. Keep `cadence-schematic-parser` installed when reviewing Cadence PST exports.

The Chinese Word guide in `docs/` covers preparation, triggering, execution, report interpretation, Cadence/RF paths, exception handling, and a presentation-ready demo script.

## Safety and scope

The Skill does not modify source schematics. It does not guess incomplete part numbers, substitute unofficial mirrors for missing manufacturer documents, or claim layout/RF/measurement performance from schematic connectivity alone.
