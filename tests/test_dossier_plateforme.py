"""Plateformes partagées (IntraMuros) : l'exploration d'une commune reste dans son dossier (/moreilles), sans suivre les
liens vers les autres communes de la plateforme. Transport simulé : aucun réseau."""
import asyncio
import sys
import unittest
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402,F401  (chemins src/ et tests/)
import crawl_links as c  # noqa: E402

CIBLE = "https://vosquestions.ecologie-territoires.gouv.fr/85154-moreilles"
HTML = {"content-type": "text/html; charset=utf-8"}


class PrefixeTests(unittest.TestCase):
    def test_dossier_de_la_commune(self):
        self.assertEqual(c.prefixe_dossier("https://www.intramuros.org/moreilles"), "/moreilles")
        self.assertEqual(c.prefixe_dossier("https://intramuros.org/Moreilles/"), "/moreilles")
        self.assertEqual(c.prefixe_dossier("https://www.intramuros.org/fr/moreilles/actus"), "/fr/moreilles")

    def test_site_ordinaire_ou_racine_sans_dossier(self):
        self.assertIsNone(c.prefixe_dossier("https://www.mairie-exemple.fr/accueil"))
        self.assertIsNone(c.prefixe_dossier("https://www.intramuros.org/"))

    def test_dans_le_dossier(self):
        self.assertTrue(c.dans_dossier("https://www.intramuros.org/moreilles", "/moreilles"))
        self.assertTrue(c.dans_dossier("https://www.intramuros.org/moreilles/actualites", "/moreilles"))
        self.assertFalse(c.dans_dossier("https://www.intramuros.org/moreilles-bis", "/moreilles"))
        self.assertFalse(c.dans_dossier("https://www.intramuros.org/autre-commune", "/moreilles"))
        self.assertFalse(c.dans_dossier("https://www.intramuros.org/", "/moreilles"))
        self.assertTrue(c.dans_dossier("https://www.mairie-exemple.fr/n-importe-quoi", None))


class ExplorationTests(unittest.TestCase):
    def explorer(self, start: str, accueil: str, pages: dict | None = None):
        requetes: list[str] = []
        pages = pages or {}

        def handler(req: httpx.Request) -> httpx.Response:
            requetes.append(req.url.path)
            if req.url.path == "/robots.txt":
                return httpx.Response(404)
            if req.url.path == urlsplit_path(start):
                return httpx.Response(200, text=accueil, headers=HTML)
            return httpx.Response(200, text=pages.get(req.url.path, "<p>contenu</p>"), headers=HTML)

        site = {"code_insee": "85154", "nom_commune": "Moreilles", "start_url": start, "confiance_lot2": "probable_officiel",
                "ssl_invalide": False, "_dept": "85", "known_pages": []}
        opts = dict(max_pages=30, max_depth=3, concurrency=2, host_delay=0, timeout=5, site_timeout=20, contact="",
                    use_sitemap=False, retry_failed=False, insecure_ssl=False, max_par_domaine=4)
        resultat = asyncio.run(c.crawl_all([site], opts, transport=httpx.MockTransport(handler)))
        return requetes, resultat[0]

    ACCUEIL = """<html><body><nav>
      <a href="/moreilles/actualites">Actualités</a>
      <a href="/autre-commune">Autre commune</a>
      <a href="/">Accueil de la plateforme</a>
      <a href="/moreilles-bis">Voisin</a>
      <a href="/communes-proches/12">Communes proches</a>
      <a href="/moreilles/agenda/2026">Agenda</a>
    </nav><main><a href="/moreilles/demarches">Démarches</a></main></body></html>"""

    def test_ne_sort_pas_du_dossier_de_la_commune(self):
        requetes, res = self.explorer("https://www.intramuros.org/moreilles", self.ACCUEIL)
        pages = [r for r in requetes if r != "/robots.txt"]
        self.assertEqual(pages[0], "/moreilles")
        self.assertIn("/moreilles/actualites", pages)
        self.assertIn("/moreilles/demarches", pages)
        for interdit in ("/autre-commune", "/", "/moreilles-bis", "/communes-proches/12"):
            with self.subTest(interdit=interdit):
                self.assertNotIn(interdit, pages)
        self.assertGreaterEqual(res.row["variantes_ignorees"], 4)        # les pages des autres communes sont comptées

    def test_lien_trouve_dans_une_sous_page_du_dossier(self):
        pages = {"/moreilles/actualites": f'<a href="{CIBLE}">Vos questions</a>'}
        requetes, res = self.explorer("https://www.intramuros.org/moreilles", self.ACCUEIL, pages)
        self.assertEqual(res.row["statut_crawl"], "lien_trouve")
        self.assertTrue(res.links)
        self.assertEqual(res.links[0]["page_url"], "https://www.intramuros.org/moreilles/actualites")

    def test_site_ordinaire_non_restreint(self):
        accueil = '<nav><a href="/actualites">Actualités</a><a href="/mairie/services">Services</a></nav>'
        requetes, _ = self.explorer("https://www.mairie-exemple.fr/accueil", accueil)
        self.assertIn("/actualites", requetes)
        self.assertIn("/mairie/services", requetes)


def urlsplit_path(url: str) -> str:
    from urllib.parse import urlsplit
    return urlsplit(url).path


if __name__ == "__main__":
    unittest.main()
