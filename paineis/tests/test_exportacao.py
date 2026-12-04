"""
Testes unitários da geração do arquivo CSV da exportação.

Autor:
- Alan Borba
"""

import csv
import io

from django.test import SimpleTestCase

from paineis import exportacao

CABECALHO = [
    "Número de Série", "Potência", "Modelo", "Fabricante", "Fornecedor", "Usina",
    "Inversor", "Posse", "Situação", "Garantia de Compra", "Garantia de Instalação",
    "Data de Instalação", "Data de Entrada em Operação",
]


def painel(numero_serie, **outros):
    dados = {
        "numero_serie": numero_serie,
        "marca": "SolarTech",
        "modelo": "ST-550",
        "potencia_pico": "550",
        "eficiencia": "21.3",
        "data_fabricacao": "2026-03-10",
        "situacao": "Ativo",
        "fornecedor": "Fornecedor Sol Ltda",
        "inversor": "INV-001",
        "usina": "Usina Alfa",
        "cooperado": "Maria Souza",
        "data_compra": "2026-04-10",
        "garantia_compra": "12",
        "data_instalacao": "2026-04-20",
        "garantia_instalacao": "24",
        "data_entrada_operacao": "2026-05-01",
    }
    dados.update(outros)
    return dados


def ler(conteudo):
    return list(csv.reader(io.StringIO(conteudo), delimiter=";"))


class GerarCsvTest(SimpleTestCase):
    def test_cabecalho_com_as_colunas_do_ca(self):
        # [RN2]
        linhas = ler(exportacao.gerar_csv([]))
        self.assertEqual(linhas[0], CABECALHO)

    def test_uma_linha_por_painel(self):
        linhas = ler(exportacao.gerar_csv([painel("PS-0101"), painel("PS-0102")]))
        self.assertEqual([linha[0] for linha in linhas[1:]], ["PS-0101", "PS-0102"])

    def test_valores_do_painel_em_cada_coluna(self):
        # [RN2] A Posse é o Cooperado vinculado ao painel
        linhas = ler(exportacao.gerar_csv([painel("PS-0101")]))
        self.assertEqual(
            linhas[1],
            [
                "PS-0101", "550", "ST-550", "SolarTech", "Fornecedor Sol Ltda", "Usina Alfa",
                "INV-001", "Maria Souza", "Ativo", "12", "24", "20/04/2026", "01/05/2026",
            ],
        )

    def test_painel_sem_dados_complementares(self):
        vazios = dict.fromkeys(
            ["data_compra", "garantia_compra", "data_instalacao", "garantia_instalacao", "data_entrada_operacao"], ""
        )
        linhas = ler(exportacao.gerar_csv([painel("PS-0101", **vazios)]))
        self.assertEqual(linhas[1][-4:], ["", "", "", ""])
