"""Échec d'une analyse locale : la cause figure dans le message de /api/etat (dernières lignes d'erreur du journal)."""
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402,F401  (chemin vers src/)
import webapp  # noqa: E402

JOURNAL = """INFO Téléchargement du COG INSEE 2026…
WARNING Erreur réseau sur https://www.insee.fr/x : <urlopen error timed out>
ERROR COG indisponible : <urlopen error timed out>
ERROR Astuce : si l'INSEE répond en erreur, relancez plus tard"""


class CauseEchecTests(unittest.TestCase):
    def test_garde_les_dernieres_lignes_d_erreur(self):
        cause = webapp.cause_echec(JOURNAL)
        self.assertIn("COG indisponible", cause)
        self.assertNotIn("Téléchargement", cause)
        self.assertNotIn("WARNING", cause)

    def test_sans_ligne_d_erreur_derniere_ligne(self):
        self.assertEqual(webapp.cause_echec("INFO a\nINFO b"), "INFO a | INFO b")
        self.assertEqual(webapp.cause_echec(""), "")

    def test_ligne_tronquee(self):
        self.assertLessEqual(len(webapp.cause_echec("ERROR " + "x" * 5000)), 300)

    def test_etat_echec_local_affiche_la_cause_et_le_chemin_du_journal(self):
        with tempfile.TemporaryDirectory() as d:
            runner = webapp.Runner(Path(d))
            runner.log_path.parent.mkdir(parents=True)
            runner.log_path.write_text(JOURNAL, encoding="utf-8")
            runner.proc = SimpleNamespace(poll=lambda: 1, returncode=1)
            etat = webapp.etat_analyse(runner, source=None)
        self.assertEqual(etat["statut"], "echec")
        self.assertIn("COG indisponible", etat["erreur"])
        self.assertIn("derniere_analyse.log", etat["erreur"])
        self.assertTrue(etat["erreur"].startswith(webapp.MSG_ECHEC.rstrip(".")))

    def test_echec_sans_journal_garde_le_message_simple(self):
        with tempfile.TemporaryDirectory() as d:
            runner = webapp.Runner(Path(d))
            runner.proc = SimpleNamespace(poll=lambda: 1, returncode=1)
            etat = webapp.etat_analyse(runner, source=None)
        self.assertEqual(etat["erreur"], webapp.MSG_ECHEC)


if __name__ == "__main__":
    unittest.main()
