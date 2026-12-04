import csv
import io

from .consulta import formatar_data

# [RN2] Colunas do arquivo, na ordem do CA #35846
COLUNAS = [
    ("Número de Série", "numero_serie"),
    ("Potência", "potencia_pico"),
    ("Modelo", "modelo"),
    ("Fabricante", "marca"),
    ("Fornecedor", "fornecedor"),
    ("Usina", "usina"),
    ("Inversor", "inversor"),
    ("Posse", "cooperado"),
    ("Situação", "situacao"),
    ("Garantia de Compra", "garantia_compra"),
    ("Garantia de Instalação", "garantia_instalacao"),
    ("Data de Instalação", "data_instalacao"),
    ("Data de Entrada em Operação", "data_entrada_operacao"),
]

DATAS = ["data_instalacao", "data_entrada_operacao"]


def gerar_csv(paineis):
    # Separador ponto e vírgula, que o Excel em português abre em colunas
    arquivo = io.StringIO()
    escritor = csv.writer(arquivo, delimiter=";")
    escritor.writerow([titulo for titulo, _ in COLUNAS])
    for painel in paineis:
        linha = []
        for _, campo in COLUNAS:
            valor = painel.get(campo, "")
            if campo in DATAS:
                valor = formatar_data(valor)
            linha.append(valor)
        escritor.writerow(linha)
    return arquivo.getvalue()
