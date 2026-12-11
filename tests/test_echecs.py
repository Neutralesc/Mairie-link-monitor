"""Rapport des échecs : lignes par site, résumé du journal, CSV et routes. Sans réseau ni base."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import synthese  # noqa: E402
import webapp  # noqa: E402

SYNTH = {"communes": [
    {"code_insee": "60001", "nom": "Alpha", "statut": "inaccessible", "cause_principale": "interdit_robots",
     "sites": [{"url_depart": "https://alpha.fr/", "statut": "robots_interdit", "cause": "interdit_robots"}]},
    {"code_insee": "60002", "nom": "=Beta", "statut": "inaccessible", "cause_principale": "acces_refuse",
     "sites": [{"url_depart": "https://beta.fr/", "cause": "acces_refuse"},
               {"url_depart": "https://beta2.fr/", "cause": "acces_refuse"}]},
    {"code_insee": "60003", "nom": "Gamma", "statut": "non_analysee", "cause_principale": None, "sites": []},
    {"code_insee": "60004", "nom": "Delta", "statut": "lien_confirme", "cause_principale": None, "sites": []},
]}


class Echecs(unittest.TestCase):
    def test_une_ligne_par_site_et_pas_de_commune_en_succes(self):
        lignes = synthese.echecs(SYNTH)
        self.assertEqual([(l["code_insee"], l["site"]) for l in lignes],
                         [("60001", "https://alpha.fr/"), ("60002", "https://beta.fr/"),
                          ("60002", "https://beta2.fr/"), ("60003", "")])
        self.assertEqual(lignes[0]["cause"], "interdit_robots")
        self.assertEqual(lignes[3]["cause"], "sans_resultat")

    def test_resume_compte_les_communes_pas_les_sites(self):
        texte = synthese.resume_echecs(SYNTH)
        self.assertTrue(texte.startswith("3 commune(s) non analysable(s)"), texte)
        self.assertIn("Protection anti-robot ou accès refusé : 1", texte)

    def test_resume_sans_echec(self):
        self.assertEqual(synthese.resume_echecs({"communes": []}), "aucun échec")

    def test_csv_neutralise_les_formules_et_a_un_bom(self):
        brut = webapp.csv_echecs(SYNTH)
        self.assertTrue(brut.startswith(b"\xef\xbb\xbf"))
        texte = brut.decode("utf-8-sig")
        self.assertIn("'=Beta", texte)
        self.assertIn("https://alpha.fr/", texte)
        self.assertEqual(texte.count("\r\n"), 5)  # entête + 4 lignes

    def test_route_echecs_csv(self):
        self.assertEqual(webapp.route_publique("/rapports/60/echecs.csv")[0], "rapport_echecs")


class EchecsTous(unittest.TestCase):
    def test_csv_tous_departements_a_une_colonne_departement(self):
        a = dict(SYNTH, departement={"code": "60", "nom": "Oise"})
        b = {"departement": {"code": "13", "nom": "Bouches-du-Rhône"}, "communes": [SYNTH["communes"][0]]}
        texte = webapp.csv_echecs({}, tous=[a, b]).decode("utf-8-sig")
        lignes = texte.split("\r\n")[:-1]
        self.assertEqual(lignes[0].split(";")[:4], ["Département", "Code INSEE", "Commune", "Site"])
        recu = [tuple(l.split(";")[:4]) for l in lignes[1:]]
        self.assertEqual(recu, [("60 Oise", "60001", "Alpha", "https://alpha.fr/"),
                                ("60 Oise", "60002", "'=Beta", "https://beta.fr/"),
                                ("60 Oise", "60002", "'=Beta", "https://beta2.fr/"),
                                ("60 Oise", "60003", "Gamma", ""),
                                ("13 Bouches-du-Rhône", "60001", "Alpha", "https://alpha.fr/")])
        self.assertIn("robots.txt", lignes[1].split(";")[4])  # la cause suit chaque site

    def test_route_tous(self):
        self.assertEqual(webapp.route_publique("/rapports/tous/echecs.csv"), ("rapport_echecs_tous", ""))


class Journal(unittest.TestCase):
    def test_total_non_affiche_si_un_departement_manque(self):
        import contextlib
        from unittest import mock

        import ci_analyse

        notes = []
        journal = mock.Mock(note=notes.append)
        source = mock.Mock(synthese=lambda d: SYNTH if d == "60" else None)
        with mock.patch.object(ci_analyse, "FileSource", return_value=source), \
             mock.patch.object(ci_analyse, "_connexion", lambda url: contextlib.nullcontext(object())), \
             mock.patch.object(ci_analyse.store_pg, "publish",
                               return_value={"departements": ["60", "13"], "csv_global": True}):
            self.assertTrue(ci_analyse._publier(Path("."), "postgresql://x", journal, ["all"]))
        self.assertTrue(any("total non calculé (départements non lus : 13)" in n for n in notes), notes)

    def test_total_analyse_entiere(self):
        import contextlib
        from unittest import mock

        import ci_analyse

        def autre(dept):  # codes INSEE propres à chaque département, comme en vrai
            return {"communes": [dict(c, code_insee=dept + c["code_insee"]) for c in SYNTH["communes"]]}

        notes = []
        journal = mock.Mock(note=notes.append)
        with mock.patch.object(ci_analyse, "FileSource", return_value=mock.Mock(synthese=lambda d: autre(d))), \
             mock.patch.object(ci_analyse, "_connexion", lambda url: contextlib.nullcontext(object())), \
             mock.patch.object(ci_analyse.store_pg, "publish",
                               return_value={"departements": ["60", "13"], "csv_global": True}):
            ci_analyse._publier(Path("."), "postgresql://x", journal, ["all"])
        self.assertTrue(any(n.startswith("[ci_analyse] échecs, analyse entière : 6 commune(s)") for n in notes), notes)

    def test_publier_ajoute_une_ligne_d_echecs_par_departement(self):
        import contextlib
        from unittest import mock

        import ci_analyse

        notes = []
        journal = mock.Mock(note=notes.append)
        fausse_source = mock.Mock(synthese=lambda d: SYNTH)
        with mock.patch.object(ci_analyse, "FileSource", return_value=fausse_source), \
             mock.patch.object(ci_analyse, "_connexion", lambda url: contextlib.nullcontext(object())), \
             mock.patch.object(ci_analyse.store_pg, "publish",
                               return_value={"departements": ["60"], "csv_global": False}):
            self.assertTrue(ci_analyse._publier(Path("."), "postgresql://x", journal, ["60"]))
        self.assertTrue(any(n.startswith("[ci_analyse] échecs 60 : 3 commune(s)") for n in notes), notes)

    def test_rapport_en_erreur_ne_fait_pas_echouer_la_publication(self):
        import contextlib
        from unittest import mock

        import ci_analyse

        notes = []
        fausse_source = mock.Mock(synthese=mock.Mock(side_effect=KeyError("x")))
        with mock.patch.object(ci_analyse, "FileSource", return_value=fausse_source), \
             mock.patch.object(ci_analyse, "_connexion", lambda url: contextlib.nullcontext(object())), \
             mock.patch.object(ci_analyse.store_pg, "publish",
                               return_value={"departements": ["60"], "csv_global": False}):
            self.assertTrue(ci_analyse._publier(Path("."), "postgresql://x", mock.Mock(note=notes.append), ["60"]))
        self.assertTrue(any("rapport non produit (KeyError)" in n for n in notes), notes)


if __name__ == "__main__":
    unittest.main()
