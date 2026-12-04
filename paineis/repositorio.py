import json
from pathlib import Path

from django.conf import settings


def _ler(caminho, padrao):
    caminho = Path(caminho)
    if not caminho.exists():
        return padrao
    return json.loads(caminho.read_text(encoding="utf-8"))


def _gravar(paineis):
    caminho = Path(settings.PAINEIS_ARQUIVO)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(paineis, ensure_ascii=False, indent=2), encoding="utf-8")


def ler_cadastros():
    return _ler(settings.CADASTROS_ARQUIVO, {})


def listar():
    return _ler(settings.PAINEIS_ARQUIVO, [])


def criar(painel):
    paineis = listar()
    paineis.append(painel)
    _gravar(paineis)


def obter(numero_serie):
    for painel in listar():
        if painel["numero_serie"] == numero_serie:
            return painel
    return None


def atualizar(numero_serie, dados):
    paineis = listar()
    for indice, painel in enumerate(paineis):
        if painel["numero_serie"] == numero_serie:
            # [RN10] O Número de Série não muda na edição
            paineis[indice] = {**dados, "numero_serie": numero_serie}
    _gravar(paineis)


def excluir(numero_serie):
    paineis = [painel for painel in listar() if painel["numero_serie"] != numero_serie]
    _gravar(paineis)
