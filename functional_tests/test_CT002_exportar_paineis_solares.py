"""
CT002 - Exportar painéis solares

Objetivo: Permitir que o usuário exporte em arquivo a lista de painéis
solares da consulta, respeitando os filtros aplicados.

Requisitos:
- Feature #35845 - Exportação de painéis solares (US #35853, CA #35846)
- Feature #24260 - Consulta de painéis solares (US #24507, CA #24504)

Ator:
- Usuário do BVapp com acesso à gestão de painéis solares

Testes funcionais automatizados a partir de `CT002_exportar_paineis_solares.py`,
com Selenium WebDriver.

Autor:
- Alan Borba
"""

import csv
import json
import os
import tempfile
import time
from pathlib import Path
from unittest import skip

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings
from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

# Pré-condições do cenário
CADASTROS = {
    "fabricantes": [
        {"nome": "SolarTech", "ativo": True, "modelos": ["ST-550", "ST-600"]},
        {"nome": "Alfa Solar", "ativo": True, "modelos": ["AS-400"]},
    ],
    "fornecedores": [
        {"nome": "Fornecedor Sol Ltda", "ativo": True},
    ],
    "inversores": [
        {"codigo": "INV-001", "usina": "Usina Alfa", "ativo": True},
        {"codigo": "INV-003", "usina": "Usina Beta", "ativo": True},
    ],
    "cooperados": [
        {"nome": "Maria Souza", "ativo": True},
        {"nome": "João Lima", "ativo": True},
    ],
}

ROUTES = {
    "consulta": "/paineis/",
}

LOCATORS = {
    "btn_filtrar": (By.XPATH, "//button[contains(., 'Filtrar')]"),
    "btn_exportar": (By.LINK_TEXT, "Exportar CSV"),
    "usina": (By.NAME, "usina"),
    "por_pagina": (By.NAME, "por_pagina"),
}

# [RN2] Colunas do arquivo
COLUNAS_CSV = [
    "Número de Série", "Potência", "Modelo", "Fabricante", "Fornecedor", "Usina",
    "Inversor", "Posse", "Situação", "Garantia de Compra", "Garantia de Instalação",
    "Data de Instalação", "Data de Entrada em Operação",
]


def build_driver(pasta_download):
    options = webdriver.ChromeOptions()
    if os.getenv("HEADLESS"):
        options.add_argument("--headless=new")
    options.add_experimental_option("prefs", {
        "download.default_directory": str(pasta_download),
        "download.prompt_for_download": False,
    })
    return webdriver.Chrome(options=options)


class ExportarPaineisSolaresTest(StaticLiveServerTestCase):
    """Testes funcionais do cenário CT002 - Exportar painéis solares."""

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

        # Pasta onde o navegador salva o arquivo exportado
        self.pasta_download = pasta / "downloads"
        self.pasta_download.mkdir()

        self.browser = build_driver(self.pasta_download)
        self.addCleanup(self.browser.quit)

    # ------------------------------------------------------------------
    # Pré-condições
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

    def _cadastrar_15_paineis(self):
        # De PS-0101 a PS-0112: SolarTech, INV-001 (Usina Alfa), Maria Souza.
        # De PS-0113 a PS-0115: Alfa Solar, INV-003 (Usina Beta), João Lima.
        paineis = []
        for numero in range(101, 116):
            if numero <= 112:
                paineis.append(self._painel(f"PS-0{numero}", "SolarTech", "ST-550", "INV-001", "Maria Souza"))
            else:
                paineis.append(self._painel(f"PS-0{numero}", "Alfa Solar", "AS-400", "INV-003", "João Lima"))
        self.arquivo_paineis.write_text(json.dumps(paineis), encoding="utf-8")

    # ------------------------------------------------------------------
    # Interação com a interface
    # ------------------------------------------------------------------

    def _acessar(self, rota):
        self.browser.get(self.live_server_url + ROUTES[rota])

    def _find(self, chave):
        return self.browser.find_element(*LOCATORS[chave])

    def _clicar(self, alvo):
        # Clica e espera a próxima página carregar, para não ler a página antiga
        elemento = self._find(alvo) if isinstance(alvo, str) else alvo
        pagina_atual = self.browser.find_element(By.TAG_NAME, "html")
        elemento.click()
        WebDriverWait(self.browser, 5, ignored_exceptions=[WebDriverException]).until(
            EC.staleness_of(pagina_atual)
        )

    def _ler_csv_baixado(self):
        # Espera o download terminar (até 10 segundos)
        for _ in range(50):
            arquivos = list(self.pasta_download.glob("*.csv"))
            if arquivos:
                with arquivos[0].open(encoding="utf-8-sig", newline="") as arquivo:
                    return list(csv.reader(arquivo, delimiter=";"))
            time.sleep(0.2)
        self.fail("O arquivo CSV não foi baixado.")

    # ------------------------------------------------------------------
    # Casos de teste (CT002)
    # ------------------------------------------------------------------

    def test_fp_exportar_a_lista_em_csv(self):
        """🟢 [FP] - FLUXO PRINCIPAL: Exportar a lista em CSV."""
        self._cadastrar_15_paineis()

        # O ator acessa a consulta de painéis solares e escolhe 10 por página.
        self._acessar("consulta")
        Select(self._find("por_pagina")).select_by_visible_text("10")
        self._clicar("btn_filtrar")

        # O ator seleciona "Exportar CSV". O download não troca de página.
        self._find("btn_exportar").click()

        # O sistema inicia o download do arquivo CSV. [RN1]
        linhas = self._ler_csv_baixado()

        # O ator abre o arquivo e verifica que a primeira linha traz as colunas
        # do CA. [RN2]
        self.assertEqual(linhas[0], COLUNAS_CSV)

        # O ator verifica que o arquivo traz os 15 painéis, e não só os 10 da
        # página exibida. [RN3]
        registros = [dict(zip(linhas[0], linha)) for linha in linhas[1:]]
        self.assertEqual(
            sorted(registro["Número de Série"] for registro in registros),
            [f"PS-0{numero}" for numero in range(101, 116)],
        )

        # O ator verifica que os valores de cada linha correspondem aos do painel
        # cadastrado. [RN2]
        for registro in registros:
            with self.subTest(numero_serie=registro["Número de Série"]):
                if registro["Número de Série"] <= "PS-0112":
                    esperado = ("SolarTech", "ST-550", "INV-001", "Usina Alfa", "Maria Souza")
                else:
                    esperado = ("Alfa Solar", "AS-400", "INV-003", "Usina Beta", "João Lima")
                obtido = (
                    registro["Fabricante"], registro["Modelo"], registro["Inversor"],
                    registro["Usina"], registro["Posse"],
                )
                self.assertEqual(obtido, esperado)
                self.assertEqual(registro["Potência"], "550")
                self.assertEqual(registro["Fornecedor"], "Fornecedor Sol Ltda")
                self.assertEqual(registro["Situação"], "Ativo")

    def test_a1_exportar_com_filtros(self):
        """🟠 [A1] - EXPORTAR COM FILTROS"""
        self._cadastrar_15_paineis()

        # O ator aplica o filtro Usina = Usina Beta na consulta.
        self._acessar("consulta")
        Select(self._find("usina")).select_by_visible_text("Usina Beta")
        self._clicar("btn_filtrar")

        # O ator seleciona "Exportar CSV". O download não troca de página.
        self._find("btn_exportar").click()

        # O arquivo traz só os painéis que atendem ao filtro: PS-0113, PS-0114 e
        # PS-0115. [RN4]
        linhas = self._ler_csv_baixado()
        self.assertEqual(sorted(linha[0] for linha in linhas[1:]), ["PS-0113", "PS-0114", "PS-0115"])

    @skip("Pendente: o aceite do PDF e do Excel está bloqueado no CA #35846 até definirem o conteúdo mínimo")
    def test_a2_exportar_em_pdf_ou_excel(self):
        """🟠 [A2] - EXPORTAR EM PDF OU EXCEL"""
        raise NotImplementedError

    @skip("Pendente: a exportação individual é em PDF, que ainda não tem conteúdo definido no CA #35846")
    def test_a3_exportar_um_painel(self):
        """🟠 [A3] - EXPORTAR UM PAINEL"""
        raise NotImplementedError

    @skip("Pendente: o sistema ainda não tem login nem perfis, e a geração do CSV é imediata")
    def test_a4_exportacao_recusada_em_andamento_ou_com_falha(self):
        """🟠 [A4] - EXPORTAÇÃO RECUSADA, EM ANDAMENTO OU COM FALHA"""
        raise NotImplementedError
