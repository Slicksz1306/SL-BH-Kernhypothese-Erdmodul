import importlib.util
import unittest
from pathlib import Path

MODULE = Path(__file__).resolve().parents[1] / "root_model_gate.py"
spec = importlib.util.spec_from_file_location("root_model_gate", MODULE)
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
LOGIC_SPEC = importlib.util.spec_from_file_location("hypothesis_adapter_logic", MODULE.parents[0] / "hypothesis_adapter_logic.py")
logic = importlib.util.module_from_spec(LOGIC_SPEC)
LOGIC_SPEC.loader.exec_module(logic)


class ModelGateTests(unittest.TestCase):
    def test_numeric_comparison_includes_underflow_and_overflow_bins(self):
        self.assertTrue(gate.compare_values([0, 1, 2, 0], [0, 1, 2, 0])["equal"])
        self.assertFalse(gate.compare_values([0, 1, 2, 0], [0, 1, 2.01, 0])["equal"])
        self.assertFalse(gate.compare_values([0, 1], [0, 1, 0])["equal"])

    def test_latest_root_cycle_selected_without_requiring_historical_equality(self):
        older = {"cycle": 1, "values": [0, 10, 0]}
        latest = {"cycle": 2, "values": [0, 20, 0]}
        self.assertIs(gate.active_cycle([latest, older]), latest)
        self.assertFalse(gate.compare_values(older["values"], latest["values"])["equal"])
        self.assertTrue(gate.compare_values(gate.active_cycle([older, latest])["values"], latest["values"])["equal"])
        self.assertFalse(gate.compare_values(latest["values"], [0, 21, 0])["equal"])

    def test_endpoint_contract_includes_zero_and_one(self):
        self.assertEqual(gate.validate_endpoints(0, 1), [])
        self.assertEqual(gate.validate_endpoints(0.01, 1), ["POI range [0.01, 1] does not include x=0 and x=1"])
        self.assertEqual(gate.validate_endpoints(0, 0.99), ["POI range [0, 0.99] does not include x=0 and x=1"])

    def test_cls_must_be_a_finite_probability(self):
        self.assertEqual(gate.validate_cls_value(0.05), [])
        for value in (-0.1, 1.1, float("nan"), float("inf")):
            with self.subTest(value=value):
                self.assertTrue(gate.validate_cls_value(value))

    def test_limit_at_scan_edge_is_saturation_not_exclusion(self):
        self.assertEqual(gate.validate_limit_endpoint(0.95, 1.0), [])
        self.assertTrue(gate.validate_limit_endpoint(1.0, 1.0))
        self.assertTrue(gate.validate_limit_endpoint(0, 1.0))

    def test_card_template_mapping_matches_documented_hypotheses(self):
        name = "QBH_ADD6_8000"
        card = {
            "imax": 8, "jmax": 2, "kmax": 149, "nuisances": 149,
            "ids": [-1, 0, 1] * 8, "rates": [10, 10, 1e-18] * 8,
            "process": [v for _ in range(8) for v in (name, name + "_ALT", "QCD")],
            "shapes": [],
        }
        for i in range(8):
            alt = f"{name}_ALT#h{i}"
            nominal = alt if i < 4 else f"{name}#h{i}"
            card["shapes"].extend([
                ["shapes", name, f"bin{i}", "file.root", nominal],
                ["shapes", name + "_ALT", f"bin{i}", "file.root", alt],
            ])
        self.assertEqual(gate.validate_card(card, name), [])
        card["process"][0], card["process"][1] = card["process"][1], card["process"][0]
        self.assertTrue(any("hypothesis inversion" in e for e in gate.validate_card(card, name)))
        card["process"][0], card["process"][1] = card["process"][1], card["process"][0]
        card["shapes"][0][4] = f"{name}#wrong"
        self.assertTrue(gate.validate_card(card, name))

    def test_adapter_inverts_base_model_to_documented_endpoints(self):
        norms = {True: "x", False: "not_x"}
        self.assertEqual(logic.scale_for_process(True, False, norms), "x")
        self.assertEqual(logic.scale_for_process(True, True, norms), "not_x")
        self.assertEqual(logic.scale_for_process(False, False, norms), 1)

    def test_adapter_rejects_incomplete_base_model_scales(self):
        with self.assertRaises(ValueError):
            logic.scale_for_process(True, False, {True: "x"})


if __name__ == "__main__":
    unittest.main()
