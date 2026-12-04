"""
CT002 - Exportar painéis solares

Objetivo: Permitir que o usuário exporte em arquivo a lista de painéis
solares da consulta, respeitando os filtros aplicados.

Requisitos:
- Feature #35845 - Exportação de painéis solares (US #35853, CA #35846)
- Feature #24260 - Consulta de painéis solares (US #24507, CA #24504)

Ator:
- Usuário do BVapp com acesso à gestão de painéis solares

Pré-condições:
- Estão cadastrados 15 painéis, de PS-0101 a PS-0115. De PS-0101 a PS-0112:
  Marca SolarTech, Inversor INV-001 (Usina Alfa), cooperada Maria Souza.
  De PS-0113 a PS-0115: Marca Alfa Solar, Inversor INV-003 (Usina Beta),
  cooperado João Lima.

Autor:
- Alan Borba
"""

import csv
import time
from unittest import skip

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from .base import PaineisSolaresTestCase

# Cadastros de apoio, no formato do arquivo dados/cadastros.json. Antes de
# cada teste, a base (base.py) grava este conteúdo num arquivo temporário.
# Os 15 painéis do cabeçalho são gravados por _cadastrar_15_paineis.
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


class ExportarPaineisSolaresTest(PaineisSolaresTestCase):
    """Testes funcionais do cenário CT002 - Exportar painéis solares."""

    CADASTROS = CADASTROS
    ROUTES = ROUTES
    LOCATORS = LOCATORS

    # ------------------------------------------------------------------
    # Arquivo exportado
    # ------------------------------------------------------------------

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
        """🟢 [FP] - FLUXO PRINCIPAL: EXPORTAR A LISTA EM CSV"""
        # Estão cadastrados os 15 painéis das pré-condições.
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
        # Número de Série, Potência, Modelo, Fabricante, Fornecedor, Usina,
        # Inversor, Posse, Situação, Garantia de Compra, Garantia de Instalação,
        # Data de Instalação e Data de Entrada em Operação. [RN2]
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
        # Estão cadastrados os 15 painéis das pré-condições.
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
        # Pendente: o ator escolhe o formato PDF ou Excel e o sistema entrega o
        # arquivo no formato escolhido. [RN1]
        raise NotImplementedError

    @skip("Pendente: a exportação individual é em PDF, que ainda não tem conteúdo definido no CA #35846")
    def test_a3_exportar_um_painel(self):
        """🟠 [A3] - EXPORTAR UM PAINEL"""
        # Pendente: o ator escolhe um painel e solicita a exportação individual. O
        # sistema entrega um PDF só com o cadastro escolhido. Se o painel não
        # existir ou estiver excluído, o sistema informa a indisponibilidade. [RN1]
        raise NotImplementedError

    @skip("Pendente: o sistema ainda não tem login nem perfis, e a geração do CSV é imediata")
    def test_a4_exportacao_recusada_em_andamento_ou_com_falha(self):
        """🟠 [A4] - EXPORTAÇÃO RECUSADA, EM ANDAMENTO OU COM FALHA"""
        # Pendente: sem autorização para consultar a listagem, a exportação é
        # recusada. Durante a preparação, o botão fica indisponível e o sistema
        # indica que o arquivo está sendo preparado. Se o arquivo não puder ser
        # gerado, o sistema informa a falha. [RN5]
        raise NotImplementedError


# 🟣 [RN1] FORMATOS
# ---------------------------------------------------------------

# A exportação da lista oferece PDF e Excel; o CSV é uma opção adicional e
# não substitui o Excel. A exportação de um painel é em PDF. O arquivo
# entregue corresponde ao formato pedido. O aceite do PDF e do Excel está
# bloqueado no próprio CA até definirem o conteúdo mínimo de cada formato.
# (CA #35846 e #24504)

# 🟣 [RN2] DADOS DO ARQUIVO
# ---------------------------------------------------------------

# O CSV apresenta Número de Série, Potência, Modelo, Fabricante, Fornecedor,
# Usina, Inversor, Posse, Situação, Garantia de Compra, Garantia de
# Instalação, Data de Instalação e Data de Entrada em Operação, com os
# valores dos painéis selecionados. (CA #35846)

# 🟣 [RN3] RESULTADO COMPLETO DA CONSULTA
# ---------------------------------------------------------------

# A exportação abrange todos os registros que atendem à consulta, sem se
# limitar à página exibida. (CA #35846)

# 🟣 [RN4] FILTROS DA EXPORTAÇÃO
# ---------------------------------------------------------------

# O conjunto exportado respeita os filtros da consulta. Registros que não
# atendem aos filtros não entram no arquivo. (CA #35846 e #24504)

# 🟣 [RN5] AUTORIZAÇÃO, ANDAMENTO E FALHA
# ---------------------------------------------------------------

# Exportar exige autorização para consultar a listagem. Durante a
# preparação, a ação fica indisponível e o usuário é avisado. Se não for
# possível gerar o arquivo, o sistema informa a falha sem entregar o erro
# como relatório. (CA #35846)


# DÚVIDAS PARA ESCLARECIMENTO
# ---------------------------------------------------------------

# 1. Consulta sem resultados: o arquivo traz só o cabeçalho, uma mensagem,
#    ou a exportação é bloqueada?
# 2. O arquivo deve manter a ordenação escolhida na tela?
# 3. Qual é a unidade da Potência no arquivo?
