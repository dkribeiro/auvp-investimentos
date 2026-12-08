#!/usr/bin/env python3
"""Gera dist/auvp-investimentos.zip para enviar no app do Claude (Customize -> Skills -> Upload).

O app exige a pasta da skill no topo do .zip e limita a descricao a 200 caracteres
(o Claude Code aceita 1024). Por isso o SKILL.md do .zip leva DESCRICAO_CURTA; o do
repositorio mantem a descricao longa, que melhora o disparo no Claude Code.

Uso: python3 build_zip.py
"""
import os
import re
import zipfile

NOME = "auvp-investimentos"
LIMITE_APP = 200  # limite de descricao do app do Claude (doc de skills do claude.com)
DESCRICAO_CURTA = ("Copiloto de investimentos AUVP: aporte pelo Diagrama do Cerrado, análise de ações e FIIs "
                   "na Analítica, PIAR, renda fixa e Minhas Finanças. Use para carteira, aporte, ativos, CDB.")
INCLUIR = ["SKILL.md", "LICENSE", "references", "scripts"]

raiz = os.path.dirname(os.path.abspath(__file__))
assert len(DESCRICAO_CURTA) <= LIMITE_APP, "descricao curta com {} caracteres".format(len(DESCRICAO_CURTA))

os.makedirs(os.path.join(raiz, "dist"), exist_ok=True)
saida = os.path.join(raiz, "dist", NOME + ".zip")
with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
    for item in INCLUIR:
        caminho = os.path.join(raiz, item)
        arquivos = [caminho] if os.path.isfile(caminho) else [
            os.path.join(d, f) for d, _, fs in os.walk(caminho) for f in fs
            if not f.endswith(".pyc") and f != ".DS_Store"]
        for arq in sorted(arquivos):
            rel = os.path.relpath(arq, raiz)
            destino = NOME + "/" + rel.replace(os.sep, "/")
            if rel == "SKILL.md":
                texto = open(arq, encoding="utf-8").read()
                texto, n = re.subn(r"(?m)^description: .*$", "description: '" + DESCRICAO_CURTA.replace("'", "''") + "'", texto, count=1)
                assert n == 1, "frontmatter sem description"
                z.writestr(destino, texto)
            else:
                z.write(arq, destino)
print("gerado:", os.path.relpath(saida, raiz), "({} caracteres na descricao)".format(len(DESCRICAO_CURTA)))
