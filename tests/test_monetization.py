"""Regras de publicação: o site é gratuito e livre para sempre (decisão de 14/12/2026).

Nenhuma página pública oferece planos, preços, assinaturas, checkout ou apoio pago.
O código do servidor de assinaturas (commerce/) continua fora do Pages e desativado.
"""
import json
import re
import unittest
from pathlib import Path
from scripts_admin import build_public_site

ROOT = Path(__file__).resolve().parents[1]
STATEMENT = (
    "O site é e sempre será aberto e livre, com informação médica de relevante "
    "evidência, sem cobrar e sem quebrar direitos autorais."
)
PRICE = re.compile(r"R\$\s?\d+[.,]\d{2}\s*(?:<small>)?/m[eê]s", re.I)


class FreeForeverPublicationTests(unittest.TestCase):
    def test_public_config_is_free_forever_without_providers(self):
        config = json.loads((ROOT / 'planos/config.json').read_text())
        self.assertIs(config['freeForever'], True)
        self.assertIs(config['salesEnabled'], False)
        self.assertEqual(config['providers'], {})
        self.assertEqual(config['plans'], {})
        self.assertEqual(config['statement'], STATEMENT)

    def test_backend_and_sales_material_stay_out_of_pages(self):
        allowed = set(build_public_site.REQUIRED + build_public_site.OPTIONAL)
        self.assertFalse({'commerce', 'mobile', 'comercializacao'} & allowed)
        self.assertIn('membros/', build_public_site.ANALYTICS_EXCLUDED_PREFIXES)

    def test_home_states_free_forever_at_the_top_and_has_no_account_link(self):
        home = (ROOT / 'index.html').read_text()
        main = home.index('<main id="top"')
        hero = home.index('<section class="hero"', main)
        self.assertIn(STATEMENT, home[main:hero])
        self.assertIn('Axioma Tostão', home[main:hero])
        self.assertNotIn('Planos mensais', home)
        self.assertNotIn('href="membros/"', home)

    def test_no_public_page_offers_prices_checkout_or_paid_support(self):
        pages = [
            'planos/index.html', 'planos/condicoes.html', 'membros/index.html',
            'jornal-360/app/index.html', 'jornal-360/app/termos.html',
            'jornal-360/app/privacidade.html', 'jornal-360/app/js/config.js',
            'ecossistema/index.html',
        ]
        for page in pages:
            text = (ROOT / page).read_text()
            with self.subTest(page=page):
                self.assertIsNone(PRICE.search(text))
                for word in ('checkout', 'Hotmart', 'Stripe', 'data-plan=', 'data-tier=', 'data-link='):
                    self.assertNotIn(word, text)
        self.assertIn(STATEMENT, (ROOT / 'planos/index.html').read_text())
        self.assertIn(STATEMENT, (ROOT / 'membros/index.html').read_text())

    def test_ecosystem_catalog_has_no_paid_value_path(self):
        catalog = json.loads((ROOT / 'ecossistema/data/catalog.json').read_text())
        for project in catalog['projects']:
            with self.subTest(project=project['id']):
                self.assertTrue(project['valuePath'].startswith('Gratuito e livre para sempre'))

    def test_compromisso_page_is_public_and_linked_from_home(self):
        self.assertIn('compromisso', build_public_site.REQUIRED + build_public_site.OPTIONAL)
        page = (ROOT / 'compromisso/index.html').read_text()
        self.assertIn('Não cobramos pelo acesso. Não exigimos assinaturas.', page)
        self.assertIn('O site passa por revisões e auditorias constantes', page)
        home = (ROOT / 'index.html').read_text()
        main = home.index('<main id="top"')
        hero = home.index('<section class="hero"', main)
        self.assertIn('href="compromisso/"', home[main:hero])


if __name__ == '__main__':
    unittest.main()
