# BVapp — Cenários e Testes Automatizados de Painéis Solares

**Autor:** Alan Borba  
**Disciplina:** Verificação, Validação e Teste de Software — IFPB, Campus João Pessoa  
**Professor:** Maxwell Anderson Ielpo do Amaral

## Apresentação

Este repositório individual reúne os cenários de teste funcionais do épico **Gestão de Painéis Solares (#24189)**, do módulo Gestão de Ativos do BVapp, e um sistema Django simples desenvolvido com TDD a partir desses cenários.

O sistema não usa banco de dados: os painéis ficam no arquivo `dados/paineis.json`, e os cadastros de apoio (fabricantes e modelos, fornecedores, inversores e usinas, cooperados) ficam em `dados/cadastros.json`.

## Fonte dos requisitos

Os requisitos vêm do OpenProject do BVapp, épico #24189, depois da revisão feita no walkthrough da equipe. Cada cenário cita as Features, US e CAs pelo ID do OpenProject.

Os resultados esperados seguem o texto dos requisitos, e não o comportamento atual do sistema. Quando um requisito está ausente ou é contraditório, o cenário registra a dúvida em vez de escolher uma regra.

## Escopo

Na revisão da primeira versão, os dez cenários foram reorganizados: o CRUD virou um cenário só, com o cadastro como fluxo principal e as demais operações e validações como fluxos alternativos. A exportação, que é a única Feature fora do CRUD, ganhou um cenário próprio.

| ID | Cenário | Features | Arquivo (cenário e testes) |
|---|---|---|---|
| CT001 | Manter painéis solares | #24258, #24260, #24261, #24262 | [test_CT001_manter_paineis_solares.py](functional_tests/test_CT001_manter_paineis_solares.py) |
| CT002 | Exportar painéis solares | #35845, #24260 | [test_CT002_exportar_paineis_solares.py](functional_tests/test_CT002_exportar_paineis_solares.py) |

Fluxos do CT001: cadastrar (FP); consultar, filtrar, ordenar e paginar (A1); visualizar (A2); editar (A3); alterar a situação (A4); excluir (A5); recusar campo obrigatório vazio (A6); recusar Número de Série, Potência ou vínculos inválidos (A7); recusar datas e garantias inválidas (A8); recusar exclusão (A9).

Fluxos do CT002: exportar a lista em CSV (FP) e exportar com filtros (A1).

Ficam fora dos cenários a US #25685 (Consulta Restrita) e a US #26074 (Edição), que estão sem descrição no OpenProject.

## Como executar

Pré-requisitos: Python 3.11 ou superior, [uv](https://docs.astral.sh/uv/) e Google Chrome.

```bash
uv sync                                   # instala Django, Selenium e Faker
uv run python manage.py test              # todos os testes (abre o Chrome)
HEADLESS=1 uv run python manage.py test   # todos os testes, sem abrir a janela
uv run python manage.py test paineis.tests                                  # só os unitários
uv run python manage.py test functional_tests.test_CT001_manter_paineis_solares  # só o CT001
uv run python manage.py runserver         # sistema em http://127.0.0.1:8000/paineis/
```

Os testes funcionais usam cópias temporárias dos arquivos JSON, então não alteram os dados do sistema. Para rodar no terminal do VS Code, veja o [README dos testes funcionais](functional_tests/README.md).

## Estrutura

```text
config/                 configuração do projeto Django
dados/cadastros.json    fabricantes e modelos, fornecedores, inversores e usinas, cooperados
functional_tests/       um arquivo por cenário, com o cenário e os testes funcionais com Selenium (test_CT00x_*.py)
  base.py               navegador, arquivos temporários e massa comum aos cenários
paineis/
  repositorio.py        leitura e gravação dos painéis no arquivo JSON
  consulta.py           opções do formulário, Usina do Inversor, filtros, ordenação, paginação e exclusão
  validacao.py          campos obrigatórios, Número de Série, Potência, vínculos, datas e garantias
  exportacao.py         geração do arquivo CSV
  views.py, urls.py     páginas de inclusão, consulta, visualização, edição, situação, exclusão e exportação
  templates/paineis/    HTML das páginas
  tests/                testes unitários (test_*.py)
```

## Desenvolvimento com TDD

Cada grupo de fluxos foi desenvolvido em um ciclo com três commits:

1. `test: ... (vermelho)`: testes funcionais e unitários do ciclo, executados e falhando;
2. `feat: ... (verde)`: implementação mínima para os testes passarem;
3. `refactor: ...`: melhoria do código com todos os testes ainda passando.

O corpo de cada commit traz o resultado da execução (`FAILED` com o motivo, ou `OK`). Para ver a sequência:

```bash
git log --reverse --format='%h %ad %s%n%b' --date=format:'%d/%m %H:%M'
```

| Ciclo | Fluxos |
|---|---|
| 1 | CT001 FP — cadastro e consulta |
| 2 | CT001 A1 e A2 — consulta com filtros, ordenação, paginação e visualização |
| 3 | CT001 A3, A4, A5 e A9 — edição, situação, exclusão e exclusão recusada |
| 4 | CT001 A6, A7 e A8 — validações do cadastro e da edição |
| 5 | CT002 FP e A1 — exportação CSV com filtros |

## Testes pendentes

Os fluxos que dependem de algo que ainda não existe ficam marcados com `@skip` e o motivo, e aparecem como ignorados na execução:

- CT001 A1: falha ao obter a lista (não há serviço separado para a lista);
- CT001 A2: histórico de ordens de serviço (depende do módulo de ordens de serviço);
- CT001 A9: exclusão de painel com histórico, associado a serviço, sem o perfil exigido ou com falha;
- CT002 A2 e A3: PDF e Excel (o aceite está bloqueado no CA #35846 até definirem o conteúdo mínimo);
- CT002 A4: exportação recusada, em andamento ou com falha (o sistema não tem login nem perfis).

## Como ler um cenário

Cada cenário fica no mesmo arquivo dos seus testes funcionais, como em `test_rf001_inclusao_painel.py` da Aula 06, e segue o formato do exemplo "UC001 — Manter produtos":

- no cabeçalho: identificador, título, objetivo, requisitos, ator, pré-condições e autor;
- em cada método de teste: o fluxo principal `[FP]` ou um fluxo alternativo `[A1]`, `[A2]`..., com os passos do cenário em comentários antes do código que os executa;
- no fim do arquivo: as regras de negócio `[RN1]`, `[RN2]`..., cada uma com o CA de origem, e as dúvidas para esclarecimento.

## Autoria

Os cenários, os testes e o sistema foram elaborados por **Alan Borba**.
