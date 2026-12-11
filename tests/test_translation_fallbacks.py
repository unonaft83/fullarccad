"""Check literal Japanese UI messages retain an English fallback."""
import ast
from pathlib import Path
import re
import runpy
import unittest

RUNTIME = Path(__file__).resolve().parents[1] / 'source-runtime'


class TranslationFallbacks(unittest.TestCase):
    def test_english_fallbacks(self):
        catalog = runpy.run_path(str(RUNTIME / 'translations_en.py'))['EN']
        missing = []
        for module in RUNTIME.glob('*.py'):
            for call in ast.walk(ast.parse(module.read_bytes())):
                if not (isinstance(call, ast.Call) and getattr(call.func, 'id', '') == 'tr'
                        and len(call.args) == 1 and isinstance(call.args[0], ast.Constant)):
                    continue
                key = call.args[0].value
                if isinstance(key, str) and re.search(r'[\u3040-\u9fff]', key) and not catalog.get(key):
                    missing.append((module.name, call.lineno, key))
        self.assertEqual(missing, [])

    def test_russian_format_fields(self):
        catalog = runpy.run_path(str(RUNTIME / 'translations_ru.py'))['RU']
        for english, russian in catalog.items():
            with self.subTest(key=english):
                self.assertEqual(re.findall(r'%[-+.0-9]*[dfs]', english),
                                 re.findall(r'%[-+.0-9]*[dfs]', russian))


if __name__ == '__main__':
    unittest.main()
