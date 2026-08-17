# Review gates

Apply these gates before assigning electrical findings.

## Intended use and requirements

| Check | Pass condition | If not satisfied |
|---|---|---|
| Project purpose and system role | Intended product, user scenario, and circuit role are explicit | Do not claim fitness for purpose; ask a targeted question |
| Operating states | Normal, startup, shutdown, maintenance, and credible fault states are identified as applicable | Mark state-dependent conclusions `requirement-missing` |
| Electrical envelope | Input/output ranges, rails, tolerances, loads, interfaces, and companion systems are declared | Show assumptions; do not choose a pass/fail threshold silently |
| Environment and obligations | Temperature, humidity, altitude, EMC, isolation/safety, regulatory, reliability, lifecycle, and service constraints are declared as applicable | Limit the review to supplied conditions and list missing obligations |
| Acceptance criteria | Functional, electrical, production-test, simulation, or measurement thresholds are defined | Record the missing criterion and the evidence needed to close it |

Use these answers to route the category checklist. A category is applicable because the design contains it or the project purpose requires it—not because it is a default domain of this Skill.

## Artifact consistency

| Check | Pass condition | If not satisfied |
|---|---|---|
| PDF ↔ netlist identity | Explicit design/revision identifiers agree | Mismatch blocks review; unknown is a stated limitation |
| Netlist ↔ BOM reference set | Same fitted-scope reference set after case normalization | List netlist-only, BOM-only, and case-only differences separately |
| Part identity | Manufacturer, exact orderable MPN, package, and pin count agree | Preserve each conflicting value; do not silently overwrite |
| Assembly variant | Reviewed build and DNP/DNI choices are explicit | Do not assume alternatives are simultaneously fitted |
| Parser integrity | No validation errors; native warnings reviewed | Validation errors block connectivity conclusions |
| Cross-board identity | Mating board, connector map, FPGA/package/XDC, and bank rails are exact | Classify system conclusions as pending confirmation |

A matching filename, title, or reference set alone does not prove a common revision. For tools that do not embed revision metadata, request an export manifest, source-control identifier, timestamp set, or signed release package.

## Evidence sufficiency

| Verification class | What the evidence can establish |
|---|---|
| `schematic-confirmable` | Pin/net topology, explicit values, exact-device requirements, arithmetic using declared conditions |
| `layout-dependent` | Placement, return path, creepage, coupling, controlled impedance, footprint geometry/orientation |
| `simulation-dependent` | Stability, transient stress, timing margin, RF response under a declared model |
| `measurement-dependent` | S-parameters, eye/BER, EMC result, actual transient peak, thermal result, or other physical performance |
| `requirement-missing` | Pass/fail cannot be selected before the operating or acceptance requirement is supplied |

One issue can have more than one class. Never convert a measurement-dependent claim into `schematic-confirmable` merely because a plausible ideal formula exists.

## Finding lifecycle

Use `Open`, `Resolved`, `Accepted risk`, or `Superseded`. Closing evidence must identify the revised artifact, requirement, simulation, or measurement and its date. If a customer requirement changes, preserve the old finding and link the change that made it inapplicable.
