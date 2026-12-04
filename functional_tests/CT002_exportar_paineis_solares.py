'''
CT002 - Exportar painéis solares

Objetivo: Permitir que o usuário exporte em arquivo a lista de painéis
solares da consulta, respeitando os filtros aplicados.

Requisitos:
- Feature #35845 - Exportação de painéis solares (US #35853, CA #35846)
- Feature #24260 - Consulta de painéis solares (US #24507, CA #24504)

Ator:
- Usuário do BVapp com acesso à gestão de painéis solares

Pré-condições:
- Estão cadastrados 15 painéis, de PS-0101 a PS-0115. De PS-0101 a PS-0112:
  Marca SolarTech, Inversor INV-001 (Usina Alfa), cooperada Maria Souza.
  De PS-0113 a PS-0115: Marca Alfa Solar, Inversor INV-003 (Usina Beta),
  cooperado João Lima.

Autor:
- Alan Borba
'''

# 🟢 [FP] - FLUXO PRINCIPAL: EXPORTAR A LISTA EM CSV
# ---------------------------------------------------------------

# O ator acessa a consulta de painéis solares e escolhe 10 por página.

# O ator seleciona "Exportar CSV".

# O sistema inicia o download do arquivo CSV. [RN1]

# O ator abre o arquivo e verifica que a primeira linha traz as colunas
# Número de Série, Potência, Modelo, Fabricante, Fornecedor, Usina,
# Inversor, Posse, Situação, Garantia de Compra, Garantia de Instalação,
# Data de Instalação e Data de Entrada em Operação. [RN2]

# O ator verifica que o arquivo traz os 15 painéis, e não só os 10 da
# página exibida. [RN3]

# O ator verifica que os valores de cada linha correspondem aos do painel
# cadastrado. [RN2]


# 🟠 [A1] - EXPORTAR COM FILTROS
# ---------------------------------------------------------------

# O ator aplica o filtro Usina = Usina Beta na consulta.

# O ator seleciona "Exportar CSV".

# O arquivo traz só os painéis que atendem ao filtro: PS-0113, PS-0114 e
# PS-0115. [RN4]


# 🟠 [A2] - EXPORTAR EM PDF OU EXCEL
# ---------------------------------------------------------------

# Pendente: o ator escolhe o formato PDF ou Excel e o sistema entrega o
# arquivo no formato escolhido. [RN1]


# 🟠 [A3] - EXPORTAR UM PAINEL
# ---------------------------------------------------------------

# Pendente: o ator escolhe um painel e solicita a exportação individual. O
# sistema entrega um PDF só com o cadastro escolhido. Se o painel não
# existir ou estiver excluído, o sistema informa a indisponibilidade. [RN1]


# 🟠 [A4] - EXPORTAÇÃO RECUSADA, EM ANDAMENTO OU COM FALHA
# ---------------------------------------------------------------

# Pendente: sem autorização para consultar a listagem, a exportação é
# recusada. Durante a preparação, o botão fica indisponível e o sistema
# indica que o arquivo está sendo preparado. Se o arquivo não puder ser
# gerado, o sistema informa a falha. [RN5]


# 🟣 [RN1] FORMATOS
# ---------------------------------------------------------------

# A exportação da lista oferece PDF e Excel; o CSV é uma opção adicional e
# não substitui o Excel. A exportação de um painel é em PDF. O arquivo
# entregue corresponde ao formato pedido. O aceite do PDF e do Excel está
# bloqueado no próprio CA até definirem o conteúdo mínimo de cada formato.
# (CA #35846 e #24504)

# 🟣 [RN2] DADOS DO ARQUIVO
# ---------------------------------------------------------------

# O CSV apresenta Número de Série, Potência, Modelo, Fabricante, Fornecedor,
# Usina, Inversor, Posse, Situação, Garantia de Compra, Garantia de
# Instalação, Data de Instalação e Data de Entrada em Operação, com os
# valores dos painéis selecionados. (CA #35846)

# 🟣 [RN3] RESULTADO COMPLETO DA CONSULTA
# ---------------------------------------------------------------

# A exportação abrange todos os registros que atendem à consulta, sem se
# limitar à página exibida. (CA #35846)

# 🟣 [RN4] FILTROS DA EXPORTAÇÃO
# ---------------------------------------------------------------

# O conjunto exportado respeita os filtros da consulta. Registros que não
# atendem aos filtros não entram no arquivo. (CA #35846 e #24504)

# 🟣 [RN5] AUTORIZAÇÃO, ANDAMENTO E FALHA
# ---------------------------------------------------------------

# Exportar exige autorização para consultar a listagem. Durante a
# preparação, a ação fica indisponível e o usuário é avisado. Se não for
# possível gerar o arquivo, o sistema informa a falha sem entregar o erro
# como relatório. (CA #35846)


# DÚVIDAS PARA ESCLARECIMENTO
# ---------------------------------------------------------------

# 1. Consulta sem resultados: o arquivo traz só o cabeçalho, uma mensagem,
#    ou a exportação é bloqueada?
# 2. O arquivo deve manter a ordenação escolhida na tela?
# 3. Qual é a unidade da Potência no arquivo?
