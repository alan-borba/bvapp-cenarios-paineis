# Testes unitários

Testes da aplicação `paineis` que verificam cada função isoladamente, sem navegador e sem servidor. Foram escritos junto com os testes funcionais, em cada ciclo de TDD.

| Arquivo | Classes | O que testa | Regras |
|---|---|---|---|
| [test_repositorio.py](test_repositorio.py) | RepositorioPaineisTest | listar, criar, obter, atualizar e excluir painéis no JSON | — |
| [test_consulta.py](test_consulta.py) | OpcoesDoFormularioTest, UsinaDoInversorTest, FiltrarPaineisTest, OrdenarPaineisTest, PaginarPaineisTest, FormatarDataTest, SituacaoTest, MotivoParaNaoExcluirTest | listas do formulário, Usina herdada do Inversor, filtros, ordenação, paginação, datas, situação e exclusão recusada | CT001 RN2, RN3, RN7, RN8, RN11 e RN13 |
| [test_validacao.py](test_validacao.py) | CamposObrigatoriosTest, NumeroDeSerieEPotenciaTest, VinculosTest, DatasEGarantiasTest | campos obrigatórios, Número de Série, Potência, vínculos, datas e garantias | CT001 RN1 a RN5 |
| [test_exportacao.py](test_exportacao.py) | GerarCsvTest | colunas e valores do CSV | CT002 RN2 |

## Como rodar no terminal do VS Code

Se o VS Code foi instalado pelo Flatpak, o terminal integrado não encontra o `uv`. Rode isto primeiro (veja o [README dos testes funcionais](../../functional_tests/README.md)):

```bash
flatpak-spawn --host bash
```

Depois, na pasta do projeto, use o padrão `paineis.tests.<arquivo>.<Classe>.<método>`. O `-v 2` mostra o nome de cada teste.

```bash
uv run python manage.py test paineis.tests -v 2                                    # todos os unitários
uv run python manage.py test paineis.tests.test_validacao -v 2                     # um arquivo
uv run python manage.py test paineis.tests.test_validacao.DatasEGarantiasTest -v 2 # uma classe
uv run python manage.py test paineis.tests.test_validacao.DatasEGarantiasTest.test_data_de_compra_futura -v 2  # um teste
```
