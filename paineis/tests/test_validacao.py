"""
Testes unitários das validações do cadastro e da edição de painéis.

Autor:
- Alan Borba
"""

from django.test import SimpleTestCase

from paineis import validacao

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
        {"codigo": "INV-009", "usina": "Usina Alfa", "ativo": False},
    ],
    "cooperados": [
        {"nome": "Maria Souza", "ativo": True},
    ],
}

HOJE = "2026-11-06"


def dados_validos(**alteracoes):
    dados = {
        "numero_serie": "PS-0007",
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
    dados.update(alteracoes)
    return dados


class CamposObrigatoriosTest(SimpleTestCase):
    def test_dados_validos_nao_tem_erros(self):
        self.assertEqual(validacao.validar_painel(dados_validos(), CADASTROS, [], hoje=HOJE), {})

    def test_cada_campo_obrigatorio_vazio(self):
        # [RN1] Um alerta para o campo que ficou vazio
        for campo in validacao.OBRIGATORIOS:
            with self.subTest(campo=campo):
                erros = validacao.validar_obrigatorios(dados_validos(**{campo: ""}))
                self.assertEqual(erros, {campo: "Campo obrigatório."})


class NumeroDeSerieEPotenciaTest(SimpleTestCase):
    def test_espacos_no_inicio_e_no_fim_sao_removidos(self):
        # [RN4]
        dados = validacao.normalizar({"numero_serie": "   PS-0006   "})
        self.assertEqual(dados["numero_serie"], "PS-0006")

    def test_numero_de_serie_so_com_espacos_fica_vazio(self):
        dados = validacao.normalizar(dados_validos(numero_serie="     "))
        self.assertEqual(validacao.validar_obrigatorios(dados), {"numero_serie": "Campo obrigatório."})

    def test_numero_de_serie_com_100_e_101_caracteres(self):
        self.assertEqual(validacao.validar_numero_serie("A" * 100, []), "")
        self.assertEqual(
            validacao.validar_numero_serie("A" * 101, []),
            "O Número de Série deve ter até 100 caracteres.",
        )

    def test_numero_de_serie_repetido(self):
        paineis = [{"numero_serie": "PS-0007"}]
        self.assertEqual(
            validacao.validar_numero_serie("PS-0007", paineis),
            "Já existe um painel com este Número de Série.",
        )

    def test_na_edicao_o_proprio_numero_de_serie_nao_conta_como_repetido(self):
        paineis = [{"numero_serie": "PS-0007"}]
        self.assertEqual(validacao.validar_numero_serie("PS-0007", paineis, edicao=True), "")

    def test_potencia_zero_negativa_ou_invalida(self):
        for potencia in ("0", "-10", "abc"):
            with self.subTest(potencia=potencia):
                self.assertEqual(
                    validacao.validar_potencia(potencia),
                    "A Potência de Pico deve ser maior que zero.",
                )
        self.assertEqual(validacao.validar_potencia("550"), "")


class VinculosTest(SimpleTestCase):
    def test_modelo_de_outra_marca(self):
        # [RN2]
        erros = validacao.validar_vinculos(dados_validos(modelo="AS-400"), CADASTROS)
        self.assertEqual(erros, {"modelo": "Selecione um modelo da marca escolhida."})

    def test_marca_inativa(self):
        erros = validacao.validar_vinculos(dados_validos(marca="Velha Energia", modelo="VE-100"), CADASTROS)
        self.assertEqual(erros, {"marca": "Selecione uma marca ativa."})

    def test_inversor_inativo(self):
        # [RN3]
        erros = validacao.validar_vinculos(dados_validos(inversor="INV-009"), CADASTROS)
        self.assertEqual(erros, {"inversor": "O inversor selecionado está inativo."})

    def test_fornecedor_inativo(self):
        erros = validacao.validar_vinculos(dados_validos(fornecedor="Fornecedor Antigo"), CADASTROS)
        self.assertEqual(erros, {"fornecedor": "O fornecedor selecionado está inativo."})


class DatasEGarantiasTest(SimpleTestCase):
    def validar(self, **alteracoes):
        return validacao.validar_datas(dados_validos(**alteracoes), hoje=HOJE)

    def test_datas_e_garantias_validas(self):
        self.assertEqual(self.validar(), {})

    def test_sem_dados_complementares(self):
        # [RN5] Os dados complementares são opcionais
        vazios = dict.fromkeys(
            ["data_compra", "garantia_compra", "data_instalacao", "garantia_instalacao", "data_entrada_operacao"], ""
        )
        self.assertEqual(self.validar(**vazios), {})

    def test_pares_de_data_e_garantia(self):
        self.assertIn("garantia_compra", self.validar(garantia_compra=""))
        self.assertIn("data_compra", self.validar(data_compra="", data_instalacao="", garantia_instalacao="", data_entrada_operacao=""))
        self.assertIn("garantia_instalacao", self.validar(garantia_instalacao=""))
        self.assertIn("data_instalacao", self.validar(data_instalacao="", data_entrada_operacao=""))

    def test_data_de_compra_futura(self):
        erros = self.validar(data_compra="2026-11-07", data_instalacao="2026-11-07", data_entrada_operacao="2026-11-07")
        self.assertEqual(erros, {"data_compra": "A Data de Compra não pode ser posterior à data atual."})

    def test_garantia_negativa(self):
        self.assertEqual(self.validar(garantia_compra="-1"), {"garantia_compra": "A garantia não pode ser negativa."})
        self.assertEqual(
            self.validar(garantia_instalacao="-1"),
            {"garantia_instalacao": "A garantia não pode ser negativa."},
        )

    def test_instalacao_antes_da_compra(self):
        erros = self.validar(data_instalacao="2026-04-05")
        self.assertEqual(erros, {"data_instalacao": "A Data de Instalação não pode ser anterior à Data de Compra."})

    def test_entrada_em_operacao_antes_da_instalacao(self):
        erros = self.validar(data_entrada_operacao="2026-04-15")
        self.assertEqual(
            erros,
            {"data_entrada_operacao": "A Data de Entrada em Operação não pode ser anterior à Data de Instalação."},
        )
