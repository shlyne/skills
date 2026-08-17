# Severity and confidence rules

Assign severity from credible consequence and likelihood. Assign confidence independently from evidence quality.

| Level | Meaning | Typical examples |
|---|---|---|
| S1 Critical | Credible safety, regulatory, destructive, or unrecoverable failure; or a high probability of board damage | Absolute-maximum violation, unsafe isolation, supply short, destructive sequencing, protection topology that creates a hazard |
| S2 Major | Likely loss of a required function, boot failure, data corruption, or interface damage requiring a board change | Wrong rail or I/O voltage, invalid boot strap, missing mandatory clock/reset condition, incorrect pin connection, absent required termination |
| S3 Moderate | Degraded margin, reliability, EMC, signal integrity, accuracy, or intermittent operation | Marginal decoupling, weak derating, questionable return path, timing/margin deficiency, suboptimal protection placement |
| S4 Minor | Maintainability, testability, documentation, or low-risk optimization issue | Ambiguous label, missing test point, optional layout improvement, non-blocking documentation inconsistency |

Do not reduce severity merely because evidence is incomplete. Instead lower confidence and classify the item as `待人工确认`. Do not assign S1 solely from a speculative chain.

## Confidence

- **High:** Exact part/package and applicable official evidence are available; PDF and netlist agree; the rule directly applies.
- **Medium:** Connectivity is confirmed and official evidence is applicable, but one non-decisive design detail or operating condition is missing.
- **Low:** Identity, operating condition, page interpretation, or document applicability is unresolved. Present as a question or information gap, never as fact.

## Disposition

Use exactly one:

- `明确错误` - the applicable requirement is violated with sufficient evidence.
- `待人工确认` - evidence or design intent is incomplete, conflicting, or ambiguous.
- `资料缺失` - required authoritative documentation or identity data could not be obtained.

Keep `资料缺失` and `待人工确认` out of confirmed-error totals.

## Verification class and lifecycle

Severity does not state where a conclusion can be verified. Add one or more of `schematic-confirmable`, `layout-dependent`, `simulation-dependent`, `measurement-dependent`, or `requirement-missing`.

Track each item as `Open`, `Resolved`, `Accepted risk`, or `Superseded`. A changed requirement may supersede a finding without making the original review wrong. Preserve the prior statement, closure evidence, reason, owner when known, and date.
