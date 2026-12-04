from urllib.parse import urlencode

from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import redirect, render

from . import consulta, exportacao, repositorio, validacao

CAMPOS = [
    "numero_serie", "marca", "modelo", "potencia_pico", "eficiencia",
    "data_fabricacao", "situacao", "fornecedor", "inversor", "cooperado",
    "data_compra", "garantia_compra", "data_instalacao", "garantia_instalacao",
    "data_entrada_operacao",
]

OPCOES_POR_PAGINA = ["10", "50", "100", "Todos"]

ROTULOS = {
    "numero_serie": "Número de Série",
    "marca": "Marca",
    "modelo": "Modelo",
    "inversor": "Inversor",
    "cooperado": "Cooperado",
    "usina": "Usina",
    "situacao": "Situação",
    "fornecedor": "Fornecedor",
}


def _formulario(request, titulo, cadastros, painel=None, edicao=False, erros=None):
    # Inclusão e edição usam o mesmo formulário
    contexto = {
        "titulo": titulo,
        "edicao": edicao,
        "painel": painel or {},
        "erros": erros or {},
        "marcas": consulta.marcas_ativas(cadastros),
        "modelos": consulta.modelos_por_marca(cadastros),
        "situacoes": ["Ativo", "Inativo"],
        "fornecedores": consulta.fornecedores_ativos(cadastros),
        "inversores": consulta.inversores_ativos(cadastros),
        "cooperados": consulta.cooperados(cadastros),
    }
    return render(request, "paineis/formulario.html", contexto)


def _dados_do_formulario(request):
    # [RN4] Valores enviados, sem os espaços no início e no fim
    return validacao.normalizar({campo: request.POST.get(campo, "") for campo in CAMPOS})


def _nao_encontrado(request, titulo):
    # [RN9] Painel inexistente ou excluído: aviso, sem dados de outro registro
    contexto = {"titulo": titulo, "erro": "Painel solar não encontrado."}
    return render(request, "paineis/erro.html", contexto, status=404)


def pagina_inclusao_painel(request):
    cadastros = repositorio.ler_cadastros()

    if request.method == "POST":
        painel = _dados_do_formulario(request)
        erros = validacao.validar_painel(painel, cadastros, repositorio.listar())
        if erros:
            # O formulário volta com os dados informados e o alerta de cada campo
            return _formulario(request, "Inclusão de painel solar", cadastros, painel, erros=erros)
        repositorio.criar(painel)
        messages.success(
            request,
            f"Painel solar cadastrado com sucesso e vinculado ao Cooperado {painel['cooperado']}",
        )
        return redirect("/paineis/novo/")

    return _formulario(request, "Inclusão de painel solar", cadastros)


def consulta_paineis(request):
    cadastros = repositorio.ler_cadastros()
    valores = {campo: request.GET.get(campo, "") for campo in consulta.FILTROS}
    ordem = request.GET.get("ordem", "")
    por_pagina = request.GET.get("por_pagina", "10")
    if por_pagina not in OPCOES_POR_PAGINA:
        por_pagina = "10"
    try:
        numero_pagina = int(request.GET.get("pagina", "1"))
    except ValueError:
        numero_pagina = 1

    paineis = consulta.filtrar(repositorio.listar(), cadastros, valores)
    paineis = consulta.ordenar(consulta.com_usina(paineis, cadastros), ordem)
    pagina = consulta.paginar(paineis, numero_pagina, por_pagina)

    opcoes = consulta.opcoes_de_filtro(cadastros)
    filtros = [
        {"campo": campo, "rotulo": ROTULOS[campo], "opcoes": opcoes[campo], "valor": valores[campo]}
        for campo in consulta.FILTROS
    ]
    # Os links de página e de ordenação mantêm os filtros aplicados [RN8]
    contexto = {
        "titulo": "Consulta de painéis solares",
        "pagina": pagina,
        "filtros": filtros,
        "ordem": ordem,
        "por_pagina": por_pagina,
        "opcoes_por_pagina": OPCOES_POR_PAGINA,
        "colunas": [(coluna, ROTULOS[coluna]) for coluna in consulta.COLUNAS],
        "parametros": urlencode({**valores, "ordem": ordem, "por_pagina": por_pagina}),
        "parametros_sem_ordem": urlencode({**valores, "por_pagina": por_pagina}),
    }
    return render(request, "paineis/lista.html", contexto)


def exportar_paineis(request):
    # [RN3][RN4] Todos os painéis que atendem aos filtros, sem a paginação
    cadastros = repositorio.ler_cadastros()
    valores = {campo: request.GET.get(campo, "") for campo in consulta.FILTROS}
    paineis = consulta.filtrar(repositorio.listar(), cadastros, valores)
    paineis = consulta.ordenar(consulta.com_usina(paineis, cadastros), request.GET.get("ordem", ""))

    # O BOM no início faz o Excel reconhecer os acentos
    resposta = HttpResponse("\ufeff" + exportacao.gerar_csv(paineis), content_type="text/csv; charset=utf-8")
    resposta["Content-Disposition"] = 'attachment; filename="paineis-solares.csv"'
    return resposta


def detalhe_painel(request, numero_serie):
    painel = repositorio.obter(numero_serie)
    if painel is None:
        return _nao_encontrado(request, "Visualização de painel solar")

    cadastros = repositorio.ler_cadastros()
    dados = [
        ("Número de Série", painel["numero_serie"]),
        ("Potência", f"{painel['potencia_pico']} Wp"),
        ("Modelo", painel["modelo"]),
        ("Fabricante", painel["marca"]),
        ("Fornecedor", painel["fornecedor"]),
        ("Usina", consulta.usina_do_inversor(cadastros, painel["inversor"])),
        ("Situação", painel["situacao"]),
        ("Cooperado", painel["cooperado"]),
        ("Data de Compra", consulta.formatar_data(painel["data_compra"])),
        ("Garantia de Compra", painel["garantia_compra"]),
        ("Data de Instalação", consulta.formatar_data(painel["data_instalacao"])),
        ("Garantia de Instalação", painel["garantia_instalacao"]),
        ("Data de Entrada em Operação", consulta.formatar_data(painel["data_entrada_operacao"])),
    ]
    contexto = {"titulo": f"Painel solar {painel['numero_serie']}", "dados": dados}
    return render(request, "paineis/detalhe.html", contexto)


def edicao_painel(request, numero_serie):
    painel = repositorio.obter(numero_serie)
    if painel is None:
        return _nao_encontrado(request, "Edição de painel solar")

    cadastros = repositorio.ler_cadastros()

    if request.method == "POST":
        dados = _dados_do_formulario(request)
        dados["numero_serie"] = numero_serie
        erros = validacao.validar_painel(dados, cadastros, repositorio.listar(), edicao=True)
        if erros:
            # [RN10] A alteração é recusada e os dados gravados continuam os mesmos
            return _formulario(request, "Edição de painel solar", cadastros, dados, edicao=True, erros=erros)
        repositorio.atualizar(numero_serie, dados)
        messages.success(request, "Dados do painel solar atualizados com sucesso")
        return redirect("/paineis/")

    return _formulario(request, "Edição de painel solar", cadastros, painel, edicao=True)


def situacao_painel(request, numero_serie):
    painel = repositorio.obter(numero_serie)
    if painel is None:
        return _nao_encontrado(request, "Situação do painel solar")

    nova = consulta.nova_situacao(painel["situacao"])

    if request.method == "POST":
        repositorio.atualizar(numero_serie, {**painel, "situacao": nova})
        messages.success(request, f"Situação do painel {numero_serie} alterada para {nova}")
        return redirect("/paineis/")

    # [RN11] A confirmação identifica o painel pelo Número de Série
    contexto = {
        "titulo": "Situação do painel solar",
        "pergunta": f"Deseja alterar a situação do painel {numero_serie} de {painel['situacao']} para {nova}?",
    }
    return render(request, "paineis/confirmar.html", contexto)


def exclusao_painel(request, numero_serie):
    painel = repositorio.obter(numero_serie)
    if painel is None:
        return _nao_encontrado(request, "Exclusão de painel solar")

    if request.method == "POST":
        cadastros = repositorio.ler_cadastros()
        motivo = consulta.motivo_para_nao_excluir(painel, repositorio.listar(), cadastros)
        if motivo:
            messages.error(request, motivo)
        else:
            repositorio.excluir(numero_serie)
            messages.success(request, "Painel solar excluído com sucesso")
        return redirect("/paineis/")

    # [RN12] A confirmação mostra o Cooperado vinculado
    contexto = {
        "titulo": "Exclusão de painel solar",
        "pergunta": f"Deseja excluir o painel {numero_serie}?",
        "detalhe": f"Cooperado vinculado: {painel['cooperado']}",
    }
    return render(request, "paineis/confirmar.html", contexto)
