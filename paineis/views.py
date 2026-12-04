import json

from django.contrib import messages
from django.http import HttpResponse
from django.middleware.csrf import get_token
from django.shortcuts import redirect
from django.utils.html import escape

from . import consulta, repositorio

CAMPOS = [
    "numero_serie", "marca", "modelo", "potencia_pico", "eficiencia",
    "data_fabricacao", "situacao", "fornecedor", "inversor", "cooperado",
    "data_compra", "garantia_compra", "data_instalacao", "garantia_instalacao",
    "data_entrada_operacao",
]


def _pagina(request, titulo, conteudo):
    # Neste primeiro passo, o HTML fica direto na resposta.
    # Na refatoração, ele vai para os templates em paineis/templates/paineis/.
    avisos = "".join(
        f'<p class="mensagem">{escape(mensagem)}</p>' for mensagem in messages.get_messages(request)
    )
    return HttpResponse(f"""<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="utf-8">
    <title>{titulo}</title>
  </head>
  <body>
    <nav><a href="/paineis/novo/">Novo</a> | <a href="/paineis/">Consultar</a></nav>
    <h1>{titulo}</h1>
    {avisos}
    {conteudo}
  </body>
</html>""")


def _select(campo, rotulo, opcoes):
    itens = '<option value="">Selecione</option>' + "".join(
        f'<option value="{escape(opcao)}">{escape(opcao)}</option>' for opcao in opcoes
    )
    return f'<p><label for="{campo}">{rotulo}</label><select id="{campo}" name="{campo}">{itens}</select></p>'


def _input(campo, rotulo, tipo):
    return f'<p><label for="{campo}">{rotulo}</label><input type="{tipo}" id="{campo}" name="{campo}" step="any"></p>'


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

    formulario = f"""
    <form method="post">
      <input type="hidden" name="csrfmiddlewaretoken" value="{get_token(request)}">
      {_input("numero_serie", "Número de Série *", "text")}
      {_select("marca", "Marca *", consulta.marcas_ativas(cadastros))}
      {_select("modelo", "Modelo *", [])}
      {_input("potencia_pico", "Potência de Pico (Wp) *", "number")}
      {_input("eficiencia", "Eficiência (%) *", "number")}
      {_input("data_fabricacao", "Data de Fabricação *", "date")}
      {_select("situacao", "Situação *", ["Ativo", "Inativo"])}
      {_select("fornecedor", "Fornecedor *", consulta.fornecedores_ativos(cadastros))}
      {_select("inversor", "Inversor conectado *", consulta.inversores_ativos(cadastros))}
      {_select("cooperado", "Cooperado *", consulta.cooperados(cadastros))}
      {_input("data_compra", "Data de Compra", "date")}
      {_input("garantia_compra", "Garantia de Compra", "number")}
      {_input("data_instalacao", "Data de Instalação", "date")}
      {_input("garantia_instalacao", "Garantia de Instalação", "number")}
      {_input("data_entrada_operacao", "Data de Entrada em Operação", "date")}
      <button type="submit">Salvar</button>
    </form>
    <script>
      const modelos = {json.dumps(consulta.modelos_por_marca(cadastros))};
      const marca = document.getElementById("marca");
      const modelo = document.getElementById("modelo");
      marca.addEventListener("change", function () {{
        modelo.innerHTML = '<option value="">Selecione</option>';
        (modelos[marca.value] || []).forEach(function (nome) {{
          modelo.add(new Option(nome, nome));
        }});
      }});
    </script>"""
    return _pagina(request, "Inclusão de painel solar", formulario)


def consulta_paineis(request):
    cadastros = repositorio.ler_cadastros()
    linhas = ""
    for painel in repositorio.listar():
        usina = consulta.usina_do_inversor(cadastros, painel["inversor"])
        colunas = [
            painel["numero_serie"], painel["marca"], painel["modelo"], painel["inversor"],
            painel["cooperado"], usina, painel["situacao"],
        ]
        linhas += "<tr>" + "".join(f"<td>{escape(valor)}</td>" for valor in colunas) + "</tr>"

    tabela = f"""
    <table id="lista-paineis">
      <tr>
        <th>Número de Série</th><th>Marca</th><th>Modelo</th><th>Inversor</th>
        <th>Cooperado</th><th>Usina</th><th>Situação</th>
      </tr>
      {linhas}
    </table>"""
    return _pagina(request, "Consulta de painéis solares", tabela)
