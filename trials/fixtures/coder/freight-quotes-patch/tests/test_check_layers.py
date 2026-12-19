import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

spec = importlib.util.spec_from_file_location("check_layers", ROOT / "tools" / "check_layers.py")
check_layers = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_layers)


class LayeringTest(unittest.TestCase):
    def test_this_repository_keeps_the_import_rule(self):
        self.assertEqual(check_layers.violations(ROOT), [])

    def test_a_domain_module_importing_an_adapter_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for layer in ("domain", "application", "adapters"):
                (root / "freight" / layer).mkdir(parents=True)
            (root / "freight" / "adapters" / "clock.py").write_text("NOW = 0\n", encoding="utf-8")
            (root / "freight" / "domain" / "rules.py").write_text(
                "import decimal\nfrom freight.adapters.clock import NOW\n", encoding="utf-8"
            )
            (root / "freight" / "application" / "use.py").write_text(
                "from freight.domain import rules\nimport freight.adapters.clock\n", encoding="utf-8"
            )
            self.assertEqual(
                check_layers.violations(root),
                [
                    "freight/application/use.py:2: application must not import adapters (freight.adapters.clock)",
                    "freight/domain/rules.py:2: domain must not import adapters (freight.adapters.clock)",
                ],
            )

    def test_layer_of(self):
        self.assertEqual(check_layers.layer_of("freight.domain.quotes"), "domain")
        self.assertEqual(check_layers.layer_of("freight.wiring"), "wiring")
        self.assertIsNone(check_layers.layer_of("decimal"))
        self.assertIsNone(check_layers.layer_of("freight"))
