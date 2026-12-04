# Cenários e testes funcionais

Esta pasta guarda os cenários de teste funcional do épico Gestão de Painéis Solares (#24189) do BVapp e os testes automatizados de cada um.

- [CT001_manter_paineis_solares.py](CT001_manter_paineis_solares.py): cadastrar, consultar, visualizar, editar, alterar a situação e excluir painéis, com as validações de cada operação (Features #24258, #24260, #24261 e #24262). Testes em [test_CT001_manter_paineis_solares.py](test_CT001_manter_paineis_solares.py).
- [CT002_exportar_paineis_solares.py](CT002_exportar_paineis_solares.py): exportar a lista de painéis (Feature #35845). Testes em [test_CT002_exportar_paineis_solares.py](test_CT002_exportar_paineis_solares.py).
- [base.py](base.py): navegador, arquivos JSON temporários e massa de teste comum aos dois cenários.

Consulte o [README principal](../README.md) para o escopo completo e para executar os testes.
