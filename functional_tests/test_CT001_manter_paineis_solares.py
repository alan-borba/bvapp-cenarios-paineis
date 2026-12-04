"""
CT001 - Manter painéis solares

Objetivo: Permitir que o usuário cadastre, consulte, visualize, altere,
inative, reative e exclua painéis solares, com as validações previstas
nos requisitos.

Requisitos:
- Feature #24258 - Inclusão de novos painéis solares (US #24495)
- Feature #24260 - Consulta de painéis solares (US #24506, #24507 e #25894)
- Feature #24261 - Atualização de painéis solares (US #24516 e #29053)
- Feature #24262 - Exclusão de painéis solares (US #24526)

Ator:
- Usuário do BVapp com acesso à gestão de painéis solares

Testes funcionais automatizados a partir de `CT001_manter_paineis_solares.py`,
com Selenium WebDriver e Faker.

Autor:
- Alan Borba
"""

import json
import os
import tempfile
from pathlib import Path

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings
from faker import Faker
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

# Pré-condições do cenário
CADASTROS = {
    "fabricantes": [
        {"nome": "SolarTech", "ativo": True, "modelos": ["ST-550", "ST-600"]},
        {"nome": "Alfa Solar", "ativo": True, "modelos": ["AS-400"]},
        {"nome": "Brisa Painéis", "ativo": True, "modelos": ["BP-300"]},
        {"nome": "Velha Energia", "ativo": False, "modelos": ["VE-100"]},
    ],
    "fornecedores": [
        {"nome": "Fornecedor Sol Ltda", "ativo": True},
    ],
    "inversores": [
        {"codigo": "INV-001", "usina": "Usina Alfa", "ativo": True},
        {"codigo": "INV-003", "usina": "Usina Beta", "ativo": True},
        {"codigo": "INV-005", "usina": "Usina Gama", "ativo": True},
        {"codigo": "INV-009", "usina": "Usina Alfa", "ativo": False},
    ],
    "cooperados": [
        {"nome": "Maria Souza", "ativo": True},
        {"nome": "João Lima", "ativo": True},
    ],
}

ROUTES = {
    "novo": "/paineis/novo/",
    "consulta": "/paineis/",
}

LOCATORS = {
    "titulo": (By.TAG_NAME, "h1"),
    "mensagem": (By.CSS_SELECTOR, ".mensagem"),
    "menu_consultar": (By.LINK_TEXT, "Consultar"),
    "btn_salvar": (By.XPATH, "//button[contains(., 'Salvar')]"),
    "lista_paineis": (By.ID, "lista-paineis"),
    # Campos do formulário
    "numero_serie": (By.NAME, "numero_serie"),
    "marca": (By.NAME, "marca"),
    "modelo": (By.NAME, "modelo"),
    "potencia_pico": (By.NAME, "potencia_pico"),
    "eficiencia": (By.NAME, "eficiencia"),
    "data_fabricacao": (By.NAME, "data_fabricacao"),
    "situacao": (By.NAME, "situacao"),
    "fornecedor": (By.NAME, "fornecedor"),
    "inversor": (By.NAME, "inversor"),
    "cooperado": (By.NAME, "cooperado"),
    "data_compra": (By.NAME, "data_compra"),
    "garantia_compra": (By.NAME, "garantia_compra"),
    "data_instalacao": (By.NAME, "data_instalacao"),
    "garantia_instalacao": (By.NAME, "garantia_instalacao"),
    "data_entrada_operacao": (By.NAME, "data_entrada_operacao"),
}

# Campo, tipo de controle e rótulo esperado [RN1][RN5]
CAMPOS = (
    ("numero_serie", "text", "Número de Série"),
    ("marca", "select", "Marca"),
    ("modelo", "select", "Modelo"),
    ("potencia_pico", "number", "Potência de Pico (Wp)"),
    ("eficiencia", "number", "Eficiência (%)"),
    ("data_fabricacao", "date", "Data de Fabricação"),
    ("situacao", "select", "Situação"),
    ("fornecedor", "select", "Fornecedor"),
    ("inversor", "select", "Inversor conectado"),
    ("cooperado", "select", "Cooperado"),
    ("data_compra", "date", "Data de Compra"),
    ("garantia_compra", "number", "Garantia de Compra"),
    ("data_instalacao", "date", "Data de Instalação"),
    ("garantia_instalacao", "number", "Garantia de Instalação"),
    ("data_entrada_operacao", "date", "Data de Entrada em Operação"),
)

OBRIGATORIOS = (
    "numero_serie", "marca", "modelo", "potencia_pico", "eficiencia",
    "data_fabricacao", "situacao", "fornecedor", "inversor", "cooperado",
)


def build_driver():
    options = webdriver.ChromeOptions()
    if os.getenv("HEADLESS"):
        options.add_argument("--headless=new")
    return webdriver.Chrome(options=options)


class ManterPaineisSolaresTest(StaticLiveServerTestCase):
    """Testes funcionais do cenário CT001 - Manter painéis solares."""

    # O projeto não usa banco de dados: os painéis ficam em arquivo JSON.
    databases = []

    def setUp(self):
        # Arquivos JSON temporários para não alterar os dados da aplicação
        pasta = Path(tempfile.mkdtemp())
        self.arquivo_paineis = pasta / "paineis.json"
        self.arquivo_cadastros = pasta / "cadastros.json"
        self.arquivo_paineis.write_text("[]", encoding="utf-8")
        self.arquivo_cadastros.write_text(json.dumps(CADASTROS), encoding="utf-8")
        configuracao = override_settings(
            PAINEIS_ARQUIVO=self.arquivo_paineis,
            CADASTROS_ARQUIVO=self.arquivo_cadastros,
        )
        configuracao.enable()
        self.addCleanup(configuracao.disable)

        self.fake = Faker("pt_BR")
        self.fake.seed_instance(2026)

        self.browser = build_driver()
        self.addCleanup(self.browser.quit)

    # ------------------------------------------------------------------
    # Massa de teste
    # ------------------------------------------------------------------

    def _gerar_dados_painel(self):
        return {
            "numero_serie": self.fake.bothify(text="PS-####"),
            "marca": "SolarTech",
            "modelo": "ST-550",
            "potencia_pico": "550",
            "eficiencia": "21.3",
            "data_fabricacao": "2026-03-10",
            "situacao": "Ativo",
            "fornecedor": "Fornecedor Sol Ltda",
            "inversor": "INV-001",
            "cooperado": "Maria Souza",
            "data_compra": "2026-04-10",
            "garantia_compra": "12",
            "data_instalacao": "2026-04-20",
            "garantia_instalacao": "24",
            "data_entrada_operacao": "2026-05-01",
        }

    # ------------------------------------------------------------------
    # Interação com a interface
    # ------------------------------------------------------------------

    def _acessar(self, rota):
        self.browser.get(self.live_server_url + ROUTES[rota])

    def _find(self, chave):
        return self.browser.find_element(*LOCATORS[chave])

    def _opcoes(self, campo):
        select = Select(self._find(campo))
        return [opcao.text for opcao in select.options if opcao.get_attribute("value")]

    def _preencher(self, campo, valor):
        elemento = self._find(campo)
        if elemento.tag_name == "select":
            Select(elemento).select_by_visible_text(valor)
        elif elemento.get_attribute("type") == "date":
            # O formato digitado num campo de data depende do idioma do navegador,
            # então o valor é informado no padrão AAAA-MM-DD.
            self.browser.execute_script("arguments[0].value = arguments[1];", elemento, valor)
        else:
            elemento.clear()
            elemento.send_keys(valor)

    def _preencher_formulario(self, dados):
        for campo, valor in dados.items():
            self._preencher(campo, valor)

    def _linha_da_consulta(self, numero_serie):
        linhas = self._find("lista_paineis").find_elements(By.TAG_NAME, "tr")
        for linha in linhas:
            if numero_serie in linha.text:
                return linha
        return None

    # ------------------------------------------------------------------
    # Casos de teste (CT001)
    # ------------------------------------------------------------------

    def test_fp_cadastrar_painel_e_consultar_na_listagem(self):
        """🟢 [FP] - FLUXO PRINCIPAL: Cadastro de painel solar e consulta na listagem."""
        dados = self._gerar_dados_painel()

        # O ator acessa a página de inclusão de painel solar. Ele verifica que o
        # título da página é "Inclusão de painel solar" e que existem os campos,
        # com * nos obrigatórios: [RN1]
        self._acessar("novo")
        self.assertEqual(self._find("titulo").text, "Inclusão de painel solar")

        for campo, tipo, rotulo_esperado in CAMPOS:
            controle = self._find(campo)
            self.assertTrue(controle.is_displayed(), f"Campo '{campo}' não está visível.")
            if tipo == "select":
                self.assertEqual(controle.tag_name, "select", campo)
            else:
                self.assertEqual(controle.get_attribute("type"), tipo, campo)

            rotulo = self.browser.find_element(By.CSS_SELECTOR, f'label[for="{controle.get_attribute("id")}"]')
            self.assertEqual(rotulo.text.replace("*", "").strip(), rotulo_esperado)
            if campo in OBRIGATORIOS:
                self.assertIn("*", rotulo.text, f"'{rotulo_esperado}' deveria ter *.")
            else:
                self.assertNotIn("*", rotulo.text, f"'{rotulo_esperado}' não deveria ter *.")

        self.assertTrue(self._find("btn_salvar").is_displayed())

        # O ator abre a lista de Marca e verifica que ela traz só os fabricantes
        # ativos, em ordem alfabética: Alfa Solar, Brisa Painéis e SolarTech. [RN2]
        self.assertEqual(self._opcoes("marca"), ["Alfa Solar", "Brisa Painéis", "SolarTech"])

        # O ator seleciona a Marca SolarTech. A lista de Modelo passa a mostrar só
        # ST-550 e ST-600, e ele seleciona ST-550. [RN2]
        self._preencher("marca", "SolarTech")
        self.assertEqual(self._opcoes("modelo"), ["ST-550", "ST-600"])

        # O ator abre a lista de Inversor conectado e verifica que ela traz só os
        # inversores ativos: INV-001, INV-003 e INV-005. [RN3]
        self.assertEqual(self._opcoes("inversor"), ["INV-001", "INV-003", "INV-005"])

        # O ator preenche os demais campos com os dados do painel, seleciona o
        # Inversor INV-001 e a cooperada Maria Souza, e informa os dados
        # complementares de compra, instalação e entrada em operação.
        self._preencher_formulario(dados)

        # Ao concluir, ele seleciona "Salvar".
        self._find("btn_salvar").click()

        # O sistema verifica os dados, grava o painel e exibe a página de
        # inclusão novamente com a mensagem "Painel solar cadastrado com sucesso
        # e vinculado ao Cooperado Maria Souza". [RN6]
        self.assertEqual(self._find("titulo").text, "Inclusão de painel solar")
        self.assertEqual(
            self._find("mensagem").text,
            "Painel solar cadastrado com sucesso e vinculado ao Cooperado Maria Souza",
        )

        # O ator seleciona "Consultar" no menu.
        self._find("menu_consultar").click()

        # O sistema exibe a consulta de painéis solares. O ator verifica que o
        # painel cadastrado está na lista, com a Usina Alfa herdada do Inversor
        # INV-001. [RN3]
        linha = self._linha_da_consulta(dados["numero_serie"])
        self.assertIsNotNone(linha, "O painel cadastrado não está na consulta.")
        self.assertIn("INV-001", linha.text)
        self.assertIn("Usina Alfa", linha.text)
        self.assertIn("Maria Souza", linha.text)
