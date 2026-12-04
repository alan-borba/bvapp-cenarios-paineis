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

Pré-condições:
- Fabricantes ativos: Alfa Solar (modelo AS-400), Brisa Painéis (BP-300)
  e SolarTech (ST-550 e ST-600). Fabricante inativo: Velha Energia (VE-100).
- Fornecedor ativo: Fornecedor Sol Ltda.
- Inversores ativos: INV-001 (Usina Alfa), INV-003 (Usina Beta) e
  INV-005 (Usina Gama). Inversor inativo: INV-009 (Usina Alfa).
- Cooperados ativos: Maria Souza e João Lima.

Autor:
- Alan Borba
"""

import json
from unittest import skip

from faker import Faker
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from .base import PaineisSolaresTestCase

# Pré-condições do cabeçalho, no formato do arquivo dados/cadastros.json.
# Antes de cada teste, a base (base.py) grava este conteúdo num arquivo
# temporário. "ativo": False é o que deixa Velha Energia e INV-009 fora das
# listas do formulário.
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
    # Consulta e visualização
    "btn_filtrar": (By.XPATH, "//button[contains(., 'Filtrar')]"),
    "info_paginacao": (By.ID, "info-paginacao"),
    "sem_resultados": (By.ID, "sem-resultados"),
    "proxima_pagina": (By.LINK_TEXT, "Próxima"),
    "ordenar_numero_serie": (By.LINK_TEXT, "Número de Série"),
    "usina": (By.NAME, "usina"),
    "por_pagina": (By.NAME, "por_pagina"),
    "detalhe_painel": (By.ID, "detalhe-painel"),
    "btn_voltar": (By.LINK_TEXT, "Voltar"),
    "erro": (By.ID, "erro"),
    # Confirmação de situação e exclusão
    "confirmacao": (By.ID, "confirmacao"),
    "btn_confirmar": (By.XPATH, "//button[contains(., 'Confirmar')]"),
    "btn_cancelar": (By.LINK_TEXT, "Cancelar"),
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


class ManterPaineisSolaresTest(PaineisSolaresTestCase):
    """Testes funcionais do cenário CT001 - Manter painéis solares."""

    CADASTROS = CADASTROS
    ROUTES = ROUTES
    LOCATORS = LOCATORS

    def setUp(self):
        super().setUp()
        self.fake = Faker("pt_BR")
        self.fake.seed_instance(2026)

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
    # Apoio aos fluxos alternativos
    # ------------------------------------------------------------------

    def _numeros_na_consulta(self):
        linhas = self._find("lista_paineis").find_elements(By.CSS_SELECTOR, "tr.painel")
        return [linha.find_element(By.TAG_NAME, "td").text for linha in linhas]

    def _filtrar(self, **filtros):
        for campo, valor in filtros.items():
            self._preencher(campo, valor)
        self._clicar("btn_filtrar")

    def _acao_na_consulta(self, numero_serie, acao):
        self._acessar("consulta")
        self._clicar(self._linha_da_consulta(numero_serie).find_element(By.LINK_TEXT, acao))

    def _erro_do_campo(self, campo):
        return self.browser.find_element(By.ID, f"erro-{campo}").text

    def _inativar(self, lista, chave, valor):
        # Outro usuário inativa o cadastro enquanto o ator preenche o formulário
        cadastros = json.loads(self.arquivo_cadastros.read_text(encoding="utf-8"))
        for item in cadastros[lista]:
            if item[chave] == valor:
                item["ativo"] = False
        self.arquivo_cadastros.write_text(json.dumps(cadastros), encoding="utf-8")

    def _tentar_cadastrar(self, dados):
        self._acessar("novo")
        self._preencher_formulario(dados)
        self._clicar("btn_salvar")

    # ------------------------------------------------------------------
    # Casos de teste (CT001)
    # ------------------------------------------------------------------

    def test_fp_cadastrar_painel_e_consultar_na_listagem(self):
        """🟢 [FP] - FLUXO PRINCIPAL: CADASTRAR PAINEL SOLAR"""
        dados = self._gerar_dados_painel()

        # O ator acessa a página de inclusão de painel solar. Ele verifica que o
        # título da página é "Inclusão de painel solar" e que existem os campos,
        # com * nos obrigatórios: [RN1]
        # - Número de Série*
        # - Marca*
        # - Modelo*
        # - Potência de Pico (Wp)*
        # - Eficiência (%)*
        # - Data de Fabricação*
        # - Situação*
        # - Fornecedor*
        # - Inversor conectado*
        # - Cooperado*
        # - Data de Compra, Garantia de Compra, Data de Instalação, Garantia de
        #   Instalação e Data de Entrada em Operação (dados complementares) [RN5]
        # - Botão "Salvar"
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
        # complementares de compra, instalação e entrada em operação. [A6][A8]
        self._preencher_formulario(dados)

        # Ao concluir, ele seleciona "Salvar". [A6][A7][A8]
        self._clicar("btn_salvar")

        # O sistema verifica os dados [RN1][RN3][RN4][RN5], grava o painel e exibe
        # a página de inclusão novamente com a mensagem "Painel solar cadastrado
        # com sucesso e vinculado ao Cooperado Maria Souza". [RN6]
        self.assertEqual(self._find("titulo").text, "Inclusão de painel solar")
        self.assertEqual(
            self._find("mensagem").text,
            "Painel solar cadastrado com sucesso e vinculado ao Cooperado Maria Souza",
        )

        # O ator seleciona "Consultar" no menu.
        self._clicar("menu_consultar")

        # O sistema exibe a consulta de painéis solares. O ator verifica que o
        # painel cadastrado está na lista, com a Usina Alfa herdada do Inversor
        # INV-001. [RN3]
        linha = self._linha_da_consulta(dados["numero_serie"])
        self.assertIsNotNone(linha, "O painel cadastrado não está na consulta.")
        self.assertIn("INV-001", linha.text)
        self.assertIn("Usina Alfa", linha.text)
        self.assertIn("Maria Souza", linha.text)

    def test_a1_colunas_e_ordem_padrao(self):
        """🟠 [A1] - CONSULTAR, FILTRAR, ORDENAR E PAGINAR: Colunas e ordem padrão."""
        # Estão cadastrados 15 painéis, de PS-0101 a PS-0115. De PS-0101 a PS-0112:
        # Marca SolarTech, Inversor INV-001 (Usina Alfa), cooperada Maria Souza.
        # De PS-0113 a PS-0115: Marca Alfa Solar, Inversor INV-003 (Usina Beta),
        # cooperado João Lima.
        self._cadastrar_15_paineis()

        # O ator acessa a consulta de painéis solares.
        self._acessar("consulta")

        # O sistema exibe a lista com as colunas Número de Série, Marca, Modelo,
        # Inversor, Cooperado, Usina e Situação. A lista vem em ordem decrescente
        # de inclusão: o último painel cadastrado aparece primeiro. [RN7]
        cabecalhos = [th.text for th in self._find("lista_paineis").find_elements(By.TAG_NAME, "th")]
        self.assertEqual(
            cabecalhos[:7],
            ["Número de Série", "Marca", "Modelo", "Inversor", "Cooperado", "Usina", "Situação"],
        )
        self.assertEqual(self._numeros_na_consulta()[0], "PS-0115")

    def test_a1_paginacao(self):
        """🟠 [A1] - CONSULTAR, FILTRAR, ORDENAR E PAGINAR: Paginação de 10 e Todos."""
        # Estão cadastrados os 15 painéis do primeiro teste do [A1].
        self._cadastrar_15_paineis()
        self._acessar("consulta")

        # O ator escolhe 10 por página. O sistema exibe 10 painéis e informa a
        # página 1 de 2, o total de 15 registros e 10 por página. [RN8]
        self._filtrar(por_pagina="10")
        self.assertEqual(len(self._numeros_na_consulta()), 10)
        self.assertEqual(self._find("info_paginacao").text, "Página 1 de 2 - 15 registros - 10 por página")

        # O ator vai para a página 2 e o sistema exibe os 5 painéis restantes.
        self._clicar("proxima_pagina")
        self.assertEqual(len(self._numeros_na_consulta()), 5)
        self.assertEqual(self._find("info_paginacao").text, "Página 2 de 2 - 15 registros - 10 por página")

        # O ator escolhe "Todos" e o sistema exibe os 15 painéis em uma página. [RN8]
        self._filtrar(por_pagina="Todos")
        self.assertEqual(len(self._numeros_na_consulta()), 15)

    def test_a1_ordenar_por_coluna(self):
        """🟠 [A1] - CONSULTAR, FILTRAR, ORDENAR E PAGINAR: Ordenação pela coluna Número de Série."""
        # Estão cadastrados os 15 painéis do primeiro teste do [A1].
        self._cadastrar_15_paineis()
        self._acessar("consulta")

        # O ator seleciona a coluna Número de Série e o sistema reordena a lista
        # pelo Número de Série. [RN7]
        self._clicar("ordenar_numero_serie")
        numeros = self._numeros_na_consulta()
        self.assertEqual(numeros, sorted(numeros))
        self.assertEqual(numeros[0], "PS-0101")

    def test_a1_filtros(self):
        """🟠 [A1] - CONSULTAR, FILTRAR, ORDENAR E PAGINAR: Filtros, combinação e ausência de resultados."""
        # Estão cadastrados os 15 painéis do primeiro teste do [A1].
        self._cadastrar_15_paineis()

        # O ator aplica o filtro Usina = Usina Beta. O sistema exibe só os painéis
        # dos inversores dessa Usina: PS-0113, PS-0114 e PS-0115. [RN8]
        with self.subTest("Usina Beta"):
            self._acessar("consulta")
            self._filtrar(usina="Usina Beta")
            self.assertEqual(sorted(self._numeros_na_consulta()), ["PS-0113", "PS-0114", "PS-0115"])

        # O ator troca o filtro para Usina = Usina Alfa, com 10 por página, e vai
        # para a página 2. O sistema exibe 2 painéis da Usina Alfa e mantém o
        # filtro aplicado. [RN8]
        with self.subTest("Usina Alfa na página 2"):
            self._acessar("consulta")
            self._filtrar(usina="Usina Alfa", por_pagina="10")
            self._clicar("proxima_pagina")
            self.assertEqual(len(self._numeros_na_consulta()), 2)
            for linha in self._find("lista_paineis").find_elements(By.CSS_SELECTOR, "tr.painel"):
                self.assertIn("Usina Alfa", linha.text)
            self.assertEqual(Select(self._find("usina")).first_selected_option.text, "Usina Alfa")
            self.assertEqual(self._find("info_paginacao").text, "Página 2 de 2 - 12 registros - 10 por página")

        # O ator aplica Marca = SolarTech e Cooperado = João Lima. Nenhum painel
        # atende aos dois filtros e o sistema indica que não há resultados. [RN8]
        with self.subTest("Marca SolarTech e Cooperado João Lima"):
            self._acessar("consulta")
            self._filtrar(marca="SolarTech", cooperado="João Lima")
            self.assertEqual(self._numeros_na_consulta(), [])
            self.assertEqual(self._find("sem_resultados").text, "Nenhum painel encontrado.")

        # O ator aplica Inversor = INV-005. O sistema indica que não há
        # resultados. [RN8]
        with self.subTest("Inversor INV-005"):
            self._acessar("consulta")
            self._filtrar(inversor="INV-005")
            self.assertEqual(self._numeros_na_consulta(), [])
            self.assertEqual(self._find("sem_resultados").text, "Nenhum painel encontrado.")

    @skip("Pendente: definir como simular a indisponibilidade do serviço que fornece a lista.")
    def test_a1_falha_ao_obter_a_lista(self):
        """🟠 [A1] - CONSULTAR, FILTRAR, ORDENAR E PAGINAR: Falha ao obter a lista."""
        # Pendente: o ator acessa a consulta com o serviço da lista indisponível.
        # O sistema indica a falha, sem apresentá-la como lista vazia. [RN8]
        raise NotImplementedError("Não há serviço separado para a lista nesta aplicação.")

    def test_a2_visualizar_painel(self):
        """🟠 [A2] - VISUALIZAR PAINEL: Dados do painel, abrir e fechar sem alterar."""
        painel = self._painel(
            "PS-0007", "SolarTech", "ST-550", "INV-001", "Maria Souza",
            data_compra="2026-04-10", garantia_compra="12",
            data_instalacao="2026-04-20", garantia_instalacao="24",
            data_entrada_operacao="2026-05-01",
        )
        self._gravar_paineis([painel])

        # O ator executa [A1] e seleciona a opção "Ver" do painel.
        self._acessar("consulta")
        self._clicar(self._linha_da_consulta("PS-0007").find_element(By.LINK_TEXT, "Ver"))

        # O sistema apresenta Número de Série, Potência, Modelo, Fabricante,
        # Fornecedor, Usina, Situação, Cooperado, Data de Compra, Garantia de
        # Compra, Data de Instalação, Garantia de Instalação e Data de Entrada em
        # Operação. [RN9]
        esperado = {
            "Número de Série": "PS-0007",
            "Potência": "550 Wp",
            "Modelo": "ST-550",
            "Fabricante": "SolarTech",
            "Fornecedor": "Fornecedor Sol Ltda",
            "Usina": "Usina Alfa",
            "Situação": "Ativo",
            "Cooperado": "Maria Souza",
            "Data de Compra": "10/04/2026",
            "Garantia de Compra": "12",
            "Data de Instalação": "20/04/2026",
            "Garantia de Instalação": "24",
            "Data de Entrada em Operação": "01/05/2026",
        }
        detalhe = self._find("detalhe_painel")
        nomes = [dt.text for dt in detalhe.find_elements(By.TAG_NAME, "dt")]
        valores = [dd.text for dd in detalhe.find_elements(By.TAG_NAME, "dd")]
        self.assertEqual(dict(zip(nomes, valores)), esperado)

        # O ator volta para a consulta, abre o mesmo painel de novo e verifica que
        # os dados continuam iguais. [RN9]
        self._clicar("btn_voltar")
        self._clicar(self._linha_da_consulta("PS-0007").find_element(By.LINK_TEXT, "Ver"))
        detalhe = self._find("detalhe_painel")
        valores_de_novo = [dd.text for dd in detalhe.find_elements(By.TAG_NAME, "dd")]
        self.assertEqual(valores_de_novo, valores)
        self.assertEqual(self._paineis_gravados(), [painel])

    def test_a2_painel_excluido_depois_de_carregar_a_lista(self):
        """🟠 [A2] - VISUALIZAR PAINEL: Painel excluído depois de a lista ser carregada."""
        ps_0007 = self._painel("PS-0007", "SolarTech", "ST-550", "INV-001", "Maria Souza")
        ps_0008 = self._painel("PS-0008", "SolarTech", "ST-550", "INV-001", "Maria Souza")
        self._gravar_paineis([ps_0007, ps_0008])
        self._acessar("consulta")

        # Com a lista já aberta, outro usuário exclui um painel. O ator seleciona
        # esse painel e o sistema informa que ele não foi encontrado, sem mostrar
        # dados de outro painel. [RN9]
        self._gravar_paineis([ps_0007])
        self._clicar(self._linha_da_consulta("PS-0008").find_element(By.LINK_TEXT, "Ver"))
        self.assertEqual(self._find("erro").text, "Painel solar não encontrado.")
        self.assertNotIn("PS-0007", self.browser.find_element(By.TAG_NAME, "body").text)

    @skip("Pendente: o histórico de ordens de serviço depende do módulo de ordens de serviço.")
    def test_a2_historico_de_ordens_de_servico(self):
        """🟠 [A2] - VISUALIZAR PAINEL: Aba Histórico de Ordens de Serviço."""
        # Pendente: o ator abre a aba Histórico de Ordens de Serviço e o sistema
        # apresenta as ordens de serviço do painel. [RN9]
        raise NotImplementedError("Faltam os dados de ordens de serviço para preparar o teste.")

    def test_a3_editar_painel(self):
        """🟠 [A3] - EDITAR PAINEL: Formulário preenchido, troca de Inversor e Cooperado."""
        painel = self._painel(
            "PS-0001", "SolarTech", "ST-550", "INV-001", "Maria Souza",
            data_compra="2026-04-10", garantia_compra="12",
        )
        self._gravar_paineis([painel])

        # O ator executa [A1] e seleciona a opção "Editar" do painel.
        self._acao_na_consulta("PS-0001", "Editar")

        # O sistema exibe o formulário preenchido com os dados atuais, incluindo
        # Fornecedor e Cooperado. O Número de Série aparece somente para leitura.
        # [RN10]
        self.assertEqual(self._find("titulo").text, "Edição de painel solar")
        numero_serie = self._find("numero_serie")
        self.assertEqual(numero_serie.get_attribute("value"), "PS-0001")
        self.assertIsNotNone(numero_serie.get_attribute("readonly"))
        for campo in ("marca", "modelo", "situacao", "fornecedor", "inversor", "cooperado"):
            self.assertEqual(Select(self._find(campo)).first_selected_option.text, painel[campo], campo)
        for campo in ("potencia_pico", "eficiencia", "data_fabricacao", "data_compra", "garantia_compra"):
            self.assertEqual(self._find(campo).get_attribute("value"), painel[campo], campo)

        # O ator troca o Inversor de INV-001 para INV-003 e o Cooperado para João
        # Lima, e seleciona "Salvar".
        self._preencher("inversor", "INV-003")
        self._preencher("cooperado", "João Lima")
        self._clicar("btn_salvar")

        # O sistema verifica os dados [RN1][RN3][RN4][RN5], grava a alteração e
        # exibe a mensagem "Dados do painel solar atualizados com sucesso". [RN10]
        self.assertEqual(self._find("mensagem").text, "Dados do painel solar atualizados com sucesso")

        # O ator verifica na consulta que o painel aparece com o Inversor INV-003,
        # a Usina Beta e o Cooperado João Lima. [RN3][RN10]
        self._acessar("consulta")
        linha = self._linha_da_consulta("PS-0001")
        self.assertIn("INV-003", linha.text)
        self.assertIn("Usina Beta", linha.text)
        self.assertIn("João Lima", linha.text)
        self.assertEqual(len(self._paineis_gravados()), 1)

    def test_a4_alterar_situacao_do_painel(self):
        """🟠 [A4] - ALTERAR SITUAÇÃO DO PAINEL: Cancelar, inativar e reativar."""
        painel = self._painel("PS-0007", "SolarTech", "ST-550", "INV-001", "Maria Souza")
        self._gravar_paineis([painel])

        # Na consulta, o ator seleciona "Inativar" em um painel Ativo.
        self._acao_na_consulta("PS-0007", "Inativar")

        # O sistema pede confirmação e identifica o painel pelo Número de Série.
        # [RN11]
        self.assertIn("PS-0007", self._find("confirmacao").text)

        # O ator cancela e o painel continua Ativo. [RN11]
        self._clicar("btn_cancelar")
        self.assertIn("Ativo", self._linha_da_consulta("PS-0007").text)

        # O ator seleciona "Inativar" de novo e confirma. O painel aparece como
        # Inativo e os demais dados continuam iguais. [RN11]
        self._acao_na_consulta("PS-0007", "Inativar")
        self._clicar("btn_confirmar")
        self.assertIn("Inativo", self._linha_da_consulta("PS-0007").text)
        self.assertEqual(self._paineis_gravados(), [{**painel, "situacao": "Inativo"}])

        # O ator seleciona "Ativar" e confirma. O painel volta a aparecer como
        # Ativo. [RN11]
        self._acao_na_consulta("PS-0007", "Ativar")
        self._clicar("btn_confirmar")
        self.assertIn("Ativo", self._linha_da_consulta("PS-0007").text)
        self.assertEqual(self._paineis_gravados(), [painel])

    def test_a5_excluir_painel(self):
        """🟠 [A5] - EXCLUIR PAINEL: Confirmação com o Cooperado e exclusão."""
        # O painel não tem histórico nem serviço, e a cooperada Maria Souza tem
        # outro painel cadastrado.
        ps_0001 = self._painel("PS-0001", "SolarTech", "ST-550", "INV-001", "Maria Souza")
        ps_0002 = self._painel("PS-0002", "SolarTech", "ST-550", "INV-001", "Maria Souza")
        self._gravar_paineis([ps_0001, ps_0002])

        # O ator executa [A1] e seleciona a opção "Excluir" do painel.
        self._acao_na_consulta("PS-0001", "Excluir")

        # O sistema exibe a confirmação com os dados do Cooperado vinculado. [RN12]
        confirmacao = self._find("confirmacao").text
        self.assertIn("PS-0001", confirmacao)
        self.assertIn("Maria Souza", confirmacao)

        # O ator confirma a exclusão.
        self._clicar("btn_confirmar")

        # O sistema exclui o painel e exibe a mensagem "Painel solar excluído com
        # sucesso". [RN12]
        self.assertEqual(self._find("mensagem").text, "Painel solar excluído com sucesso")

        # O ator verifica que o painel não está mais na consulta.
        self.assertIsNone(self._linha_da_consulta("PS-0001"))
        self.assertEqual(self._paineis_gravados(), [ps_0002])

    def test_a6_recusar_cadastro_com_campo_obrigatorio_vazio(self):
        """🟠 [A6] - RECUSAR CADASTRO COM CAMPO OBRIGATÓRIO VAZIO"""
        # O ator inicia o cadastro conforme o [FP]. Em tentativas distintas, deixa
        # vazio um dos campos obrigatórios e seleciona "Salvar".
        for campo in OBRIGATORIOS:
            with self.subTest(campo=campo):
                dados = self._gerar_dados_painel()
                del dados[campo]
                if campo == "marca":
                    # Sem Marca, a lista de Modelo fica vazia
                    del dados["modelo"]
                self._tentar_cadastrar(dados)

                # Em cada tentativa, o sistema não grava o painel e exibe um alerta
                # junto ao campo que ficou vazio. [RN1]
                self.assertEqual(self._erro_do_campo(campo), "Campo obrigatório.")
                self.assertEqual(self._paineis_gravados(), [])

        # O ator preenche o campo, seleciona "Salvar" e o painel é gravado com a
        # mensagem de sucesso. [RN6]
        self._preencher("cooperado", "Maria Souza")
        self._clicar("btn_salvar")
        self.assertEqual(
            self._find("mensagem").text,
            "Painel solar cadastrado com sucesso e vinculado ao Cooperado Maria Souza",
        )
        self.assertEqual(len(self._paineis_gravados()), 1)

    def test_a7_recusar_numero_de_serie_ou_potencia_invalidos(self):
        """🟠 [A7] - RECUSAR NÚMERO DE SÉRIE, POTÊNCIA OU VÍNCULOS INVÁLIDOS: Número de Série e Potência"""
        # O ator inicia o cadastro conforme o [FP]. Em tentativas distintas:
        # - informa o Número de Série com espaços antes e depois ("   PS-0006   ").
        #   O painel é gravado como "PS-0006", sem os espaços; [RN4]
        self._tentar_cadastrar({**self._gerar_dados_painel(), "numero_serie": "   PS-0006   "})
        self.assertEqual(self._paineis_gravados()[0]["numero_serie"], "PS-0006")

        # - informa um Número de Série com 100 caracteres. O painel é gravado.
        self._tentar_cadastrar({**self._gerar_dados_painel(), "numero_serie": "A" * 100})
        self.assertEqual(len(self._paineis_gravados()), 2)

        # - informa o Número de Série só com espaços. O cadastro é recusado; [RN4]
        # - com 101 caracteres, o cadastro é recusado; [RN4]
        # - informa um Número de Série que já está cadastrado. O cadastro é
        #   recusado; [RN4]
        # - informa a Potência de Pico 0, -10 ou vazia. O cadastro é recusado. [RN4]
        #
        # Em cada recusa, o sistema informa o motivo e o painel não é gravado.
        tentativas = (
            ("numero_serie", "     ", "Campo obrigatório."),
            ("numero_serie", "B" * 101, "O Número de Série deve ter até 100 caracteres."),
            ("numero_serie", "PS-0006", "Já existe um painel com este Número de Série."),
            ("potencia_pico", "0", "A Potência de Pico deve ser maior que zero."),
            ("potencia_pico", "-10", "A Potência de Pico deve ser maior que zero."),
            ("potencia_pico", "", "Campo obrigatório."),
        )
        for campo, valor, mensagem in tentativas:
            with self.subTest(campo=campo, valor=valor):
                self._tentar_cadastrar({**self._gerar_dados_painel(), campo: valor})
                self.assertEqual(self._erro_do_campo(campo), mensagem)
                self.assertEqual(len(self._paineis_gravados()), 2)

    def test_a7_modelo_acompanha_a_troca_de_marca(self):
        """🟠 [A7] - RECUSAR NÚMERO DE SÉRIE, POTÊNCIA OU VÍNCULOS INVÁLIDOS: Modelo de outra Marca"""
        # O ator seleciona a Marca SolarTech e depois troca para Alfa Solar. A
        # lista de Modelo passa a mostrar só AS-400. [RN2]
        self._acessar("novo")
        self._preencher("marca", "SolarTech")
        self._preencher("marca", "Alfa Solar")
        self.assertEqual(self._opcoes("modelo"), ["AS-400"])

    def test_a7_recusar_inversor_ou_fornecedor_inativados_antes_de_salvar(self):
        """🟠 [A7] - RECUSAR NÚMERO DE SÉRIE, POTÊNCIA OU VÍNCULOS INVÁLIDOS: Inversor ou Fornecedor inativos"""
        # Em tentativas distintas, o ator:
        # - seleciona o Inversor INV-001 e, antes de salvar, outro usuário inativa
        #   esse Inversor. O cadastro é recusado; [RN3]
        # - seleciona o Fornecedor Sol Ltda e, antes de salvar, outro usuário
        #   inativa esse Fornecedor. O cadastro é recusado. [RN3]
        tentativas = (
            ("inversor", "inversores", "codigo", "INV-001", "O inversor selecionado está inativo."),
            ("fornecedor", "fornecedores", "nome", "Fornecedor Sol Ltda", "O fornecedor selecionado está inativo."),
        )
        for campo, lista, chave, valor, mensagem in tentativas:
            with self.subTest(campo=campo):
                self.arquivo_cadastros.write_text(json.dumps(CADASTROS), encoding="utf-8")

                self._acessar("novo")
                self._preencher_formulario(self._gerar_dados_painel())
                self._inativar(lista, chave, valor)
                self._clicar("btn_salvar")

                # Em cada recusa, o sistema informa o motivo e o painel não é gravado.
                self.assertEqual(self._erro_do_campo(campo), mensagem)
                self.assertEqual(self._paineis_gravados(), [])

    def test_a8_recusar_datas_e_garantias_invalidas(self):
        """🟠 [A8] - RECUSAR DATAS E GARANTIAS INVÁLIDAS"""
        # O ator inicia o cadastro conforme o [FP]. Em tentativas distintas, ele
        # altera só o que está indicado:
        # - informa a Data de Compra sem a Garantia de Compra, ou o inverso;
        # - informa a Data de Instalação sem a Garantia de Instalação, ou o inverso;
        # - informa uma Data de Compra posterior à data atual;
        # - informa a Garantia de Compra ou a Garantia de Instalação negativa;
        # - informa a Data de Instalação anterior à Data de Compra;
        # - informa a Data de Entrada em Operação anterior à Data de Instalação.
        tentativas = (
            ("garantia_compra", {"garantia_compra": ""}),
            ("data_compra", {"data_compra": ""}),
            ("garantia_instalacao", {"garantia_instalacao": ""}),
            ("data_instalacao", {"data_instalacao": ""}),
            ("data_compra", {"data_compra": "2099-01-10", "data_instalacao": "2099-01-20",
                             "data_entrada_operacao": "2099-02-01"}),
            ("garantia_compra", {"garantia_compra": "-1"}),
            ("garantia_instalacao", {"garantia_instalacao": "-1"}),
            ("data_instalacao", {"data_instalacao": "2026-04-05"}),
            ("data_entrada_operacao", {"data_entrada_operacao": "2026-04-15"}),
        )
        for campo, alteracoes in tentativas:
            with self.subTest(campo=campo, alteracoes=alteracoes):
                self._tentar_cadastrar({**self._gerar_dados_painel(), **alteracoes})

                # Em cada tentativa, o sistema recusa e o painel não é gravado. [RN5]
                self.assertTrue(self._erro_do_campo(campo))
                self.assertEqual(self._paineis_gravados(), [])

        # O ator deixa vazios todos os dados complementares e o painel é gravado.
        # [RN5]
        complementares = dict.fromkeys(
            ["data_compra", "garantia_compra", "data_instalacao", "garantia_instalacao", "data_entrada_operacao"], ""
        )
        dados = {**self._gerar_dados_painel(), "numero_serie": "PS-0008", **complementares}
        self._tentar_cadastrar(dados)
        self.assertEqual(len(self._paineis_gravados()), 1)

        # Na edição de um painel, o ator informa uma Data de Compra posterior à
        # data atual. O sistema recusa a alteração e a Data de Compra anterior é
        # mantida. [RN5][RN10]
        self._gravar_paineis([self._painel(
            "PS-0009", "SolarTech", "ST-550", "INV-001", "Maria Souza",
            data_compra="2026-04-10", garantia_compra="12",
        )])
        self._acao_na_consulta("PS-0009", "Editar")
        self._preencher("data_compra", "2099-01-10")
        self._clicar("btn_salvar")
        self.assertEqual(self._erro_do_campo("data_compra"), "A Data de Compra não pode ser posterior à data atual.")
        self.assertEqual(self._paineis_gravados()[0]["data_compra"], "2026-04-10")

    def test_a9_recusar_exclusao_do_unico_painel_de_cooperado_ativo(self):
        """🟠 [A9] - RECUSAR EXCLUSÃO: Único painel de um Cooperado ativo."""
        ps_0021 = self._painel("PS-0021", "Alfa Solar", "AS-400", "INV-003", "João Lima")
        self._gravar_paineis([ps_0021])

        # O ator seleciona "Excluir" no único painel do cooperado ativo João Lima
        # e confirma.
        self._acao_na_consulta("PS-0021", "Excluir")
        self._clicar("btn_confirmar")

        # O sistema não exclui o painel, informa o motivo e o painel continua na
        # consulta. [RN13]
        mensagem = self._find("mensagem").text
        self.assertIn("Exclusão não permitida", mensagem)
        self.assertIn("João Lima", mensagem)
        self.assertIsNotNone(self._linha_da_consulta("PS-0021"))
        self.assertEqual(self._paineis_gravados(), [ps_0021])

    @skip("Pendente: definir quais registros contam como histórico do painel (dúvida 3).")
    def test_a9_recusar_exclusao_de_painel_com_historico(self):
        """🟠 [A9] - RECUSAR EXCLUSÃO: Painel com histórico."""
        # Pendente: o painel tem histórico registrado. O sistema recusa a
        # exclusão. [RN13]
        raise NotImplementedError("Falta definir o histórico do painel.")

    @skip("Pendente: o vínculo com serviços depende do módulo de serviços.")
    def test_a9_recusar_exclusao_de_painel_associado_a_servico(self):
        """🟠 [A9] - RECUSAR EXCLUSÃO: Painel associado a um serviço."""
        # Pendente: o painel está associado a um serviço. O sistema recusa a
        # exclusão. [RN13]
        raise NotImplementedError("Faltam os dados de serviços para preparar o teste.")

    @skip("Pendente: a aplicação não tem autenticação nem perfis de usuário.")
    def test_a9_recusar_exclusao_sem_perfil_exigido(self):
        """🟠 [A9] - RECUSAR EXCLUSÃO: Usuário sem o perfil Administrador ou Gerente."""
        # Pendente: o usuário não tem o perfil Administrador ou Gerente. O
        # sistema não permite a exclusão. [RN13]
        raise NotImplementedError("Falta o controle de acesso por perfil.")

    @skip("Pendente: definir como simular a falha durante a exclusão.")
    def test_a9_falha_durante_a_exclusao(self):
        """🟠 [A9] - RECUSAR EXCLUSÃO: Falha durante a exclusão."""
        # Pendente: ocorre uma falha durante a exclusão. O sistema exibe o
        # motivo, sem indicar que a exclusão foi concluída. [RN13]
        raise NotImplementedError("Falta o contrato para simular a falha.")


# 🟣 [RN1] CAMPOS OBRIGATÓRIOS
# ---------------------------------------------------------------

# Número de Série, Marca, Modelo, Potência de Pico, Eficiência, Data de
# Fabricação, Situação, Fornecedor, Inversor conectado e Cooperado são
# obrigatórios. Com algum deles vazio, o sistema não grava e exibe um alerta
# específico do campo. (CA #24482, #24483 e #24490)

# O CA #24482 diz que o Cooperado é opcional e a US #24495 exige o vínculo
# com o Cooperado. Seguimos a decisão do professor na Aula 06: Cooperado
# obrigatório. A divergência continua registrada nas dúvidas.

# 🟣 [RN2] MARCA E MODELO
# ---------------------------------------------------------------

# A Marca lista só fabricantes de painéis ativos, em ordem alfabética. O
# Modelo lista só os modelos da Marca selecionada. (CA #24484 e #24485)

# 🟣 [RN3] INVERSOR, USINA E VÍNCULOS ATIVOS
# ---------------------------------------------------------------

# A lista de Inversor traz só inversores ativos. O painel é conectado a um
# Inversor ativo e herda a Usina desse Inversor. O sistema recusa Inversor
# ou Fornecedor inativos. (CA #24488, #24491 e #35825)

# 🟣 [RN4] NÚMERO DE SÉRIE E POTÊNCIA
# ---------------------------------------------------------------

# O Número de Série admite até 100 caracteres, desconsidera os espaços no
# início e no fim, não pode ter só espaços e não pode repetir o de outro
# painel. A Potência de Pico não pode ser vazia, zero ou negativa.
# (CA #35822, #35823 e US #24495)

# 🟣 [RN5] DADOS COMPLEMENTARES, DATAS E GARANTIAS
# ---------------------------------------------------------------

# Os dados complementares são opcionais. Data de Compra e Garantia de
# Compra são preenchidas juntas ou ficam as duas vazias; o mesmo vale para
# Data de Instalação e Garantia de Instalação. A Data de Compra não pode ser
# posterior à data atual. As garantias não podem ser negativas. A Data de
# Instalação não pode ser anterior à Data de Compra, e a Data de Entrada em
# Operação não pode ser anterior à Data de Instalação nem à Data de Compra.
# A edição usa as mesmas regras. (CA #35821, #35824 e #35839)

# 🟣 [RN6] MENSAGEM DO CADASTRO
# ---------------------------------------------------------------

# Após gravar, o sistema exibe "Painel solar cadastrado com sucesso e
# vinculado ao Cooperado [Nome]". (CA #24489)

# 🟣 [RN7] COLUNAS E ORDENAÇÃO DA CONSULTA
# ---------------------------------------------------------------

# A consulta exibe Número de Série, Marca, Modelo, Inversor, Cooperado,
# Usina e Situação. A Usina é inferida pelo Inversor. A ordem padrão é
# decrescente de inclusão, e a lista pode ser ordenada pelas colunas.
# (CA #24499, #24500 e #24501)

# 🟣 [RN8] FILTROS E PAGINAÇÃO
# ---------------------------------------------------------------

# Filtros: Marca, Modelo, Cooperado, Usina, Fornecedor e Inversor. Filtros
# aplicados juntos se somam. Paginação de 10, 50, 100 ou Todos, com página
# atual, total de páginas, total de registros e quantidade por página,
# mantendo os filtros ao trocar de página. A consulta indica a ausência de
# resultados e a falha ao obter a lista. (CA #24502, #24503, #35828 e
# #35829)

# 🟣 [RN9] VISUALIZAÇÃO DO PAINEL
# ---------------------------------------------------------------

# A visualização apresenta os dados do painel e a aba Histórico de Ordens
# de Serviço. Abrir e fechar a visualização não altera o painel. Painel
# inexistente ou excluído gera aviso, sem dados de outro registro.
# (CA #35830, #35831, #35832 e #35833)

# 🟣 [RN10] EDIÇÃO
# ---------------------------------------------------------------

# O formulário vem com os dados atuais. O Número de Série é somente para
# leitura. Inversor e Cooperado podem ser alterados, com validação das
# novas associações. Após gravar, o sistema exibe "Dados do painel solar
# atualizados com sucesso" e os novos valores aparecem na consulta.
# (CA #24510, #24511, #24512, #24513 e #35834)

# 🟣 [RN11] SITUAÇÃO
# ---------------------------------------------------------------

# A situação do painel pode ser alterada entre Ativo e Inativo, preservando
# os demais dados. Antes de alterar, o sistema pede confirmação com o
# Número de Série. Cancelar mantém a situação anterior. (CA #35835 e #35836)

# 🟣 [RN12] EXCLUSÃO
# ---------------------------------------------------------------

# A exclusão exibe uma confirmação com os dados do Cooperado vinculado. A
# exclusão física só é permitida para registros "limpos". Ao concluir, o
# sistema exibe uma mensagem de sucesso. (CA #24520, #24522 e #24523)

# 🟣 [RN13] EXCLUSÃO RECUSADA
# ---------------------------------------------------------------

# A exclusão é restrita ao perfil Administrador/Gerente. Não há exclusão
# física se o painel tiver histórico ou for o único vinculado a um
# Cooperado ativo. Painel associado a um serviço não pode ser excluído. Se
# a exclusão for recusada ou falhar, o sistema exibe o motivo, sem indicar
# que foi concluída. (CA #24519, #24521, #35842 e #35844)


# DÚVIDAS PARA ESCLARECIMENTO
# ---------------------------------------------------------------

# 1. O CA #24482 diz que o Cooperado é opcional; a US #24495 exige o
#    vínculo. Seguimos a decisão da Aula 06 (obrigatório) até a resposta.
# 2. A US #24526 fala em inativação lógica ao excluir painel vinculado a
#    cooperado; os CAs #24521 e #24522 permitem a exclusão física de
#    registros "limpos". O [A5] segue os CAs.
# 3. Quais registros contam como "histórico" para os CAs #24521 e #24522?
# 4. O CA #24500 fala em "data de inclusão/fabricação". O cenário usa a
#    ordem de inclusão.
# 5. O CA #24503 não diz como os filtros atuam juntos. O cenário considera
#    que eles se somam.
# 6. Qual é a unidade das garantias de compra e de instalação (dias, meses
#    ou anos)?
# 7. O que acontece com o Modelo já escolhido quando a Marca é trocada?
