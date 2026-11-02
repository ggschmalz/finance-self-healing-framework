import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scenarios.scenario_1_bug_real import run_scenario_1
from scenarios.scenario_2_melhoria_ui import run_scenario_2
from scenarios.scenario_3_funcionalidade_mista import run_scenario_3


class TestScenariosValidation(unittest.TestCase):
    """
    Suíte Automatizada de Asserção dos 3 Cenários do TCC:
    Comprova que o Mecanismo de Self-Healing atua com 100% de precisão nos três cenários.
    """

    def test_scenario_1_system_bug_is_blocked(self):
        result = run_scenario_1()
        self.assertTrue(result["assertiveness_ok"], "Cenário 1 deveria ter bloqueado o bug e reprovado a pipeline")
        self.assertFalse(result["pipeline_passed"], "A pipeline deveria ter sido reprovada")
        self.assertEqual(result["healed_count"], 0, "Nenhum script deveria ter sido curado")
        self.assertEqual(result["system_bugs_count"], 1, "Exatamente 1 bug real deveria ser detectado")

    def test_scenario_2_ui_enhancement_is_healed(self):
        result = run_scenario_2()
        self.assertTrue(result["assertiveness_ok"], "Cenário 2 deveria ter curado o seletor obsoleto e aprovado a pipeline")
        self.assertTrue(result["pipeline_passed"], "A pipeline deveria ter sido aprovada após a cura")
        self.assertEqual(result["healed_count"], 1, "Exatamente 1 script deveria ter sido curado")
        self.assertEqual(result["system_bugs_count"], 0, "Nenhum bug de sistema deveria ser reportado")

    def test_scenario_3_mixed_suite_is_partially_healed_and_blocked(self):
        result = run_scenario_3()
        self.assertTrue(result["assertiveness_ok"], "Cenário 3 deveria ter curado o script e bloqueado a pipeline por causa do bug")
        self.assertFalse(result["pipeline_passed"], "A pipeline deveria ser reprovada devido ao bug de validação")
        self.assertEqual(result["healed_count"], 1, "O seletor de descrição deveria ter sido curado")
        self.assertEqual(result["system_bugs_count"], 1, "O bug de validação de valor deveria ser detectado e bloqueado")


if __name__ == "__main__":
    unittest.main()
