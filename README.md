# BVapp — Cenários de Teste de Painéis Solares

**Autor:** Alan Borba  
**Disciplina:** Verificação, Validação e Teste de Software — IFPB, Campus João Pessoa  
**Professor:** Maxwell Anderson Ielpo do Amaral

## Apresentação

Este repositório individual organiza os cenários de teste funcionais do épico **Gestão de Painéis Solares (#24189)**, que faz parte do módulo Gestão de Ativos do BVapp.

## Fonte dos requisitos

Os requisitos vêm do OpenProject do BVapp, épico #24189, depois da revisão feita no walkthrough da equipe. Cada cenário cita as Features, US e CAs pelo ID do OpenProject.

Os resultados esperados seguem o texto dos requisitos, e não o comportamento atual do sistema. Quando um requisito está ausente ou é contraditório, o cenário registra a dúvida em vez de escolher uma regra.

## Escopo

Na revisão da primeira versão, os dez cenários foram reorganizados: o CRUD virou um cenário só, com o cadastro como fluxo principal e as demais operações e validações como fluxos alternativos. A exportação, que é a única Feature fora do CRUD, ganhou um cenário próprio.

| ID | Cenário | Features | Arquivo |
|---|---|---|---|
| CT001 | Manter painéis solares | #24258, #24260, #24261, #24262 | [CT001](functional_tests/CT001_manter_paineis_solares.py) |
| CT002 | Exportar painéis solares | #35845, #24260 | [CT002](functional_tests/CT002_exportar_paineis_solares.py) |

Fluxos do CT001: cadastrar (FP); consultar, filtrar, ordenar e paginar (A1); visualizar (A2); editar (A3); alterar a situação (A4); excluir (A5); recusar campo obrigatório vazio (A6); recusar Número de Série, Potência ou vínculos inválidos (A7); recusar datas e garantias inválidas (A8); recusar exclusão (A9).

Fluxos do CT002: exportar a lista em CSV (FP) e exportar com filtros (A1). Exportação em PDF, Excel, individual, sem autorização, em andamento ou com falha ficam registradas como pendentes.

Ficam fora dos cenários a US #25685 (Consulta Restrita) e a US #26074 (Edição), que estão sem descrição no OpenProject.

## Como ler um cenário

Cada arquivo segue o formato do exemplo "UC001 — Manter produtos" da Aula 06:

- identificador, título, objetivo, requisitos, ator, pré-condições e autor;
- fluxo principal `[FP]` e fluxos alternativos `[A1]`, `[A2]`...;
- regras de negócio `[RN1]`, `[RN2]`..., cada uma com o CA de origem;
- dúvidas para esclarecimento.

Os passos indicam entre colchetes a regra ou o fluxo alternativo que se aplica. Os dados são fictícios e servem só de exemplo, sem criar limite ou regra nova.

## Autoria

Os cenários foram elaborados por **Alan Borba**.
