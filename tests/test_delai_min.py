"""Fréquence des requêtes : jamais moins d'une seconde entre deux requêtes vers un même site (config.toml ou ligne de commande)."""
import io
import sys
import tempfile
import unittest
from argparse import Namespace
from unittest import mock
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402,F401  (chemin vers src/)
import config as cfg  # noqa: E402
import inventory as inv  # noqa: E402
import mairie_link_monitor as m  # noqa: E402


class DelaiMinTests(unittest.TestCase):
    def appliquer(self, valeur, delai_min=m.DELAI_MIN_S):
        args = Namespace(host_delay=valeur)
        sortie = io.StringIO()
        with redirect_stdout(sortie):
            m.appliquer_delai_min(args, delai_min)
        return args.host_delay, sortie.getvalue()

    def test_minimum_et_defaut_une_seconde(self):
        self.assertEqual(m.DELAI_MIN_S, 1.0)
        self.assertEqual(cfg.defaults()["host_delay"], 1.0)

    def test_valeur_inferieure_relevee_avec_message(self):
        for demande in (0.0, 0.3, 0.5, 0.99):
            with self.subTest(demande=demande):
                delai, message = self.appliquer(demande)
                self.assertEqual(delai, 1.0)
                self.assertIn("relevé à 1 s", message)

    def test_valeur_egale_ou_superieure_conservee_sans_message(self):
        for demande in (1.0, 2.5, 10.0):
            with self.subTest(demande=demande):
                delai, message = self.appliquer(demande)
                self.assertEqual(delai, demande)
                self.assertEqual(message, "")

    def test_commande_sans_delai_inchangee(self):
        args = Namespace()
        m.appliquer_delai_min(args)
        self.assertFalse(hasattr(args, "host_delay"))

    def test_minimum_injectable_pour_les_tests(self):
        self.assertEqual(self.appliquer(0.0, delai_min=0)[0], 0.0)

    def test_ancien_config_toml_a_0_5_est_releve_au_lancement(self):
        with tempfile.TemporaryDirectory() as d:
            racine = Path(d)
            (racine / "config.toml").write_text(cfg.template(), encoding="utf-8")
            cfg.update_value(racine / "config.toml", "delai_par_site_s", 0.5)
            args = m.parse_args(["--root", str(racine), "run", "--dept", "60"])
            self.assertEqual(args.host_delay, 0.5)                 # lu tel quel dans le fichier
            with redirect_stdout(io.StringIO()):
                m.appliquer_delai_min(args)
            self.assertEqual(args.host_delay, 1.0)                 # puis relevé avant toute requête

    def test_ligne_de_commande_inferieure_relevee(self):
        with tempfile.TemporaryDirectory() as d:
            args = m.parse_args(["--root", d, "run", "--dept", "60", "--host-delay", "0.2"])
            with redirect_stdout(io.StringIO()):
                m.appliquer_delai_min(args)
            self.assertEqual(args.host_delay, 1.0)


class InventaireTests(unittest.TestCase):
    def test_une_seconde_entre_deux_pages_de_l_annuaire(self):
        pages = [{"results": [{}] * inv.PAGE_SIZE}, {"results": [{}] * 3}]
        with mock.patch.object(inv, "fetch_json", side_effect=pages), mock.patch.object(inv.time, "sleep") as dormir:
            inv.fetch_dila_records("60")
        self.assertEqual([c.args[0] for c in dormir.call_args_list], [1.0])
        self.assertGreaterEqual(inv.DELAI_ENTRE_PAGES_S, 1.0)


if __name__ == "__main__":
    unittest.main()
