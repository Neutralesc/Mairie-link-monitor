"""Le site est une initiative personnelle : aucune page ne porte le bloc-marque ni l'icône de l'État."""
import unittest
from pathlib import Path

import common  # noqa: F401 : ajoute src/ au chemin
import report

SRC = Path(__file__).resolve().parents[1] / "src"


class IdentiteTests(unittest.TestCase):
    def test_aucune_marque_de_l_etat(self):
        pages = {p.name: p.read_text(encoding="utf-8") for p in (SRC / "templates").rglob("*.j2")}
        pages["report.page"] = report.page("Titre", "<p>x</p>")
        for nom, html in pages.items():
            with self.subTest(page=nom):
                self.assertNotIn("fr-logo", html)
                self.assertNotIn("dsfr/favicon", html)
        self.assertIn("pas un service officiel", pages["report.page"])
        self.assertIn('href="/static/favicon.svg"', pages["report.page"])


if __name__ == "__main__":
    unittest.main()
