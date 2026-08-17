# Official document source rules

## Source priority

Use this order:

1. Manufacturer product page and manufacturer-hosted PDF.
2. Manufacturer documentation portal, knowledge base, or official design-resource repository.
3. Manufacturer reference-design page and files.
4. Authorized distributor page only to identify the exact ordering code or discover a manufacturer URL.

Reject anonymous mirrors, scraped datasheet sites, forum attachments, search-result snippets, and re-hosted PDFs when an official copy is unavailable. Record the official-document gap instead.

## Required document set

For each critical device, look for applicable:

- Datasheet
- Hardware Design Guide
- User Guide
- Reference Manual
- Application Note
- Errata
- Reference Design
- Package drawing and ordering information
- S-parameter, IBIS/IBIS-AMI, SPICE, thermal, and reliability models when the finding depends on them

Absence of one document type is not evidence that it does not exist. Record the searches performed and the access date.

## Exact identity gate

Before using a document for a finding, verify and record:

| Field | Required check |
|---|---|
| Manufacturer | Exact legal/brand manufacturer, including acquired-brand redirects |
| Device | Exact complete MPN or explicitly documented covered ordering-code range |
| Package | Package code/name matches the schematic/BOM |
| Pin count | Matches the selected package |
| Document | Title and document number |
| Version | Revision/edition, not merely a website update date |
| Date | Publication/revision date |
| Coverage | Document explicitly includes the exact device and package |

Mark the document `exact`, `covered-range`, `ambiguous`, or `not-applicable`. Use only `exact` or a manufacturer-explicit `covered-range` as normative evidence. Never assume that a shared family prefix, pin-compatible claim, or similar product name makes a document applicable.

## Evidence citation format

Use:

`Manufacturer, document title, document no., rev., date, section/table/figure/formula, PDF page, official URL`

Page means the displayed PDF page. If printed and PDF page numbers differ, include both. Quote only the minimum needed and paraphrase the rule.

## Conflicts and unavailable evidence

- Prefer the newest applicable official revision unless the design intentionally targets an older silicon/document revision.
- When official documents conflict, cite both, identify their dates and scope, and request manufacturer clarification.
- Treat errata as overriding affected datasheet behavior for the named silicon revision.
- If package, silicon revision, temperature grade, or ordering suffix is unknown, list the specific missing identity field.
- Do not convert a missing official source into a confirmed design defect.

## Dynamic resources and reproducibility

- Record the access date and exact official download URL for every web resource.
- Preserve document number, revision, and publication date; a product-page update date is not a document revision.
- For manufacturer-hosted models or archives, record filename, SHA-256, model version, covered order code, port/reference-plane definition, and license constraints.
- A distributor parameter table is discovery evidence, not normative electrical evidence.
- If a manufacturer page redirects after an acquisition, verify that the successor site explicitly covers the original branded order code.
