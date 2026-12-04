"""
Testes unitários do repositório de painéis (arquivo JSON).

Autor:
- Alan Borba
"""

import tempfile
from pathlib import Path

from django.test import SimpleTestCase, override_settings

from paineis import repositorio


class RepositorioPaineisTest(SimpleTestCase):
    def setUp(self):
        pasta = Path(tempfile.mkdtemp())
        self.arquivo = pasta / "paineis.json"
        configuracao = override_settings(PAINEIS_ARQUIVO=self.arquivo)
        configuracao.enable()
        self.addCleanup(configuracao.disable)

    def test_listar_sem_arquivo_retorna_lista_vazia(self):
        self.assertEqual(repositorio.listar(), [])

    def test_criar_grava_o_painel_no_arquivo(self):
        repositorio.criar({"numero_serie": "PS-0001", "marca": "SolarTech"})

        self.assertTrue(self.arquivo.exists())
        self.assertEqual(repositorio.listar(), [{"numero_serie": "PS-0001", "marca": "SolarTech"}])

    def test_criar_mantem_os_paineis_anteriores(self):
        repositorio.criar({"numero_serie": "PS-0001"})
        repositorio.criar({"numero_serie": "PS-0002"})

        numeros = [painel["numero_serie"] for painel in repositorio.listar()]
        self.assertEqual(numeros, ["PS-0001", "PS-0002"])

    def test_obter_painel_pelo_numero_de_serie(self):
        repositorio.criar({"numero_serie": "PS-0001"})
        repositorio.criar({"numero_serie": "PS-0002"})

        self.assertEqual(repositorio.obter("PS-0002"), {"numero_serie": "PS-0002"})

    def test_obter_painel_inexistente_retorna_none(self):
        repositorio.criar({"numero_serie": "PS-0001"})

        self.assertIsNone(repositorio.obter("PS-0099"))

    def test_atualizar_troca_os_dados_e_mantem_o_numero_de_serie(self):
        repositorio.criar({"numero_serie": "PS-0001", "inversor": "INV-001"})

        repositorio.atualizar("PS-0001", {"numero_serie": "OUTRO", "inversor": "INV-003"})

        self.assertEqual(repositorio.listar(), [{"numero_serie": "PS-0001", "inversor": "INV-003"}])

    def test_excluir_remove_so_o_painel_escolhido(self):
        repositorio.criar({"numero_serie": "PS-0001"})
        repositorio.criar({"numero_serie": "PS-0002"})

        repositorio.excluir("PS-0001")

        self.assertEqual(repositorio.listar(), [{"numero_serie": "PS-0002"}])
