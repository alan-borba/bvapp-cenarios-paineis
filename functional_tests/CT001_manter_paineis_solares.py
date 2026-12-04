'''
CT001 - Manter painéis solares

Objetivo: Permitir que o usuário cadastre, consulte, visualize, altere,
inative, reative e exclua painéis solares, com as validações previstas
nos requisitos.

Requisitos:
- Feature #24258 - Inclusão de novos painéis solares (US #24495)
- Feature #24260 - Consulta de painéis solares (US #24506, #24507 e #25894)
- Feature #24261 - Atualização de painéis solares (US #24516 e #29053)
- Feature #24262 - Exclusão de painéis solares (US #24526)

Ator:
- Usuário do BVapp com acesso à gestão de painéis solares

Pré-condições:
- Fabricantes ativos: Alfa Solar (modelo AS-400), Brisa Painéis (BP-300)
  e SolarTech (ST-550 e ST-600). Fabricante inativo: Velha Energia (VE-100).
- Fornecedor ativo: Fornecedor Sol Ltda.
- Inversores ativos: INV-001 (Usina Alfa), INV-003 (Usina Beta) e
  INV-005 (Usina Gama). Inversor inativo: INV-009 (Usina Alfa).
- Cooperados ativos: Maria Souza e João Lima.

Autor:
- Alan Borba
'''

# 🟢 [FP] - FLUXO PRINCIPAL: CADASTRAR PAINEL SOLAR
# ---------------------------------------------------------------

# O ator acessa a página de inclusão de painel solar. Ele verifica que o
# título da página é "Inclusão de painel solar" e que existem os campos,
# com * nos obrigatórios: [RN1]
# - Número de Série*
# - Marca*
# - Modelo*
# - Potência de Pico (Wp)*
# - Eficiência (%)*
# - Data de Fabricação*
# - Situação*
# - Fornecedor*
# - Inversor conectado*
# - Cooperado*
# - Data de Compra, Garantia de Compra, Data de Instalação, Garantia de
#   Instalação e Data de Entrada em Operação (dados complementares) [RN5]
# - Botão "Salvar"

# O ator abre a lista de Marca e verifica que ela traz só os fabricantes
# ativos, em ordem alfabética: Alfa Solar, Brisa Painéis e SolarTech. [RN2]

# O ator seleciona a Marca SolarTech. A lista de Modelo passa a mostrar só
# ST-550 e ST-600, e ele seleciona ST-550. [RN2]

# O ator abre a lista de Inversor conectado e verifica que ela traz só os
# inversores ativos: INV-001, INV-003 e INV-005. [RN3]

# O ator preenche os demais campos com os dados do painel, seleciona o
# Inversor INV-001 e a cooperada Maria Souza, e informa os dados
# complementares de compra, instalação e entrada em operação. [A6][A8]

# Ao concluir, ele seleciona "Salvar". [A6][A7][A8]

# O sistema verifica os dados [RN1][RN3][RN4][RN5], grava o painel e exibe
# a página de inclusão novamente com a mensagem "Painel solar cadastrado
# com sucesso e vinculado ao Cooperado Maria Souza". [RN6]

# O ator seleciona "Consultar" no menu.

# O sistema exibe a consulta de painéis solares. O ator verifica que o
# painel cadastrado está na lista, com a Usina Alfa herdada do Inversor
# INV-001. [RN3]


# 🟠 [A1] - CONSULTAR, FILTRAR, ORDENAR E PAGINAR
# ---------------------------------------------------------------

# Estão cadastrados 15 painéis, de PS-0101 a PS-0115. De PS-0101 a PS-0112:
# Marca SolarTech, Inversor INV-001 (Usina Alfa), cooperada Maria Souza.
# De PS-0113 a PS-0115: Marca Alfa Solar, Inversor INV-003 (Usina Beta),
# cooperado João Lima.

# O ator acessa a consulta de painéis solares.

# O sistema exibe a lista com as colunas Número de Série, Marca, Modelo,
# Inversor, Cooperado, Usina e Situação. A lista vem em ordem decrescente
# de inclusão: o último painel cadastrado aparece primeiro. [RN7]

# O ator escolhe 10 por página. O sistema exibe 10 painéis e informa a
# página 1 de 2, o total de 15 registros e 10 por página. [RN8]

# O ator vai para a página 2 e o sistema exibe os 5 painéis restantes.

# O ator escolhe "Todos" e o sistema exibe os 15 painéis em uma página. [RN8]

# O ator seleciona a coluna Número de Série e o sistema reordena a lista
# pelo Número de Série. [RN7]

# O ator aplica o filtro Usina = Usina Beta. O sistema exibe só os painéis
# dos inversores dessa Usina: PS-0113, PS-0114 e PS-0115. [RN8]

# O ator troca o filtro para Usina = Usina Alfa, com 10 por página, e vai
# para a página 2. O sistema exibe 2 painéis da Usina Alfa e mantém o
# filtro aplicado. [RN8]

# O ator aplica Marca = SolarTech e Cooperado = João Lima. Nenhum painel
# atende aos dois filtros e o sistema indica que não há resultados. [RN8]

# O ator aplica Inversor = INV-005. O sistema indica que não há
# resultados. [RN8]

# Pendente: o ator acessa a consulta com o serviço da lista indisponível. O
# sistema indica a falha, sem apresentá-la como lista vazia. [RN8]


# 🟠 [A2] - VISUALIZAR PAINEL
# ---------------------------------------------------------------

# O ator executa [A1] e seleciona a opção "Ver" do painel.

# O sistema apresenta Número de Série, Potência, Modelo, Fabricante,
# Fornecedor, Usina, Situação, Cooperado, Data de Compra, Garantia de
# Compra, Data de Instalação, Garantia de Instalação e Data de Entrada em
# Operação. [RN9]

# O ator volta para a consulta, abre o mesmo painel de novo e verifica que
# os dados continuam iguais. [RN9]

# Com a lista já aberta, outro usuário exclui um painel. O ator seleciona
# esse painel e o sistema informa que ele não foi encontrado, sem mostrar
# dados de outro painel. [RN9]

# Pendente: o ator abre a aba Histórico de Ordens de Serviço e o sistema
# apresenta as ordens de serviço do painel. [RN9]


# 🟠 [A3] - EDITAR PAINEL
# ---------------------------------------------------------------

# O ator executa [A1] e seleciona a opção "Editar" do painel.

# O sistema exibe o formulário preenchido com os dados atuais, incluindo
# Fornecedor e Cooperado. O Número de Série aparece somente para leitura.
# [RN10]

# O ator troca o Inversor de INV-001 para INV-003 e o Cooperado para João
# Lima, e seleciona "Salvar".

# O sistema verifica os dados [RN1][RN3][RN4][RN5], grava a alteração e
# exibe a mensagem "Dados do painel solar atualizados com sucesso". [RN10]

# O ator verifica na consulta que o painel aparece com o Inversor INV-003,
# a Usina Beta e o Cooperado João Lima. [RN3][RN10]


# 🟠 [A4] - ALTERAR SITUAÇÃO DO PAINEL
# ---------------------------------------------------------------

# Na consulta, o ator seleciona "Inativar" em um painel Ativo.

# O sistema pede confirmação e identifica o painel pelo Número de Série.
# [RN11]

# O ator cancela e o painel continua Ativo. [RN11]

# O ator seleciona "Inativar" de novo e confirma. O painel aparece como
# Inativo e os demais dados continuam iguais. [RN11]

# O ator seleciona "Ativar" e confirma. O painel volta a aparecer como
# Ativo. [RN11]


# 🟠 [A5] - EXCLUIR PAINEL
# ---------------------------------------------------------------

# O painel não tem histórico nem serviço, e a cooperada Maria Souza tem
# outro painel cadastrado.

# O ator executa [A1] e seleciona a opção "Excluir" do painel.

# O sistema exibe a confirmação com os dados do Cooperado vinculado. [RN12]

# O ator confirma a exclusão.

# O sistema exclui o painel e exibe a mensagem "Painel solar excluído com
# sucesso". [RN12]

# O ator verifica que o painel não está mais na consulta.


# 🟠 [A6] - RECUSAR CADASTRO COM CAMPO OBRIGATÓRIO VAZIO
# ---------------------------------------------------------------

# O ator inicia o cadastro conforme o [FP]. Em tentativas distintas, deixa
# vazio um dos campos obrigatórios e seleciona "Salvar".

# Em cada tentativa, o sistema não grava o painel e exibe um alerta junto
# ao campo que ficou vazio. [RN1]

# O ator preenche o campo, seleciona "Salvar" e o painel é gravado com a
# mensagem de sucesso. [RN6]


# 🟠 [A7] - RECUSAR NÚMERO DE SÉRIE, POTÊNCIA OU VÍNCULOS INVÁLIDOS
# ---------------------------------------------------------------

# O ator inicia o cadastro conforme o [FP]. Em tentativas distintas:
# - informa o Número de Série com espaços antes e depois ("   PS-0006   ").
#   O painel é gravado como "PS-0006", sem os espaços; [RN4]
# - informa o Número de Série só com espaços. O cadastro é recusado; [RN4]
# - informa um Número de Série com 100 caracteres. O painel é gravado.
#   Com 101 caracteres, o cadastro é recusado; [RN4]
# - informa um Número de Série que já está cadastrado. O cadastro é
#   recusado; [RN4]
# - informa a Potência de Pico 0, -10 ou vazia. O cadastro é recusado; [RN4]
# - seleciona a Marca SolarTech e depois troca para Alfa Solar. A lista de
#   Modelo passa a mostrar só AS-400; [RN2]
# - seleciona o Inversor INV-001 e, antes de salvar, outro usuário inativa
#   esse Inversor. O cadastro é recusado; [RN3]
# - seleciona o Fornecedor Sol Ltda e, antes de salvar, outro usuário
#   inativa esse Fornecedor. O cadastro é recusado. [RN3]

# Em cada recusa, o sistema informa o motivo e o painel não é gravado.


# 🟠 [A8] - RECUSAR DATAS E GARANTIAS INVÁLIDAS
# ---------------------------------------------------------------

# O ator inicia o cadastro conforme o [FP]. Em tentativas distintas, ele
# altera só o que está indicado:
# - informa a Data de Compra sem a Garantia de Compra, ou o inverso;
# - informa a Data de Instalação sem a Garantia de Instalação, ou o inverso;
# - informa uma Data de Compra posterior à data atual;
# - informa a Garantia de Compra ou a Garantia de Instalação negativa;
# - informa a Data de Instalação anterior à Data de Compra;
# - informa a Data de Entrada em Operação anterior à Data de Instalação.

# Em cada tentativa, o sistema recusa e o painel não é gravado. [RN5]

# O ator deixa vazios todos os dados complementares e o painel é gravado.
# [RN5]

# Na edição de um painel, o ator informa uma Data de Compra posterior à
# data atual. O sistema recusa a alteração e a Data de Compra anterior é
# mantida. [RN5][RN10]


# 🟠 [A9] - RECUSAR EXCLUSÃO
# ---------------------------------------------------------------

# O ator seleciona "Excluir" no único painel do cooperado ativo João Lima
# e confirma.

# O sistema não exclui o painel, informa o motivo e o painel continua na
# consulta. [RN13]

# Pendentes:
# - o painel tem histórico registrado. O sistema recusa a exclusão; [RN13]
# - o painel está associado a um serviço. O sistema recusa a exclusão; [RN13]
# - o usuário não tem o perfil Administrador ou Gerente. O sistema não
#   permite a exclusão; [RN13]
# - ocorre uma falha durante a exclusão. O sistema exibe o motivo, sem
#   indicar que a exclusão foi concluída. [RN13]


# 🟣 [RN1] CAMPOS OBRIGATÓRIOS
# ---------------------------------------------------------------

# Número de Série, Marca, Modelo, Potência de Pico, Eficiência, Data de
# Fabricação, Situação, Fornecedor, Inversor conectado e Cooperado são
# obrigatórios. Com algum deles vazio, o sistema não grava e exibe um alerta
# específico do campo. (CA #24482, #24483 e #24490)

# O CA #24482 diz que o Cooperado é opcional e a US #24495 exige o vínculo
# com o Cooperado. Seguimos a decisão do professor na Aula 06: Cooperado
# obrigatório. A divergência continua registrada nas dúvidas.

# 🟣 [RN2] MARCA E MODELO
# ---------------------------------------------------------------

# A Marca lista só fabricantes de painéis ativos, em ordem alfabética. O
# Modelo lista só os modelos da Marca selecionada. (CA #24484 e #24485)

# 🟣 [RN3] INVERSOR, USINA E VÍNCULOS ATIVOS
# ---------------------------------------------------------------

# A lista de Inversor traz só inversores ativos. O painel é conectado a um
# Inversor ativo e herda a Usina desse Inversor. O sistema recusa Inversor
# ou Fornecedor inativos. (CA #24488, #24491 e #35825)

# 🟣 [RN4] NÚMERO DE SÉRIE E POTÊNCIA
# ---------------------------------------------------------------

# O Número de Série admite até 100 caracteres, desconsidera os espaços no
# início e no fim, não pode ter só espaços e não pode repetir o de outro
# painel. A Potência de Pico não pode ser vazia, zero ou negativa.
# (CA #35822, #35823 e US #24495)

# 🟣 [RN5] DADOS COMPLEMENTARES, DATAS E GARANTIAS
# ---------------------------------------------------------------

# Os dados complementares são opcionais. Data de Compra e Garantia de
# Compra são preenchidas juntas ou ficam as duas vazias; o mesmo vale para
# Data de Instalação e Garantia de Instalação. A Data de Compra não pode ser
# posterior à data atual. As garantias não podem ser negativas. A Data de
# Instalação não pode ser anterior à Data de Compra, e a Data de Entrada em
# Operação não pode ser anterior à Data de Instalação nem à Data de Compra.
# A edição usa as mesmas regras. (CA #35821, #35824 e #35839)

# 🟣 [RN6] MENSAGEM DO CADASTRO
# ---------------------------------------------------------------

# Após gravar, o sistema exibe "Painel solar cadastrado com sucesso e
# vinculado ao Cooperado [Nome]". (CA #24489)

# 🟣 [RN7] COLUNAS E ORDENAÇÃO DA CONSULTA
# ---------------------------------------------------------------

# A consulta exibe Número de Série, Marca, Modelo, Inversor, Cooperado,
# Usina e Situação. A Usina é inferida pelo Inversor. A ordem padrão é
# decrescente de inclusão, e a lista pode ser ordenada pelas colunas.
# (CA #24499, #24500 e #24501)

# 🟣 [RN8] FILTROS E PAGINAÇÃO
# ---------------------------------------------------------------

# Filtros: Marca, Modelo, Cooperado, Usina, Fornecedor e Inversor. Filtros
# aplicados juntos se somam. Paginação de 10, 50, 100 ou Todos, com página
# atual, total de páginas, total de registros e quantidade por página,
# mantendo os filtros ao trocar de página. A consulta indica a ausência de
# resultados e a falha ao obter a lista. (CA #24502, #24503, #35828 e
# #35829)

# 🟣 [RN9] VISUALIZAÇÃO DO PAINEL
# ---------------------------------------------------------------

# A visualização apresenta os dados do painel e a aba Histórico de Ordens
# de Serviço. Abrir e fechar a visualização não altera o painel. Painel
# inexistente ou excluído gera aviso, sem dados de outro registro.
# (CA #35830, #35831, #35832 e #35833)

# 🟣 [RN10] EDIÇÃO
# ---------------------------------------------------------------

# O formulário vem com os dados atuais. O Número de Série é somente para
# leitura. Inversor e Cooperado podem ser alterados, com validação das
# novas associações. Após gravar, o sistema exibe "Dados do painel solar
# atualizados com sucesso" e os novos valores aparecem na consulta.
# (CA #24510, #24511, #24512, #24513 e #35834)

# 🟣 [RN11] SITUAÇÃO
# ---------------------------------------------------------------

# A situação do painel pode ser alterada entre Ativo e Inativo, preservando
# os demais dados. Antes de alterar, o sistema pede confirmação com o
# Número de Série. Cancelar mantém a situação anterior. (CA #35835 e #35836)

# 🟣 [RN12] EXCLUSÃO
# ---------------------------------------------------------------

# A exclusão exibe uma confirmação com os dados do Cooperado vinculado. A
# exclusão física só é permitida para registros "limpos". Ao concluir, o
# sistema exibe uma mensagem de sucesso. (CA #24520, #24522 e #24523)

# 🟣 [RN13] EXCLUSÃO RECUSADA
# ---------------------------------------------------------------

# A exclusão é restrita ao perfil Administrador/Gerente. Não há exclusão
# física se o painel tiver histórico ou for o único vinculado a um
# Cooperado ativo. Painel associado a um serviço não pode ser excluído. Se
# a exclusão for recusada ou falhar, o sistema exibe o motivo, sem indicar
# que foi concluída. (CA #24519, #24521, #35842 e #35844)


# DÚVIDAS PARA ESCLARECIMENTO
# ---------------------------------------------------------------

# 1. O CA #24482 diz que o Cooperado é opcional; a US #24495 exige o
#    vínculo. Seguimos a decisão da Aula 06 (obrigatório) até a resposta.
# 2. A US #24526 fala em inativação lógica ao excluir painel vinculado a
#    cooperado; os CAs #24521 e #24522 permitem a exclusão física de
#    registros "limpos". O [A5] segue os CAs.
# 3. Quais registros contam como "histórico" para os CAs #24521 e #24522?
# 4. O CA #24500 fala em "data de inclusão/fabricação". O cenário usa a
#    ordem de inclusão.
# 5. O CA #24503 não diz como os filtros atuam juntos. O cenário considera
#    que eles se somam.
# 6. Qual é a unidade das garantias de compra e de instalação (dias, meses
#    ou anos)?
# 7. O que acontece com o Modelo já escolhido quando a Marca é trocada?
