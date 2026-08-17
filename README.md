# review-schematic-datasheets

Codex Skill for evidence-led review of any electronic schematic PDF together with its connectivity netlist, BOM, project requirements, exact manufacturer documents, and applicable verification evidence.

## Capabilities

- Cross-checks PDF, netlist, BOM, revision, reference set, and exact-part identity.
- Starts from the project's intended use, operating states, environment, requirements, and acceptance criteria.
- Accepts KiCad XML and normalized CSV/TSV connectivity.
- Integrates with `cadence-schematic-parser` through `cadence_connections.csv` and `cadence_design.json`.
- Keeps confirmed errors separate from questions and missing authoritative evidence.
- Selects relevant checks for analog, digital, power, embedded, control, sensing, communications, high-speed, mixed-signal, RF/microwave, and other electronic designs.
- Adds assembly-variant, cross-board, requirement, layout, simulation, and measurement review gates.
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

The Chinese Word guide in `docs/` covers preparation, triggering, intended-use scoping, execution, report interpretation, optional Cadence/RF paths, exception handling, and a presentation-ready demo script.

## Safety and scope

The Skill does not modify source schematics. It does not guess incomplete part numbers, substitute unofficial mirrors for missing manufacturer documents, or claim fitness for purpose, safety, layout, RF, thermal, EMC, or measurement performance from schematic connectivity alone.
