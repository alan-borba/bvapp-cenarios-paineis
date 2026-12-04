from urllib.parse import urlencode

from django.contrib import messages
from django.shortcuts import redirect, render

from . import consulta, repositorio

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


def pagina_inclusao_painel(request):
    cadastros = repositorio.ler_cadastros()

    if request.method == "POST":
        painel = {campo: request.POST.get(campo, "") for campo in CAMPOS}
        repositorio.criar(painel)
        messages.success(
            request,
            f"Painel solar cadastrado com sucesso e vinculado ao Cooperado {painel['cooperado']}",
        )
        return redirect("/paineis/novo/")

    contexto = {
        "titulo": "Inclusão de painel solar",
        "marcas": consulta.marcas_ativas(cadastros),
        "modelos": consulta.modelos_por_marca(cadastros),
        "situacoes": ["Ativo", "Inativo"],
        "fornecedores": consulta.fornecedores_ativos(cadastros),
        "inversores": consulta.inversores_ativos(cadastros),
        "cooperados": consulta.cooperados(cadastros),
    }
    return render(request, "paineis/formulario.html", contexto)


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

    paineis = []
    for painel in consulta.filtrar(repositorio.listar(), cadastros, valores):
        # [RN3] A Usina é herdada do Inversor conectado
        usina = consulta.usina_do_inversor(cadastros, painel["inversor"])
        paineis.append({**painel, "usina": usina})
    paineis = consulta.ordenar(paineis, ordem)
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


def detalhe_painel(request, numero_serie):
    painel = repositorio.obter(numero_serie)
    if painel is None:
        # [RN9] Painel inexistente ou excluído: aviso, sem dados de outro registro
        contexto = {"titulo": "Visualização de painel solar", "erro": "Painel solar não encontrado."}
        return render(request, "paineis/erro.html", contexto, status=404)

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
