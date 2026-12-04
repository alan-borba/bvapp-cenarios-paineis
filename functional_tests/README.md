# Cenários e testes funcionais

Esta pasta guarda os cenários de teste funcional do épico Gestão de Painéis Solares (#24189) do BVapp. Cada arquivo traz o cenário (cabeçalho, pré-condições, fluxos, regras e dúvidas) e os testes automatizados que o executam.

- [test_CT001_manter_paineis_solares.py](test_CT001_manter_paineis_solares.py): cadastrar, consultar, visualizar, editar, alterar a situação e excluir painéis, com as validações de cada operação (Features #24258, #24260, #24261 e #24262).
- [test_CT002_exportar_paineis_solares.py](test_CT002_exportar_paineis_solares.py): exportar a lista de painéis (Feature #35845).
- [base.py](base.py): navegador, arquivos JSON temporários e massa de teste comum aos dois cenários.

## Como subir a aplicação no terminal do VS Code

Abra a pasta do projeto no VS Code e, no terminal integrado (Terminal > New Terminal), rode:

```bash
uv sync
uv run python manage.py runserver
```

Depois abra http://127.0.0.1:8000/paineis/ no navegador. Para parar a aplicação, use Ctrl+C.

Se o VS Code foi instalado pelo Flatpak, o terminal integrado roda isolado do sistema e não encontra o `uv` nem o Chrome. Nesse caso, rode antes:

```bash
flatpak-spawn --host bash
```

## Como rodar os testes funcionais

```bash
uv run python manage.py test functional_tests                                     # os dois cenários (abre o Chrome)
uv run python manage.py test functional_tests.test_CT001_manter_paineis_solares  # só o CT001
HEADLESS=1 uv run python manage.py test functional_tests                         # sem abrir a janela
```

Consulte o [README principal](../README.md) para o escopo completo e os testes unitários.
