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
