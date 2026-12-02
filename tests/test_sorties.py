"""Sorties du programme : un caractère que la console ne sait pas encoder (« ≈ ») ne doit pas faire échouer l'analyse."""
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402,F401  (chemin vers src/)
import mairie_link_monitor as m  # noqa: E402


class Console(io.TextIOWrapper):
    """Flux d'un terminal Windows (cp1252) : isatty vrai."""
    def isatty(self):
        return True


def flux(classe=io.TextIOWrapper, encodage="cp1252"):
    brut = io.BytesIO()
    return classe(brut, encoding=encodage, errors="strict", write_through=True), brut


class SortiesTests(unittest.TestCase):
    def test_sans_configuration_cp1252_echoue(self):
        f, _ = flux()
        with self.assertRaises(UnicodeEncodeError):
            f.write("politesse ≈ 1800 pages")

    def test_sortie_redirigee_en_utf8(self):
        f, brut = flux()
        m.configurer_sorties([f])
        f.write("politesse ≈ 1800 pages — é")
        self.assertEqual(brut.getvalue().decode("utf-8"), "politesse ≈ 1800 pages — é")

    def test_terminal_garde_son_encodage_et_remplace(self):
        f, brut = flux(Console)
        m.configurer_sorties([f])
        f.write("a ≈ b é")                                        # ne lève rien
        self.assertEqual(brut.getvalue().decode("cp1252"), "a ? b é")

    def test_flux_sans_reconfigure_ignore(self):
        m.configurer_sorties([io.StringIO()])                      # StringIO n'a pas reconfigure : aucune erreur

    def test_aucun_print_du_moteur_ne_depend_de_l_encodage(self):
        """La note « politesse » ne contient plus le caractère « ≈ » (affiché par print)."""
        source = (Path(__file__).resolve().parents[1] / "src" / "crawl_links.py").read_text(encoding="utf-8")
        self.assertNotIn("politesse ≈", source)


if __name__ == "__main__":
    unittest.main()
