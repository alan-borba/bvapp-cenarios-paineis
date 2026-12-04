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


def com_usina(paineis, cadastros):
    # [RN3] A Usina é herdada do Inversor conectado
    return [{**painel, "usina": usina_do_inversor(cadastros, painel["inversor"])} for painel in paineis]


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


def _valor_para_filtro(painel, campo, cadastros):
    if campo == "usina":
        return usina_do_inversor(cadastros, painel["inversor"])
    return painel.get(campo, "")


def filtrar(paineis, cadastros, filtros):
    # Os filtros preenchidos se somam: o painel precisa atender a todos.
    preenchidos = {campo: filtros[campo] for campo in FILTROS if filtros.get(campo)}
    return [
        painel
        for painel in paineis
        if all(_valor_para_filtro(painel, campo, cadastros) == valor for campo, valor in preenchidos.items())
    ]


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


def nova_situacao(situacao):
    # [RN11] A situação alterna entre Ativo e Inativo
    return "Inativo" if situacao == "Ativo" else "Ativo"


def motivo_para_nao_excluir(painel, paineis, cadastros):
    # [RN13] Não há exclusão física do único painel de um Cooperado ativo
    cooperado = painel["cooperado"]
    ativo = any(c["nome"] == cooperado and c["ativo"] for c in cadastros["cooperados"])
    quantidade = len([p for p in paineis if p["cooperado"] == cooperado])
    if ativo and quantidade == 1:
        return (
            f"Exclusão não permitida: o painel {painel['numero_serie']} é o único "
            f"vinculado ao Cooperado ativo {cooperado}."
        )
    return ""
