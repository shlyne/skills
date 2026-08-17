from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "review-schematic-datasheets"
SCRIPT = SKILL / "scripts" / "analyze_design_inputs.py"
COMPARE = SKILL / "scripts" / "compare_design_revisions.py"
FIXTURES = REPO / "tests" / "fixtures"


class SkillTests(unittest.TestCase):
    def run_parser(self, netlist: str = "mock-controller-rev-a.net", bom: Path | None = None,
                   cadence: Path | None = None) -> tuple[subprocess.CompletedProcess[str], dict]:
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "analysis.json"
            command = [sys.executable, str(SCRIPT), "--pdf", str(FIXTURES / "mock-controller-rev-a.pdf"),
                       "--netlist", str(FIXTURES / netlist), "--output", str(output)]
            if bom:
                command.extend(["--bom", str(bom)])
            if cadence:
                command.extend(["--cadence-json", str(cadence)])
            result = subprocess.run(command, capture_output=True, text=True)
            payload = json.loads(output.read_text(encoding="utf-8")) if output.exists() else {}
            return result, payload

    def test_trigger_metadata_is_universal_and_requirements_led(self) -> None:
        frontmatter = (SKILL / "SKILL.md").read_text(encoding="utf-8").lower().split("---", 2)[1]
        for phrase in ("any electronic schematic", "schematic pdf", "netlist", "datasheet", "connectivity",
                       "cadence", "intended use", "operating conditions", "requirements", "acceptance criteria",
                       "analog", "digital", "power", "rf/microwave"):
            self.assertIn(phrase, frontmatter)

    def test_domain_checks_are_routed_by_project_use(self) -> None:
        skill_text = (SKILL / "SKILL.md").read_text(encoding="utf-8").lower()
        checklist = (SKILL / "references" / "category-checklists.md").read_text(encoding="utf-8").lower()
        self.assertIn("do not make any one domain the default scope", skill_text)
        self.assertIn("requirement-missing", skill_text)
        self.assertIn("rf/microwave is one optional domain", checklist)

    def test_matching_revision_connectivity_and_identity(self) -> None:
        result, payload = self.run_parser()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(payload["schema_version"], "1.1")
        self.assertEqual(payload["revision_check"]["status"], "match")
        self.assertEqual(len(payload["components"]), 3)
        u1 = next(c for c in payload["components"] if c["reference"] == "U1")
        self.assertEqual(u1["identity_status"], "complete_candidate")
        self.assertEqual({p["net"] for p in u1["pins"]}, {"+3V3", "GND", "NRST"})
        self.assertIn("C1", {item["reference"] for item in payload["unresolved_parts"]})

    def test_revision_mismatch_is_explicit(self) -> None:
        result, payload = self.run_parser("mock-controller-rev-b.net")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(payload["revision_check"]["status"], "mismatch")
        self.assertTrue(any("Edition gate" in warning for warning in payload["warnings"]))

    def test_bom_preamble_semicolon_refsets_case_and_conflict(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bom = Path(tmp) / "bom.csv"
            bom.write_text(
                "Export: mock\nsep=;\nReferences;Manufacturer;MPN;Footprint;Variant;Fitted\n"
                "u1;STMicroelectronics;WRONG-MPN;Package_QFP:LQFP-32_7x7mm_P0.8mm;LAB;yes\n"
                "C1,R1;Yageo;;Capacitor_SMD:C_0402_1005Metric;LAB;yes\n"
                "X9;Vendor;X9-ABC;PKG;LAB;no\n", encoding="utf-8")
            result, payload = self.run_parser(bom=bom)
        self.assertEqual(result.returncode, 0, result.stderr)
        refs = payload["artifact_consistency"]["reference_sets"]
        self.assertEqual(refs["status"], "mismatch")
        self.assertEqual(refs["case_only_differences"], [{"netlist": "U1", "bom": "u1"}])
        self.assertEqual(refs["bom_only"], ["X9"])
        conflicts = payload["artifact_consistency"]["identity_conflicts"]
        self.assertTrue(any(item["reference"] == "U1" and item["field"] == "mpn" for item in conflicts))
        self.assertEqual(next(c for c in payload["components"] if c["reference"] == "U1")["mpn"], "STM32G030K8T6")

    def test_cadence_warning_classification_preserves_semantics(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cadence = Path(tmp) / "cadence_design.json"
            cadence.write_text(json.dumps({"validation_errors": [], "warnings": [
                "ORCAP-36038: No_connect ignored on U2.7", "ORCAP-36042: logical power renamed"]}), encoding="utf-8")
            result, payload = self.run_parser(cadence=cadence)
        self.assertEqual(result.returncode, 0, result.stderr)
        actions = {item["code"]: item["action"] for item in payload["cadence"]["warnings"]}
        self.assertEqual(actions["ORCAP-36038"], "human_review_connectivity")
        self.assertEqual(actions["ORCAP-36042"], "preserve_log_no_automatic_error")

    def test_structural_checks_find_single_net_and_multiple_drivers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            netlist = Path(tmp) / "connections.csv"
            netlist.write_text(
                "reference,pin,net,pin_type,manufacturer,mpn\n"
                "U1,1,BUS,output,Vendor,A1\nU2,1,BUS,output,Vendor,A2\nU3,1,LONE,input,Vendor,A3\n",
                encoding="utf-8")
            output = Path(tmp) / "analysis.json"
            result = subprocess.run([sys.executable, str(SCRIPT), "--pdf", str(FIXTURES / "mock-controller-rev-a.pdf"),
                                     "--netlist", str(netlist), "--output", str(output)], capture_output=True, text=True)
            payload = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(result.returncode, 0, result.stderr)
        kinds = {item["kind"] for item in payload["structural_findings"]}
        self.assertIn("single_or_empty_net", kinds)
        self.assertIn("possible_multiple_drivers", kinds)

    def test_delta_comparison_reports_pin_and_identity_changes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            old = {"files": {}, "components": [{"reference": "U1", "mpn": "A", "pins": [{"pin": "1", "net": "N1"}]}],
                   "nets": [{"name": "N1"}]}
            new = {"files": {}, "components": [{"reference": "U1", "mpn": "B", "pins": [{"pin": "1", "net": "N2"}]},
                                                     {"reference": "R1", "pins": []}], "nets": [{"name": "N2"}]}
            old_path, new_path, output = Path(tmp) / "old.json", Path(tmp) / "new.json", Path(tmp) / "delta.json"
            old_path.write_text(json.dumps(old), encoding="utf-8")
            new_path.write_text(json.dumps(new), encoding="utf-8")
            result = subprocess.run([sys.executable, str(COMPARE), "--old", str(old_path), "--new", str(new_path),
                                     "--output", str(output)], capture_output=True, text=True)
            payload = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(payload["components_added"], ["R1"])
        self.assertEqual(payload["component_identity_changes"][0]["changes"]["mpn"]["new"], "B")
        self.assertEqual(payload["pin_connectivity_changes"][0]["new_net"], "N2")

    def test_malformed_netlist_fails_without_output(self) -> None:
        result, payload = self.run_parser("malformed.net")
        self.assertEqual(payload, {})
        self.assertEqual(result.returncode, 2)
        self.assertIn("Malformed XML netlist", result.stderr)


if __name__ == "__main__":
    unittest.main()
