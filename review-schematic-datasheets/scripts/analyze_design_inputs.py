#!/usr/bin/env python3
"""Build a provenance-preserving schematic review model.

Supported connectivity inputs:
- KiCad XML netlists (.net/.xml)
- normalized CSV/TSV connection tables
- cadence_connections.csv produced by cadence-schematic-parser

This script never guesses manufacturer identities or electrical intent.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable


GENERIC_VALUE_RE = re.compile(
    r"^(?:\d+(?:\.\d+)?\s*(?:[pnumkM]?[FHRΩ]|V|A|W|%)(?:\s+\d+%?)?|"
    r"R|C|L|D|Q|LED|MCU|FPGA|ADC|DAC|OPAMP|TRANSCEIVER|CONNECTOR|"
    r"CRYSTAL|OSCILLATOR|FUSE|TVS|ESD|USB-ESD)$",
    re.IGNORECASE,
)
PLACEHOLDER_RE = re.compile(r"(?:^|[-_\s])(?:TBD|TBC|UNKNOWN|DNP|DNM|N/?A)(?:$|[-_\s])", re.I)
WILDCARD_RE = re.compile(r"[*?]|\bX{2,}\b", re.I)
REV_PATTERNS = [
    re.compile(r"\b(?:REV(?:ISION)?|版本)\s*[:#-]?\s*([A-Z0-9][A-Z0-9._-]{0,15})\b", re.I),
    re.compile(r"\bDOC(?:UMENT)?\s+VERSION\s*[:#-]?\s*([A-Z0-9][A-Z0-9._-]{0,15})\b", re.I),
]
TITLE_PATTERNS = [re.compile(r"\b(?:DESIGN|PROJECT|TITLE|项目|设计)\s*[:#-]\s*([^\r\n]{2,100})", re.I)]
REF_RE = re.compile(r"^[A-Za-z]+[A-Za-z0-9_-]*\d+[A-Za-z0-9_-]*$")
DRIVER_TYPES = {"output", "power_out", "power output", "powerout"}


def clean(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def normalized(value: Any) -> str:
    return re.sub(r"[^A-Z0-9]", "", clean(value).upper())


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def first_match(text: str, patterns: list[re.Pattern[str]]) -> str:
    for pattern in patterns:
        match = pattern.search(text)
        if match:
            return clean(match.group(1))
    return ""


def extract_pdf(path: Path) -> dict[str, Any]:
    try:
        import pdfplumber
    except ImportError as exc:
        raise RuntimeError("pdfplumber is required to inspect PDF metadata and text") from exc
    pages: list[dict[str, Any]] = []
    all_text: list[str] = []
    with pdfplumber.open(path) as pdf:
        if not pdf.pages:
            raise ValueError("PDF has no pages")
        for number, page in enumerate(pdf.pages, 1):
            text = page.extract_text() or ""
            pages.append({"page": number, "text_chars": len(text), "text": text})
            all_text.append(text)
    joined = "\n".join(all_text)
    return {
        "page_count": len(pages),
        "revision": first_match(joined, REV_PATTERNS),
        "title": first_match(joined, TITLE_PATTERNS),
        "pages": pages,
    }


def local_tag(element: ET.Element) -> str:
    return element.tag.rsplit("}", 1)[-1].lower()


def children(element: ET.Element, name: str) -> Iterable[ET.Element]:
    wanted = name.lower()
    return (child for child in element if local_tag(child) == wanted)


def descendants(root: ET.Element, name: str) -> Iterable[ET.Element]:
    wanted = name.lower()
    return (element for element in root.iter() if local_tag(element) == wanted)


def child_text(element: ET.Element, name: str) -> str:
    child = next(children(element, name), None)
    return clean(child.text if child is not None else "")


def pick(row: dict[str, str], names: list[str]) -> str:
    for name in names:
        value = row.get(normalized(name), "")
        if value:
            return value
    return ""


def empty_component(ref: str) -> dict[str, Any]:
    return {
        "reference": ref, "value": "", "manufacturer": "", "mpn": "", "footprint": "",
        "datasheet_field": "", "library_part": "", "sheet": "", "pins": [],
        "identity_conflicts": [], "assembly": {},
    }


def parse_kicad_xml(path: Path) -> dict[str, Any]:
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as exc:
        raise ValueError(f"Malformed XML netlist: {exc}") from exc
    component_elements = list(descendants(root, "comp"))
    net_elements = list(descendants(root, "net"))
    if not component_elements and not net_elements:
        raise ValueError("XML does not contain KiCad-style <comp> or <net> records")
    metadata = {"revision": "", "title": "", "date": "", "source": ""}
    design = next(descendants(root, "design"), None)
    if design is not None:
        metadata.update(source=child_text(design, "source"), date=child_text(design, "date"))
        title_block = next(descendants(design, "title_block"), None)
        if title_block is not None:
            metadata.update(title=child_text(title_block, "title"), revision=child_text(title_block, "rev"))
    components: dict[str, dict[str, Any]] = {}
    for comp in component_elements:
        ref = clean(comp.attrib.get("ref"))
        if not ref:
            continue
        fields: dict[str, str] = {}
        fields_element = next(children(comp, "fields"), None)
        if fields_element is not None:
            for field in children(fields_element, "field"):
                fields[normalized(field.attrib.get("name", ""))] = clean(field.text)
        libsource = next(children(comp, "libsource"), None)
        item = empty_component(ref)
        item.update(
            value=child_text(comp, "value"),
            manufacturer=pick(fields, ["MANUFACTURER", "MFR", "MFG"]),
            mpn=pick(fields, ["MPN", "MANUFACTURERPARTNUMBER", "MFRPARTNUMBER", "PARTNUMBER"]),
            footprint=child_text(comp, "footprint"), datasheet_field=child_text(comp, "datasheet"),
            library_part=clean(libsource.attrib.get("part")) if libsource is not None else "",
            sheet=clean((next(children(comp, "sheetpath"), ET.Element("x"))).attrib.get("names")),
        )
        components[ref] = item
    nets: list[dict[str, Any]] = []
    for net in net_elements:
        name = clean(net.attrib.get("name"))
        nodes: list[dict[str, str]] = []
        for node in children(net, "node"):
            item = {"reference": clean(node.attrib.get("ref")), "pin": clean(node.attrib.get("pin")),
                    "pin_function": clean(node.attrib.get("pinfunction")), "pin_type": clean(node.attrib.get("pintype"))}
            nodes.append(item)
            if item["reference"] in components:
                components[item["reference"]]["pins"].append(
                    {"pin": item["pin"], "net": name, "function": item["pin_function"], "type": item["pin_type"]}
                )
        nets.append({"code": clean(net.attrib.get("code")), "name": name, "nodes": nodes})
    return {"format": "kicad-xml", "metadata": metadata, "components": components, "nets": nets}


def read_tabular(path: Path) -> tuple[list[dict[str, str]], str, int]:
    """Read CSV/TSV/BOM, tolerating delimiter declarations and report preambles."""
    lines = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    if not lines:
        raise ValueError(f"Tabular file is empty: {path}")
    declared = ""
    for line in lines[:5]:
        match = re.match(r"^sep=(.)$", line.strip(), re.I)
        if match:
            declared = match.group(1)
    aliases = {normalized(x) for x in ("reference", "references", "ref", "designator")}
    header_index = -1
    delimiter = declared
    for index, line in enumerate(lines[:100]):
        if re.match(r"^sep=.$", line.strip(), re.I):
            continue
        candidates = [delimiter] if delimiter else ["\t", ";", ","]
        for candidate in candidates:
            cells = [normalized(cell) for cell in next(csv.reader([line], delimiter=candidate))]
            if aliases.intersection(cells):
                header_index, delimiter = index, candidate
                break
        if header_index >= 0:
            break
    if header_index < 0:
        raise ValueError("No reference/designator header found in tabular file")
    reader = csv.DictReader(lines[header_index:], delimiter=delimiter)
    rows = [{normalized(k): clean(v) for k, v in row.items() if k is not None} for row in reader]
    return [row for row in rows if any(row.values())], delimiter, header_index + 1


def parse_tabular_netlist(path: Path) -> dict[str, Any]:
    rows, _, header_line = read_tabular(path)
    if not rows:
        raise ValueError("Tabular netlist has no data rows")
    components: dict[str, dict[str, Any]] = {}
    net_nodes: dict[str, list[dict[str, str]]] = defaultdict(list)
    for index, row in enumerate(rows, header_line + 1):
        ref = pick(row, ["REFERENCE", "REF", "DESIGNATOR"])
        pin = pick(row, ["PIN", "PINNUMBER", "PAD"])
        net = pick(row, ["NET", "NETNAME", "SIGNAL"])
        if not ref:
            raise ValueError(f"Tabular netlist row {index} has no reference/designator")
        component = components.setdefault(ref, empty_component(ref))
        source_values = {
            "value": pick(row, ["VALUE", "COMMENT", "DESCRIPTION"]),
            "manufacturer": pick(row, ["MANUFACTURER", "MFR", "MFG"]),
            "mpn": pick(row, ["MPN", "MANUFACTURERPARTNUMBER", "PARTNUMBER"]),
            "footprint": pick(row, ["FOOTPRINT", "PACKAGE"]),
            "sheet": pick(row, ["SHEET", "PAGE"]),
            "library_part": pick(row, ["LIBRARYPART", "PRIMITIVE"]),
        }
        for field, value in source_values.items():
            if value and not component[field]:
                component[field] = value
        if pin or net:
            pin_data = {"pin": pin, "net": net, "function": pick(row, ["PINFUNCTION", "FUNCTION"]),
                        "type": pick(row, ["PINTYPE", "ELECTRICALTYPE"])}
            component["pins"].append(pin_data)
            net_nodes[net].append({"reference": ref, "pin": pin, "pin_function": pin_data["function"],
                                   "pin_type": pin_data["type"]})
    metadata_row = rows[0]
    metadata = {"revision": pick(metadata_row, ["REVISION", "REV"]),
                "title": pick(metadata_row, ["DESIGN", "PROJECT", "TITLE"]),
                "date": pick(metadata_row, ["DATE"]), "source": str(path)}
    fmt = "cadence-connections-csv" if "PRIMITIVE" in metadata_row or "LIBRARYPART" in metadata_row else "tabular"
    nets = [{"code": "", "name": name, "nodes": nodes} for name, nodes in net_nodes.items()]
    return {"format": fmt, "metadata": metadata, "components": components, "nets": nets}


def parse_netlist(path: Path) -> dict[str, Any]:
    prefix = path.read_bytes()[:256].lstrip()
    if prefix.startswith(b"<"):
        return parse_kicad_xml(path)
    if path.suffix.lower() in {".csv", ".tsv", ".txt"}:
        return parse_tabular_netlist(path)
    raise ValueError(f"Unsupported netlist format: {path.suffix or '(no extension)'}")


def split_references(value: str) -> list[str]:
    # Commas can be field delimiters or a ref-list separator. At this stage CSV
    # quoting/delimiters are already resolved, so all remaining separators are safe.
    return [token for token in re.split(r"[,;\s]+", value) if token and REF_RE.match(token)]


def parse_bom(path: Path) -> dict[str, Any]:
    rows, delimiter, header_line = read_tabular(path)
    by_ref: dict[str, dict[str, str]] = {}
    duplicate_refs: list[str] = []
    for row in rows:
        refs = split_references(pick(row, ["REFERENCE", "REFERENCES", "REF", "DESIGNATOR"]))
        item = {
            "manufacturer": pick(row, ["MANUFACTURER", "MFR", "MFG"]),
            "mpn": pick(row, ["MPN", "MANUFACTURERPARTNUMBER", "PARTNUMBER"]),
            "footprint": pick(row, ["FOOTPRINT", "PACKAGE"]),
            "value": pick(row, ["VALUE", "COMMENT", "DESCRIPTION"]),
            "fitted": pick(row, ["FITTED", "POPULATE", "POPULATED", "DNP", "DNI"]),
            "variant": pick(row, ["VARIANT", "CONFIGURATION", "BUILD"]),
        }
        for ref in refs:
            if ref in by_ref:
                duplicate_refs.append(ref)
            by_ref[ref] = item.copy()
    return {"by_reference": by_ref, "references": sorted(by_ref), "duplicate_references": sorted(set(duplicate_refs)),
            "row_count": len(rows), "delimiter": delimiter, "header_line": header_line}


def merge_bom(components: dict[str, dict[str, Any]], bom: dict[str, Any]) -> list[dict[str, str]]:
    conflicts: list[dict[str, str]] = []
    bom_by_upper = {ref.upper(): (ref, item) for ref, item in bom["by_reference"].items()}
    for ref, component in components.items():
        match = bom_by_upper.get(ref.upper())
        if not match:
            continue
        bom_ref, supplement = match
        component["assembly"] = {"bom_reference": bom_ref, "fitted": supplement.get("fitted", ""),
                                 "variant": supplement.get("variant", "")}
        for field in ("manufacturer", "mpn", "footprint", "value"):
            current, candidate = clean(component.get(field)), clean(supplement.get(field))
            if current and candidate and normalized(current) != normalized(candidate):
                conflict = {"reference": ref, "field": field, "netlist": current, "bom": candidate}
                conflicts.append(conflict)
                component["identity_conflicts"].append(conflict)
            elif not current and candidate:
                component[field] = candidate
    return conflicts


def identity_assessment(component: dict[str, Any]) -> tuple[str, list[str]]:
    manufacturer, mpn, value = (clean(component.get(name)) for name in ("manufacturer", "mpn", "value"))
    reasons: list[str] = []
    if not mpn and value and not GENERIC_VALUE_RE.fullmatch(value):
        reasons.append("value resembles a part identifier but is not explicitly identified as MPN")
    if not manufacturer:
        reasons.append("manufacturer missing")
    if not mpn:
        reasons.append("explicit complete MPN missing")
    if mpn and (PLACEHOLDER_RE.search(mpn) or WILDCARD_RE.search(mpn)):
        reasons.append("MPN contains placeholder or wildcard")
    if mpn and GENERIC_VALUE_RE.fullmatch(mpn):
        reasons.append("MPN field contains a generic electrical value/category")
    if component.get("identity_conflicts"):
        reasons.append("BOM and netlist identity fields conflict")
    return ("complete_candidate", []) if not reasons else ("incomplete", reasons)


def compare_identity(pdf: dict[str, Any], netlist: dict[str, Any]) -> dict[str, str]:
    pdf_rev, net_rev = clean(pdf.get("revision")), clean(netlist.get("metadata", {}).get("revision"))
    pdf_title, net_title = clean(pdf.get("title")), clean(netlist.get("metadata", {}).get("title"))
    if pdf_rev and net_rev and normalized(pdf_rev) != normalized(net_rev):
        status, reason = "mismatch", "PDF and netlist revision identifiers differ"
    elif pdf_title and net_title and normalized(pdf_title) != normalized(net_title):
        status, reason = "mismatch", "PDF and netlist design titles differ"
    elif pdf_rev and net_rev:
        status, reason = "match", "revision identifiers match"
    else:
        status, reason = "unknown", "one or both inputs lack an extractable revision identifier"
    return {"status": status, "reason": reason, "pdf_revision": pdf_rev, "netlist_revision": net_rev,
            "pdf_title": pdf_title, "netlist_title": net_title}


def reference_consistency(components: dict[str, Any], bom: dict[str, Any] | None) -> dict[str, Any]:
    if bom is None:
        return {"status": "not_provided", "netlist_only": [], "bom_only": [], "case_only_differences": []}
    net_refs, bom_refs = set(components), set(bom["references"])
    net_upper, bom_upper = {ref.upper(): ref for ref in net_refs}, {ref.upper(): ref for ref in bom_refs}
    case_only = [{"netlist": net_upper[key], "bom": bom_upper[key]} for key in sorted(net_upper.keys() & bom_upper.keys())
                 if net_upper[key] != bom_upper[key]]
    net_only = sorted(ref for ref in net_refs if ref.upper() not in bom_upper)
    bom_only = sorted(ref for ref in bom_refs if ref.upper() not in net_upper)
    return {"status": "match" if not net_only and not bom_only else "mismatch", "netlist_only": net_only,
            "bom_only": bom_only, "case_only_differences": case_only,
            "duplicate_bom_references": bom["duplicate_references"]}


def structural_checks(components: dict[str, Any], nets: list[dict[str, Any]]) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    for net in nets:
        nodes = net["nodes"]
        key_counts = Counter((node["reference"], node["pin"]) for node in nodes)
        duplicates = [f"{ref}.{pin}" for (ref, pin), count in key_counts.items() if count > 1]
        if len(nodes) <= 1:
            findings.append({"kind": "single_or_empty_net", "net": net["name"], "nodes": len(nodes),
                             "disposition": "待人工确认"})
        if duplicates:
            findings.append({"kind": "duplicate_node", "net": net["name"], "nodes": duplicates,
                             "disposition": "待人工确认"})
        drivers = [f"{n['reference']}.{n['pin']}" for n in nodes if clean(n.get("pin_type")).lower() in DRIVER_TYPES]
        if len(drivers) > 1:
            findings.append({"kind": "possible_multiple_drivers", "net": net["name"], "drivers": drivers,
                             "disposition": "待人工确认"})
    for ref, component in components.items():
        if not component["pins"]:
            findings.append({"kind": "component_without_connected_pins", "reference": ref,
                             "disposition": "待人工确认"})
    return findings


def load_cadence_json(path: Path | None) -> dict[str, Any]:
    if path is None:
        return {"provided": False, "validation_errors": [], "warnings": [], "warning_summary": {}}
    payload = json.loads(path.read_text(encoding="utf-8-sig"))
    raw_warnings = payload.get("warnings", [])
    if isinstance(raw_warnings, dict):
        raw_warnings = raw_warnings.get("items", [])
    classified: list[dict[str, Any]] = []
    for raw in raw_warnings:
        text = clean(raw.get("message", raw) if isinstance(raw, dict) else raw)
        code_match = re.search(r"ORCAP-\d+", text, re.I)
        code = code_match.group(0).upper() if code_match else "UNCLASSIFIED"
        if code == "ORCAP-36038":
            action = "human_review_connectivity"
        elif code == "ORCAP-36042":
            action = "preserve_log_no_automatic_error"
        else:
            action = "human_review"
        classified.append({"code": code, "message": text, "action": action})
    validation = payload.get("validation_errors", payload.get("validation", {}).get("errors", []))
    return {"provided": True, "source": str(path.resolve()), "validation_errors": validation,
            "warnings": classified, "warning_summary": dict(Counter(item["code"] for item in classified))}


def analyze(pdf_path: Path, netlist_path: Path, bom_path: Path | None, cadence_json_path: Path | None) -> dict[str, Any]:
    for path in [pdf_path, netlist_path, bom_path, cadence_json_path]:
        if path is not None and not path.is_file():
            raise FileNotFoundError(f"Input file not found: {path}")
    pdf, netlist = extract_pdf(pdf_path), parse_netlist(netlist_path)
    bom = parse_bom(bom_path) if bom_path else None
    conflicts = merge_bom(netlist["components"], bom) if bom else []
    unresolved: list[dict[str, Any]] = []
    for ref in sorted(netlist["components"]):
        component = netlist["components"][ref]
        status, reasons = identity_assessment(component)
        component.update(identity_status=status, identity_reasons=reasons,
                         connected_pin_count=len({p["pin"] for p in component["pins"] if p["pin"]}))
        if status != "complete_candidate":
            unresolved.append({"reference": ref, "value": component.get("value", ""),
                               "manufacturer": component.get("manufacturer", ""), "mpn": component.get("mpn", ""),
                               "reasons": reasons})
    revision = compare_identity(pdf, netlist)
    ref_check = reference_consistency(netlist["components"], bom)
    cadence = load_cadence_json(cadence_json_path)
    warnings: list[str] = []
    if revision["status"] != "match":
        warnings.append(f"Edition gate: {revision['status']} - {revision['reason']}")
    if ref_check["status"] == "mismatch":
        warnings.append("Artifact gate: BOM and netlist reference sets differ")
    if conflicts:
        warnings.append(f"Artifact gate: {len(conflicts)} BOM/netlist identity conflict(s)")
    if unresolved:
        warnings.append(f"{len(unresolved)} component(s) require exact identity confirmation")
    if any(page["text_chars"] == 0 for page in pdf["pages"]):
        warnings.append("One or more PDF pages have no extractable text; visual inspection is mandatory")
    if cadence["validation_errors"]:
        warnings.append("Cadence parser validation errors are present; connectivity review is blocked")
    files = {"pdf": {"path": str(pdf_path.resolve()), "sha256": sha256(pdf_path)},
             "netlist": {"path": str(netlist_path.resolve()), "sha256": sha256(netlist_path)}}
    if bom_path:
        files["bom"] = {"path": str(bom_path.resolve()), "sha256": sha256(bom_path)}
    if cadence_json_path:
        files["cadence_json"] = {"path": str(cadence_json_path.resolve()), "sha256": sha256(cadence_json_path)}
    return {
        "schema_version": "1.1", "files": files, "revision_check": revision,
        "artifact_consistency": {"revision": revision, "reference_sets": ref_check, "identity_conflicts": conflicts},
        "pdf": pdf, "netlist_format": netlist["format"], "netlist_metadata": netlist["metadata"],
        "components": [netlist["components"][ref] for ref in sorted(netlist["components"])],
        "nets": netlist["nets"], "unresolved_parts": unresolved,
        "structural_findings": structural_checks(netlist["components"], netlist["nets"]),
        "cadence": cadence, "bom": ({k: v for k, v in bom.items() if k != "by_reference"} if bom else None),
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Cross-index schematic artifacts for an evidence-led review.")
    parser.add_argument("--pdf", required=True, type=Path)
    parser.add_argument("--netlist", required=True, type=Path,
                        help="KiCad XML or normalized connections CSV/TSV; for Cadence use cadence_connections.csv")
    parser.add_argument("--bom", type=Path)
    parser.add_argument("--cadence-json", type=Path, help="Optional cadence_design.json from cadence-schematic-parser")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        result = analyze(args.pdf, args.netlist, args.bom, args.cadence_json)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(f"revision={result['revision_check']['status']} components={len(result['components'])} "
          f"nets={len(result['nets'])} unresolved={len(result['unresolved_parts'])} "
          f"structural={len(result['structural_findings'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
