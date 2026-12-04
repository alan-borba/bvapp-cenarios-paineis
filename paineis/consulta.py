import math


def marcas_ativas(cadastros):
    return sorted(fabricante["nome"] for fabricante in cadastros["fabricantes"] if fabricante["ativo"])


def modelos_por_marca(cadastros):
    return {
        fabricante["nome"]: fabricante["modelos"]
        for fabricante in cadastros["fabricantes"]
        if fabricante["ativo"]
    }


def inversores_ativos(cadastros):
    return [inversor["codigo"] for inversor in cadastros["inversores"] if inversor["ativo"]]


def fornecedores_ativos(cadastros):
    return [fornecedor["nome"] for fornecedor in cadastros["fornecedores"] if fornecedor["ativo"]]


def cooperados(cadastros):
    return [cooperado["nome"] for cooperado in cadastros["cooperados"]]


def usina_do_inversor(cadastros, codigo):
    for inversor in cadastros["inversores"]:
        if inversor["codigo"] == codigo:
            return inversor["usina"]
    return ""

# Consulta de painéis [RN7][RN8]

FILTROS = ["marca", "modelo", "cooperado", "usina", "fornecedor", "inversor"]
COLUNAS = ["numero_serie", "marca", "modelo", "inversor", "cooperado", "usina", "situacao"]


def opcoes_de_filtro(cadastros):
    return {
        "marca": sorted(fabricante["nome"] for fabricante in cadastros["fabricantes"]),
        "modelo": sorted(modelo for fabricante in cadastros["fabricantes"] for modelo in fabricante["modelos"]),
        "cooperado": cooperados(cadastros),
        "usina": sorted({inversor["usina"] for inversor in cadastros["inversores"]}),
        "fornecedor": [fornecedor["nome"] for fornecedor in cadastros["fornecedores"]],
        "inversor": [inversor["codigo"] for inversor in cadastros["inversores"]],
    }


def filtrar(paineis, cadastros, filtros):
    # Os filtros preenchidos se somam: o painel precisa atender a todos.
    resultado = []
    for painel in paineis:
        atende = True
        for campo in FILTROS:
            valor = filtros.get(campo, "")
            if not valor:
                continue
            if campo == "usina":
                atual = usina_do_inversor(cadastros, painel["inversor"])
            else:
                atual = painel.get(campo, "")
            if atual != valor:
                atende = False
        if atende:
            resultado.append(painel)
    return resultado


def ordenar(paineis, coluna):
    if coluna in COLUNAS:
        return sorted(paineis, key=lambda painel: painel.get(coluna, ""))
    # Ordem padrão: o último painel incluído aparece primeiro.
    return list(reversed(paineis))


def paginar(paineis, pagina, por_pagina):
    total = len(paineis)
    if por_pagina == "Todos":
        tamanho = max(total, 1)
    else:
        tamanho = int(por_pagina)
    total_paginas = max(math.ceil(total / tamanho), 1)
    numero = min(max(pagina, 1), total_paginas)
    inicio = (numero - 1) * tamanho
    return {
        "itens": paineis[inicio:inicio + tamanho],
        "numero": numero,
        "total_paginas": total_paginas,
        "total_registros": total,
    }


def formatar_data(data):
    if not data:
        return ""
    ano, mes, dia = data.split("-")
    return f"{dia}/{mes}/{ano}"
