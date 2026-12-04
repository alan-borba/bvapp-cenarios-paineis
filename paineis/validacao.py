from datetime import date

# [RN1] Campos obrigatórios
OBRIGATORIOS = [
    "numero_serie", "marca", "modelo", "potencia_pico", "eficiencia",
    "data_fabricacao", "situacao", "fornecedor", "inversor", "cooperado",
]


def normalizar(dados):
    # [RN4] Espaços no início e no fim não contam
    return {campo: valor.strip() for campo, valor in dados.items()}


def _numero(valor):
    try:
        return float(valor)
    except ValueError:
        return None


def validar_obrigatorios(dados):
    erros = {}
    for campo in OBRIGATORIOS:
        if not dados.get(campo, ""):
            erros[campo] = "Campo obrigatório."
    return erros


def validar_numero_serie(numero_serie, paineis, edicao=False):
    # [RN4] Até 100 caracteres e sem repetir o de outro painel
    if len(numero_serie) > 100:
        return "O Número de Série deve ter até 100 caracteres."
    if not edicao and any(painel["numero_serie"] == numero_serie for painel in paineis):
        return "Já existe um painel com este Número de Série."
    return ""


def validar_potencia(potencia):
    # [RN4] A Potência de Pico não pode ser zero nem negativa
    numero = _numero(potencia)
    if numero is None or numero <= 0:
        return "A Potência de Pico deve ser maior que zero."
    return ""


def _buscar(lista, chave, valor):
    # Procura o cadastro pelo nome ou código; None se não existir
    for item in lista:
        if item[chave] == valor:
            return item
    return None


def validar_vinculos(dados, cadastros):
    # [RN2][RN3] Marca e Modelo, Fornecedor e Inversor ativos
    erros = {}
    fabricante = _buscar(cadastros["fabricantes"], "nome", dados["marca"])
    if fabricante is None or not fabricante["ativo"]:
        erros["marca"] = "Selecione uma marca ativa."
    elif dados["modelo"] not in fabricante["modelos"]:
        erros["modelo"] = "Selecione um modelo da marca escolhida."

    fornecedor = _buscar(cadastros["fornecedores"], "nome", dados["fornecedor"])
    if fornecedor is None or not fornecedor["ativo"]:
        erros["fornecedor"] = "O fornecedor selecionado está inativo."

    inversor = _buscar(cadastros["inversores"], "codigo", dados["inversor"])
    if inversor is None or not inversor["ativo"]:
        erros["inversor"] = "O inversor selecionado está inativo."

    if _buscar(cadastros["cooperados"], "nome", dados["cooperado"]) is None:
        erros["cooperado"] = "Selecione um cooperado cadastrado."
    return erros


def validar_datas(dados, hoje=None):
    # [RN5] Dados complementares, datas e garantias
    hoje = hoje or date.today().isoformat()
    erros = {}
    compra = dados.get("data_compra", "")
    garantia_compra = dados.get("garantia_compra", "")
    instalacao = dados.get("data_instalacao", "")
    garantia_instalacao = dados.get("garantia_instalacao", "")
    entrada = dados.get("data_entrada_operacao", "")

    if compra and not garantia_compra:
        erros["garantia_compra"] = "Informe a Garantia de Compra junto com a Data de Compra."
    if garantia_compra and not compra:
        erros["data_compra"] = "Informe a Data de Compra junto com a Garantia de Compra."
    if instalacao and not garantia_instalacao:
        erros["garantia_instalacao"] = "Informe a Garantia de Instalação junto com a Data de Instalação."
    if garantia_instalacao and not instalacao:
        erros["data_instalacao"] = "Informe a Data de Instalação junto com a Garantia de Instalação."

    if compra and compra > hoje:
        erros["data_compra"] = "A Data de Compra não pode ser posterior à data atual."
    for campo in ("garantia_compra", "garantia_instalacao"):
        numero = _numero(dados.get(campo, "")) if dados.get(campo, "") else 0
        if numero is None or numero < 0:
            erros[campo] = "A garantia não pode ser negativa."

    if instalacao and compra and instalacao < compra:
        erros["data_instalacao"] = "A Data de Instalação não pode ser anterior à Data de Compra."
    if entrada and instalacao and entrada < instalacao:
        erros["data_entrada_operacao"] = "A Data de Entrada em Operação não pode ser anterior à Data de Instalação."
    elif entrada and compra and entrada < compra:
        erros["data_entrada_operacao"] = "A Data de Entrada em Operação não pode ser anterior à Data de Compra."
    return erros


def validar_painel(dados, cadastros, paineis, edicao=False, hoje=None):
    erros = validar_obrigatorios(dados)

    if "numero_serie" not in erros:
        mensagem = validar_numero_serie(dados["numero_serie"], paineis, edicao)
        if mensagem:
            erros["numero_serie"] = mensagem
    if "potencia_pico" not in erros:
        mensagem = validar_potencia(dados["potencia_pico"])
        if mensagem:
            erros["potencia_pico"] = mensagem

    for campo, mensagem in validar_vinculos(dados, cadastros).items():
        erros.setdefault(campo, mensagem)
    for campo, mensagem in validar_datas(dados, hoje).items():
        erros.setdefault(campo, mensagem)
    return erros
