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
