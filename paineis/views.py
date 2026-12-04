from django.contrib import messages
from django.shortcuts import redirect, render

from . import consulta, repositorio

CAMPOS = [
    "numero_serie", "marca", "modelo", "potencia_pico", "eficiencia",
    "data_fabricacao", "situacao", "fornecedor", "inversor", "cooperado",
    "data_compra", "garantia_compra", "data_instalacao", "garantia_instalacao",
    "data_entrada_operacao",
]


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
    paineis = []
    for painel in repositorio.listar():
        # [RN3] A Usina é herdada do Inversor conectado
        usina = consulta.usina_do_inversor(cadastros, painel["inversor"])
        paineis.append({**painel, "usina": usina})

    contexto = {"titulo": "Consulta de painéis solares", "paineis": paineis}
    return render(request, "paineis/lista.html", contexto)
