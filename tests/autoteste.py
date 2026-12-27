#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Autoteste da skill parecer-artigo: py -3 -B tests/autoteste.py"""
import io, json, subprocess, sys, tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SCRIPT = RAIZ / "scripts" / "parecer.py"
falhas = []

def rodar(*args):
    r = subprocess.run([sys.executable, "-B", str(SCRIPT), *map(str, args)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r.returncode, r.stdout + r.stderr

def teste(nome, cond, extra=""):
    print(("ok    " if cond else "FALHA ") + nome + (f"  [{extra[:200]}]" if extra and not cond else ""))
    if not cond:
        falhas.append(nome)

def grava(p, t):
    io.open(p, "w", encoding="utf-8", newline="\n").write(t)

BOM = """## Summary
The study simulates a disaccharide in water.

## Strengths
The composition tables are charge neutral.

## Major points
1. **Sampling.** The Methods state "the system was equilibrated for fifty picoseconds before production" (p. 3). Please show convergence.

## Minor points
1. Define the abbreviation.

## Figure and table assessment
Figure 1 was examined.

## Scope of this review
I read the PDF.
"""
ARTIGO = "=== Page 3 ===\nThe system was equili-\nbrated for ﬁfty picoseconds before production runs.\n".replace("ﬁfty", "fifty")

with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    grava(d / "paper.txt", ARTIGO)

    pedido = io.open(RAIZ / "references" / "prompt-leitor.md", encoding="utf-8").read()
    teste("pedido dos leitores tem o marcador do PDF", "<PATH/TO/paper.pdf>" in pedido)
    teste("pedido dos leitores termina na passada de verificação", pedido.rstrip().endswith("withdrew in this pass."))
    for f in ("unificar.md", "conferir.md"):
        teste(f"existe references/{f}", (RAIZ / "references" / f).is_file())

    grava(d / "bom.md", BOM)
    c, s = rodar("checar", d / "bom.md", d / "paper.txt")
    teste("parecer correto passa", c == 0 and "APROVADO" in s, s)
    teste("citação com hifenização do PDF conta como literal", "não literais: 0" in s, s)

    grava(d / "veredito.md", BOM.replace("Define the abbreviation.", "I recommend major revision."))
    c, s = rodar("checar", d / "veredito.md", d / "paper.txt")
    teste("veredito editorial reprova", c == 1 and "veredito" in s, s)

    grava(d / "processo.md", BOM.replace("Please show convergence.", "Five independent reviewers identified this."))
    c, s = rodar("checar", d / "processo.md", d / "paper.txt")
    teste("marca de processo reprova", c == 1 and "marca de processo" in s, s)

    grava(d / "secao.md", BOM.replace("## Scope of this review\nI read the PDF.\n", ""))
    c, s = rodar("checar", d / "secao.md", d / "paper.txt")
    teste("seção ausente reprova", c == 1 and "seção ausente" in s, s)

    grava(d / "cit.md", BOM.replace("fifty picoseconds before production", "five hundred picoseconds before production"))
    c, s = rodar("checar", d / "cit.md", d / "paper.txt")
    teste("citação alterada gera aviso", c == 0 and "não literais: 1" in s, s)

    grava(d / "ok.json", json.dumps({"status": "ok", "output": "## Summary\n" + "texto " * 400}))
    c, s = rodar("saida", d / "ok.json", d / "leitor.md")
    teste("saida extrai a resposta", c == 0 and (d / "leitor.md").is_file(), s)
    grava(d / "sem.json", json.dumps({"status": "quota_exhausted", "output": "Your workspace is out of credits."}))
    c, s = rodar("saida", d / "sem.json", d / "nada.md")
    teste("saida recusa resposta sem crédito", c == 1 and not (d / "nada.md").exists(), s)

    try:
        import pymupdf
        doc = pymupdf.open(); pag = doc.new_page()
        pag.insert_text((72, 100), "The system was equilibrated for fifty picoseconds before production runs. " * 2, fontsize=8)
        doc.save(str(d / "a.pdf")); doc.close()
        c, s = rodar("preparar", d / "a.pdf", d / "caso")
        ped = (d / "caso" / "pedido-leitor.txt")
        teste("preparar gera texto, imagem e pedido", c == 0 and (d / "caso" / "paper.txt").is_file()
              and (d / "caso" / "paginas" / "p01.png").is_file() and ped.is_file(), s)
        teste("pedido preenchido não tem marcador", ped.is_file() and "<PATH/TO/paper.pdf>" not in io.open(ped, encoding="utf-8").read())
    except ImportError:
        print("pulado preparar (sem PyMuPDF)")

print(f"\n{'TUDO CERTO' if not falhas else 'FALHAS: ' + ', '.join(falhas)}")
sys.exit(1 if falhas else 0)
