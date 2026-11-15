import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools.bdi_model_checker import BDIKripkeModelChecker, audit_strips_prolog


class TestBDIFormalProperties(unittest.TestCase):

    def test_bdi_kripke_model_checking_invariants(self):
        checker = BDIKripkeModelChecker()
        report = checker.verify_all_properties()
        self.assertTrue(report["all_passed"], f"Violação CTL detectada: {report}")
        self.assertEqual(report["deadlock_count"], 0)
        self.assertGreater(report["reachable_states_count"], 0)
        for prop_name, res in report["properties"].items():
            self.assertTrue(res["passed"], f"Propriedade {prop_name} falhou: {res}")

    def test_strips_prolog_consistency_and_traceability(self):
        audit = audit_strips_prolog()
        self.assertTrue(audit["all_valid"], f"Inconsistência em operadores_planejador.pl: {audit}")
        self.assertEqual(audit["operators_parsed"], 27)
        self.assertEqual(audit["dynamic_predicates_declared"], 46)
        self.assertEqual(audit["matrix_suites"], 7)


if __name__ == "__main__":
    unittest.main()
