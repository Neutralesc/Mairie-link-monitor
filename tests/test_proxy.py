"""Réglage `proxy` de config.toml : accepté, validé, appliqué aux téléchargements (urllib) et à l'exploration (httpx)."""
import asyncio
import os
import sys
import tempfile
import threading
import unittest
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402,F401  (chemin vers src/)
import config as cfg  # noqa: E402
import httpx  # noqa: E402
import mairie_link_monitor as m  # noqa: E402

VARIABLES = ("HTTPS_PROXY", "HTTP_PROXY", "NO_PROXY", "https_proxy", "http_proxy", "no_proxy", "ALL_PROXY", "all_proxy")


class FauxProxy(BaseHTTPRequestHandler):
    """Un proxy HTTP : une requête vers un site distant arrive avec l'adresse complète ; il répond lui-même."""
    vues: list = []

    def do_GET(self):  # noqa: N802
        FauxProxy.vues.append(self.path)
        corps = b"via-le-proxy"
        self.send_response(200)
        self.send_header("Content-Length", str(len(corps)))
        self.end_headers()
        self.wfile.write(corps)

    def log_message(self, *a):
        pass


class ProxyTests(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.dict(os.environ, {}, clear=False)
        patcher.start()
        self.addCleanup(patcher.stop)
        for v in VARIABLES:
            os.environ.pop(v, None)

    def test_option_connue_de_config_toml(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "config.toml"
            f.write_text('proxy = "http://proxy.exemple.fr:8080"\n', encoding="utf-8")
            self.assertEqual(cfg.load(f)["proxy"], "http://proxy.exemple.fr:8080")
        self.assertEqual(cfg.defaults()["proxy"], "")
        self.assertIn("proxy", cfg.template())

    def test_vide_ne_change_rien(self):
        m.appliquer_proxy("")
        m.appliquer_proxy("   ")
        self.assertNotIn("HTTPS_PROXY", os.environ)

    def test_valide_positionne_les_variables_sans_identifiants_dans_le_message(self):
        with mock.patch("builtins.print") as imprime:
            m.appliquer_proxy("http://alice:secret@proxy.exemple.fr:3128")
        self.assertEqual(os.environ["HTTPS_PROXY"], "http://alice:secret@proxy.exemple.fr:3128")
        self.assertEqual(os.environ["HTTP_PROXY"], "http://alice:secret@proxy.exemple.fr:3128")
        self.assertIn("127.0.0.1", os.environ["NO_PROXY"])
        affiche = " ".join(str(a) for c in imprime.call_args_list for a in c.args)
        self.assertIn("proxy.exemple.fr:3128", affiche)
        self.assertNotIn("secret", affiche)
        self.assertNotIn("alice", affiche)

    def test_no_proxy_existant_conserve(self):
        os.environ["NO_PROXY"] = ".interne.fr"
        m.appliquer_proxy("http://proxy.exemple.fr:8080")
        self.assertEqual(os.environ["NO_PROXY"], ".interne.fr")

    def test_adresses_invalides_refusees(self):
        for mauvais in ("proxy.exemple.fr:8080", "ftp://proxy.exemple.fr", "http://", "http://proxy .fr:80", "://x"):
            with self.subTest(mauvais), self.assertRaises(cfg.ConfigError):
                m.appliquer_proxy(mauvais)
        self.assertNotIn("HTTPS_PROXY", os.environ)

    def test_les_telechargements_et_l_exploration_passent_par_le_proxy(self):
        serveur = ThreadingHTTPServer(("127.0.0.1", 0), FauxProxy)
        threading.Thread(target=serveur.serve_forever, daemon=True).start()
        self.addCleanup(serveur.shutdown)
        FauxProxy.vues.clear()
        m.appliquer_proxy(f"http://127.0.0.1:{serveur.server_address[1]}")
        # téléchargements (inventory) : urllib ; le serveur cible n'existe pas, seul le proxy peut répondre
        with urllib.request.build_opener().open("http://site-inexistant.invalid/cog.csv", timeout=5) as reponse:
            self.assertEqual(reponse.read(), b"via-le-proxy")

        async def explorer():
            async with httpx.AsyncClient(timeout=5) as client:
                return (await client.get("http://autre-site.invalid/page")).text
        self.assertEqual(asyncio.run(explorer()), "via-le-proxy")
        self.assertEqual(FauxProxy.vues, ["http://site-inexistant.invalid/cog.csv", "http://autre-site.invalid/page"])


if __name__ == "__main__":
    unittest.main()
