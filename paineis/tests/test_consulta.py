"""
Testes unitários das regras de consulta dos cadastros e dos painéis.

Autor:
- Alan Borba
"""

from django.test import SimpleTestCase

from paineis import consulta

CADASTROS = {
    "fabricantes": [
        {"nome": "SolarTech", "ativo": True, "modelos": ["ST-550", "ST-600"]},
        {"nome": "Alfa Solar", "ativo": True, "modelos": ["AS-400"]},
        {"nome": "Velha Energia", "ativo": False, "modelos": ["VE-100"]},
    ],
    "fornecedores": [
        {"nome": "Fornecedor Sol Ltda", "ativo": True},
        {"nome": "Fornecedor Antigo", "ativo": False},
    ],
    "inversores": [
        {"codigo": "INV-001", "usina": "Usina Alfa", "ativo": True},
        {"codigo": "INV-003", "usina": "Usina Beta", "ativo": True},
        {"codigo": "INV-009", "usina": "Usina Alfa", "ativo": False},
    ],
    "cooperados": [
        {"nome": "Maria Souza", "ativo": True},
        {"nome": "João Lima", "ativo": True},
    ],
}


class OpcoesDoFormularioTest(SimpleTestCase):
    def test_marcas_ativas_em_ordem_alfabetica(self):
        # [RN2] Só fabricantes ativos, em ordem alfabética
        self.assertEqual(consulta.marcas_ativas(CADASTROS), ["Alfa Solar", "SolarTech"])

    def test_modelos_por_marca_so_das_marcas_ativas(self):
        # [RN2] O Modelo depende da Marca
        self.assertEqual(
            consulta.modelos_por_marca(CADASTROS),
            {"SolarTech": ["ST-550", "ST-600"], "Alfa Solar": ["AS-400"]},
        )

    def test_inversores_ativos(self):
        # [RN3] Só inversores ativos
        self.assertEqual(consulta.inversores_ativos(CADASTROS), ["INV-001", "INV-003"])

    def test_fornecedores_ativos(self):
        self.assertEqual(consulta.fornecedores_ativos(CADASTROS), ["Fornecedor Sol Ltda"])

    def test_cooperados(self):
        self.assertEqual(consulta.cooperados(CADASTROS), ["Maria Souza", "João Lima"])


class UsinaDoInversorTest(SimpleTestCase):
    def test_usina_herdada_do_inversor(self):
        # [RN3] A Usina do painel é a do Inversor conectado
        self.assertEqual(consulta.usina_do_inversor(CADASTROS, "INV-001"), "Usina Alfa")
        self.assertEqual(consulta.usina_do_inversor(CADASTROS, "INV-003"), "Usina Beta")

    def test_inversor_inexistente_nao_tem_usina(self):
        self.assertEqual(consulta.usina_do_inversor(CADASTROS, "INV-999"), "")


def painel(numero_serie, marca="SolarTech", inversor="INV-001", cooperado="Maria Souza"):
    return {
        "numero_serie": numero_serie,
        "marca": marca,
        "modelo": "ST-550" if marca == "SolarTech" else "AS-400",
        "fornecedor": "Fornecedor Sol Ltda",
        "inversor": inversor,
        "cooperado": cooperado,
    }


PAINEIS = [
    painel("PS-0003"),
    painel("PS-0001"),
    painel("PS-0002", marca="Alfa Solar", inversor="INV-003", cooperado="João Lima"),
]


class FiltrarPaineisTest(SimpleTestCase):
    def test_sem_filtros_retorna_todos(self):
        self.assertEqual(consulta.filtrar(PAINEIS, CADASTROS, {}), PAINEIS)

    def test_filtro_por_usina_usa_o_inversor(self):
        # [RN8] A Usina vem do Inversor do painel
        resultado = consulta.filtrar(PAINEIS, CADASTROS, {"usina": "Usina Beta"})
        self.assertEqual([p["numero_serie"] for p in resultado], ["PS-0002"])

    def test_filtros_juntos_se_somam(self):
        # [RN8] Marca SolarTech e Cooperado João Lima: nenhum painel atende aos dois
        filtros = {"marca": "SolarTech", "cooperado": "João Lima"}
        self.assertEqual(consulta.filtrar(PAINEIS, CADASTROS, filtros), [])

    def test_filtro_vazio_e_ignorado(self):
        filtros = {"marca": "", "inversor": "INV-001"}
        resultado = consulta.filtrar(PAINEIS, CADASTROS, filtros)
        self.assertEqual([p["numero_serie"] for p in resultado], ["PS-0003", "PS-0001"])


class OrdenarPaineisTest(SimpleTestCase):
    def test_ordem_padrao_decrescente_de_inclusao(self):
        # [RN7] O último painel incluído aparece primeiro
        resultado = consulta.ordenar(PAINEIS, "")
        self.assertEqual([p["numero_serie"] for p in resultado], ["PS-0002", "PS-0001", "PS-0003"])

    def test_ordenar_por_numero_de_serie(self):
        resultado = consulta.ordenar(PAINEIS, "numero_serie")
        self.assertEqual([p["numero_serie"] for p in resultado], ["PS-0001", "PS-0002", "PS-0003"])

    def test_coluna_desconhecida_usa_a_ordem_padrao(self):
        resultado = consulta.ordenar(PAINEIS, "senha")
        self.assertEqual([p["numero_serie"] for p in resultado], ["PS-0002", "PS-0001", "PS-0003"])


class PaginarPaineisTest(SimpleTestCase):
    def setUp(self):
        self.quinze = [painel(f"PS-0{numero}") for numero in range(101, 116)]

    def test_primeira_pagina_com_10(self):
        # [RN8] Página atual, total de páginas, total de registros e quantidade
        pagina = consulta.paginar(self.quinze, 1, "10")
        self.assertEqual(len(pagina["itens"]), 10)
        self.assertEqual(pagina["numero"], 1)
        self.assertEqual(pagina["total_paginas"], 2)
        self.assertEqual(pagina["total_registros"], 15)

    def test_segunda_pagina_com_o_restante(self):
        pagina = consulta.paginar(self.quinze, 2, "10")
        self.assertEqual([p["numero_serie"] for p in pagina["itens"]], [f"PS-0{n}" for n in range(111, 116)])

    def test_todos_em_uma_pagina(self):
        pagina = consulta.paginar(self.quinze, 1, "Todos")
        self.assertEqual(len(pagina["itens"]), 15)
        self.assertEqual(pagina["total_paginas"], 1)

    def test_pagina_fora_do_intervalo_vai_para_a_ultima(self):
        pagina = consulta.paginar(self.quinze, 9, "10")
        self.assertEqual(pagina["numero"], 2)

    def test_lista_vazia_tem_uma_pagina(self):
        pagina = consulta.paginar([], 1, "10")
        self.assertEqual(pagina["itens"], [])
        self.assertEqual(pagina["total_paginas"], 1)


class FormatarDataTest(SimpleTestCase):
    def test_data_no_padrao_brasileiro(self):
        self.assertEqual(consulta.formatar_data("2026-04-10"), "10/04/2026")

    def test_data_vazia(self):
        self.assertEqual(consulta.formatar_data(""), "")


class SituacaoTest(SimpleTestCase):
    def test_ativo_passa_para_inativo(self):
        # [RN11] A situação alterna entre Ativo e Inativo
        self.assertEqual(consulta.nova_situacao("Ativo"), "Inativo")

    def test_inativo_passa_para_ativo(self):
        self.assertEqual(consulta.nova_situacao("Inativo"), "Ativo")


class MotivoParaNaoExcluirTest(SimpleTestCase):
    def test_painel_de_cooperado_com_outros_paineis_pode_ser_excluido(self):
        paineis = [painel("PS-0001"), painel("PS-0002")]
        self.assertEqual(consulta.motivo_para_nao_excluir(paineis[0], paineis, CADASTROS), "")

    def test_unico_painel_de_cooperado_ativo_nao_pode_ser_excluido(self):
        # [RN13] Não há exclusão física do único painel de um Cooperado ativo
        paineis = [painel("PS-0001"), painel("PS-0021", cooperado="João Lima")]
        motivo = consulta.motivo_para_nao_excluir(paineis[1], paineis, CADASTROS)
        self.assertEqual(
            motivo,
            "Exclusão não permitida: o painel PS-0021 é o único vinculado ao Cooperado ativo João Lima.",
        )

    def test_unico_painel_de_cooperado_inativo_pode_ser_excluido(self):
        cadastros = {**CADASTROS, "cooperados": [{"nome": "Maria Souza", "ativo": False}]}
        paineis = [painel("PS-0001")]
        self.assertEqual(consulta.motivo_para_nao_excluir(paineis[0], paineis, cadastros), "")
