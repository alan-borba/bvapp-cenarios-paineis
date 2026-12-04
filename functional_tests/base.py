"""
Base dos testes funcionais de painéis solares.

Reúne o que os cenários CT001 e CT002 têm em comum: o navegador, os
arquivos JSON temporários e a massa de painéis das pré-condições.

Autor:
- Alan Borba
"""

import json
import os
import tempfile
from pathlib import Path

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings
from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def build_driver(pasta_download):
    options = webdriver.ChromeOptions()
    if os.getenv("HEADLESS"):
        options.add_argument("--headless=new")
    options.add_experimental_option("prefs", {
        "download.default_directory": str(pasta_download),
        "download.prompt_for_download": False,
    })
    return webdriver.Chrome(options=options)


class PaineisSolaresTestCase(StaticLiveServerTestCase):
    """Base dos testes funcionais dos cenários de painéis solares."""

    # O projeto não usa banco de dados: os painéis ficam em arquivo JSON.
    databases = []

    # Cada cenário informa as suas pré-condições, rotas e localizadores.
    CADASTROS = {}
    ROUTES = {}
    LOCATORS = {}

    def setUp(self):
        # Arquivos JSON temporários para não alterar os dados da aplicação
        pasta = Path(tempfile.mkdtemp())
        self.arquivo_paineis = pasta / "paineis.json"
        self.arquivo_cadastros = pasta / "cadastros.json"
        self.arquivo_paineis.write_text("[]", encoding="utf-8")
        self.arquivo_cadastros.write_text(json.dumps(self.CADASTROS), encoding="utf-8")
        configuracao = override_settings(
            PAINEIS_ARQUIVO=self.arquivo_paineis,
            CADASTROS_ARQUIVO=self.arquivo_cadastros,
        )
        configuracao.enable()
        self.addCleanup(configuracao.disable)

        # Pasta onde o navegador salva os arquivos exportados
        self.pasta_download = pasta / "downloads"
        self.pasta_download.mkdir()

        self.browser = build_driver(self.pasta_download)
        self.addCleanup(self.browser.quit)

    # ------------------------------------------------------------------
    # Interação com a interface
    # ------------------------------------------------------------------

    def _acessar(self, rota):
        self.browser.get(self.live_server_url + self.ROUTES[rota])

    def _find(self, chave):
        return self.browser.find_element(*self.LOCATORS[chave])

    def _clicar(self, alvo):
        # Clica e espera a próxima página carregar, para não ler a página antiga
        elemento = self._find(alvo) if isinstance(alvo, str) else alvo
        pagina_atual = self.browser.find_element(By.TAG_NAME, "html")
        elemento.click()
        WebDriverWait(self.browser, 5, ignored_exceptions=[WebDriverException]).until(
            EC.staleness_of(pagina_atual)
        )

    # ------------------------------------------------------------------
    # Painéis gravados
    # ------------------------------------------------------------------

    def _painel(self, numero_serie, marca, modelo, inversor, cooperado, **outros):
        painel = {
            "numero_serie": numero_serie,
            "marca": marca,
            "modelo": modelo,
            "potencia_pico": "550",
            "eficiencia": "21.3",
            "data_fabricacao": "2026-03-10",
            "situacao": "Ativo",
            "fornecedor": "Fornecedor Sol Ltda",
            "inversor": inversor,
            "cooperado": cooperado,
            "data_compra": "",
            "garantia_compra": "",
            "data_instalacao": "",
            "garantia_instalacao": "",
            "data_entrada_operacao": "",
        }
        painel.update(outros)
        return painel

    def _gravar_paineis(self, paineis):
        self.arquivo_paineis.write_text(json.dumps(paineis), encoding="utf-8")

    def _paineis_gravados(self):
        return json.loads(self.arquivo_paineis.read_text(encoding="utf-8"))

    def _cadastrar_15_paineis(self):
        # De PS-0101 a PS-0112: SolarTech, INV-001 (Usina Alfa), Maria Souza.
        # De PS-0113 a PS-0115: Alfa Solar, INV-003 (Usina Beta), João Lima.
        paineis = []
        for numero in range(101, 116):
            if numero <= 112:
                paineis.append(self._painel(f"PS-0{numero}", "SolarTech", "ST-550", "INV-001", "Maria Souza"))
            else:
                paineis.append(self._painel(f"PS-0{numero}", "Alfa Solar", "AS-400", "INV-003", "João Lima"))
        self._gravar_paineis(paineis)
