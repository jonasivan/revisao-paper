#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Apoio mecânico da skill revisao-paper.

  parecer.py preparar ARTIGO.pdf PASTA      copia o PDF, extrai o texto por página, gera a imagem
                                            de cada página e monta o pedido dos leitores
  parecer.py modelo AGENTE                  mostra o modelo mais recente da família do leitor
                                            (codex: astra; gemini: carbon) e o maior raciocínio aceito
  parecer.py saida REGISTRO.json SAIDA.md   tira a resposta de um registro de delegação do UPO
                                            e mostra o modelo e o raciocínio usados
  parecer.py checar PARECER.md PAPER.txt    confere seções, citações literais e palavras proibidas

Só a biblioteca padrão, mais PyMuPDF em `preparar`.
"""
import argparse
import io
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PROMPT = AQUI.parent / "references" / "prompt-leitor.md"
MARCA = "<PATH/TO/paper.pdf>"

SECOES = ["Summary", "Strengths", "Major points", "Minor points",
          "Figure and table assessment", "Scope of this review"]

# Veredito editorial: proibido pelo pedido dos leitores.
VEREDITO = [r"\baccept(?:ed|ance)?\b", r"\breject(?:ed|ion)?\b", r"\bmajor revisions?\b",
            r"\bminor revisions?\b", r"\bbefore publication\b", r"\breason to publish\b",
            r"\bsuitable for publication\b", r"\bnot publishable\b"]
# Marcas de processo: um revisor único não pode assinar nenhuma delas.
PROCESSO = [r"\bindependent (?:reviewers?|readers?)\b", r"\b(?:two|three|several|multiple|all) (?:reviewers|readers)\b",
            r"\breviewers (?:identified|agreed|noted|raised)\b", r"\bleitores independentes\b",
            r"\bclaude\b", r"\bgemini\b", r"\bcodex\b", r"\bchatgpt\b", r"\bgpt-?\d", r"\bsubagent",
            r"\blanguage model\b", r"\bLLM\b", r"\bas an AI\b", r"httppaper", r"\bupo\b",
            r"\bleitor-(?:claude|gemini|codex)\b", r"\bunifica[cç][aã]o\b",
            r"\b(?:study )?coordinator\b", r"\bcoordenador\b", r"\bpaper\.(?:pdf|txt)\b", r"\bp\d\d\.png\b"]


def sair(msg, codigo=1):
    print(msg)
    sys.exit(codigo)


def ler(caminho):
    return io.open(caminho, encoding="utf-8", errors="replace").read()


def gravar(caminho, texto):
    Path(caminho).parent.mkdir(parents=True, exist_ok=True)
    io.open(caminho, "w", encoding="utf-8", newline="\n").write(texto)


# ---------------------------------------------------------------- preparar
def preparar(a):
    pdf = Path(a.pdf).resolve()
    if not pdf.is_file():
        sair(f"Arquivo não encontrado: {pdf}")
    try:
        import pymupdf  # type: ignore
    except ImportError:
        try:
            import fitz as pymupdf  # type: ignore
        except ImportError:
            sair("Falta o PyMuPDF. Peça ao usuário para instalar: py -3 -m pip install pymupdf", 2)
    pasta = Path(a.pasta).resolve()
    (pasta / "paginas").mkdir(parents=True, exist_ok=True)
    destino = pasta / "paper.pdf"
    if pdf != destino:
        shutil.copyfile(pdf, destino)
    doc = pymupdf.open(str(destino))
    partes, vazias = [], 0
    for i, pag in enumerate(doc, 1):
        txt = pag.get_text()
        if len(txt.strip()) < 40:
            vazias += 1
        partes.append(f"=== Page {i} ===\n{txt.rstrip()}\n")
        pag.get_pixmap(dpi=a.dpi).save(str(pasta / "paginas" / f"p{i:02d}.png"))
    n = len(doc)
    gravar(pasta / "paper.txt", "\n".join(partes))
    base = pasta.as_posix()
    pedido = ler(PROMPT)
    if MARCA not in pedido:
        sair("O pedido dos leitores perdeu o marcador do caminho do PDF.")
    pedido = pedido.replace(MARCA, f"{base}/paper.pdf")
    pedido += (
        "\n## Files for this review\n\n"
        f"- Manuscript PDF ({n} pages): {base}/paper.pdf\n"
        f"- The same PDF as text, page by page (use it if you cannot open the PDF): {base}/paper.txt\n"
        f"- Each page as an image (use them to read figures and tables): {base}/paginas/p01.png to p{n:02d}.png\n\n"
        "Read only these files. Do not open any other file or folder on this computer. "
        "Searching the scientific literature of the field is allowed and expected. "
        "Do not search for this manuscript by verbatim phrase, do not try to identify which paper it is, "
        "and do not open any page that hosts it or reviews of it.\n"
        "Deliver the complete review, in the output structure above, as your final answer.\n"
    )
    gravar(pasta / "pedido-leitor.txt", pedido)
    print(f"pasta: {base}")
    print(f"páginas: {n}; páginas quase sem texto: {vazias}")
    if vazias > n / 3:
        print("AVISO: PDF com pouco texto extraível (digitalizado?). Os leitores dependerão das imagens.")
    print(f"pedido dos leitores: {base}/pedido-leitor.txt")


# ---------------------------------------------------------------- modelo
FAMILIA = {"codex": "astra", "gemini": "carbon"}
RESERVA = {"codex": "gpt-6.3-astra xhigh", "gemini": "gemini-4-carbon high"}

# Roda num processo à parte, com os módulos do UPO instalado.
CONSULTA = r"""
import datetime, json, sys
raiz, agente, familia, conta = sys.argv[1:5]
sys.path.insert(0, raiz)
from upo import routing
routing.AGY_TTL_S = 0  # pergunta de novo ao Gemini, em vez de usar a lista guardada por 24 h
conta = conta or routing.default_account(agente)
m = routing.latest_model(agente, familia, conta)
data = None
if agente == "codex":
    try:
        data = datetime.date.fromtimestamp(routing._codex_cache_path(conta).stat().st_mtime).strftime("%d/%m/%Y")
    except Exception:
        pass
print(json.dumps({"id": m["id"], "esforco": routing.clamp_effort("xhigh", m["efforts"]),
                  "conta": conta, "data": data} if m else None))
"""


def raiz_upo(indicada=None):
    """Pasta do plugin UPO: a indicada, a do comando `upo` instalado ou a do cache de plugins."""
    cands = []
    if indicada:
        p = Path(indicada)
        cands += [p, *p.parents]
    casa = Path.home()
    atalho = casa / ".local" / "bin" / "upo"
    if atalho.is_file():
        m = re.search(r'"([^"]+[\\/]scripts[\\/]upo)"', atalho.read_text(encoding="utf-8", errors="replace"))
        if m:
            cands.append(Path(m.group(1)).parent.parent)
    cache = casa / ".claude" / "plugins" / "cache"
    if cache.is_dir():
        cands += sorted(cache.glob("*/upo/*"), key=lambda p: p.stat().st_mtime, reverse=True)
    return next((c for c in cands if (c / "upo" / "routing.py").is_file()), None)


def modelo(a):
    raiz, motivo, d = raiz_upo(a.upo), "UPO não encontrado", None
    if raiz:
        try:
            r = subprocess.run([sys.executable, "-X", "utf8", "-B", "-c", CONSULTA, str(raiz), a.agente,
                                FAMILIA[a.agente], a.conta or ""], capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=120)
            d = json.loads(r.stdout.strip().splitlines()[-1]) if r.returncode == 0 and r.stdout.strip() else None
            motivo = (r.stderr.strip().splitlines() or ["família ausente do catálogo da conta"])[-1]
        except (OSError, ValueError, subprocess.TimeoutExpired) as e:
            motivo = str(e)
    if not d:
        print(RESERVA[a.agente])
        print(f"AVISO: consulta falhou ({motivo[:200]}); usando o último modelo conhecido.", file=sys.stderr)
        return
    print(f"{d['id']} {d['esforco']}")
    detalhe = f"; catálogo de {d['data']}" if d["data"] else ""
    print(f"{a.agente}: família {FAMILIA[a.agente]}, conta {d['conta']}{detalhe}", file=sys.stderr)


# ---------------------------------------------------------------- saida
def modelo_usado(comando):
    """Modelo e raciocínio na linha de comando registrada pelo UPO (Gemini e Codex)."""
    c = [str(x) for x in comando] if isinstance(comando, list) else []
    depois = lambda op: next((c[i + 1] for i in range(len(c) - 1) if c[i] == op), None)
    esforco = depois("--effort") or next((x.split("=", 1)[1].strip('"') for x in c
                                          if x.startswith("model_reasoning_effort=")), None)
    return depois("--model") or "não registrado", esforco or "não registrado"


def saida(a):
    bruto = ler(a.registro)
    try:
        d = json.loads(bruto)
    except ValueError:
        i = bruto.find("{")
        try:
            d = json.loads(bruto[i:]) if i >= 0 else {}
        except ValueError:
            d = {}
    st, texto = d.get("status", "?"), (d.get("output") or "").strip()
    print(f"status: {st}; {len(texto)} caracteres")
    print("modelo: %s; raciocínio: %s" % modelo_usado(d.get("command")))
    if st != "ok" or len(texto) < 1500:
        fonte = " ".join(str(d.get(k) or "") for k in ("status", "error", "quota_hint", "output")) if d else bruto
        m = st != "ok" and re.search(r"out of credits|quota|rate limit|auth[a-z_]*|login", fonte, re.I)
        sair(f"SEM PARECER deste leitor ({m.group(0) if m else 'resposta vazia ou curta'}).")
    # O UPO pede aos agentes um fecho ("Resumo para Claude", "Pendências") que não é parte do parecer.
    corte = re.search(r"(?m)^#+\s*Resumo para Claude\b", texto)
    if corte:
        gravar(str(a.saida) + ".fecho-upo.txt", texto[corte.start():] + "\n")
        texto = texto[:corte.start()].rstrip()
    gravar(a.saida, texto + "\n")
    print(f"gravado: {a.saida}" + ("; fecho do UPO separado" if corte else ""))


# ---------------------------------------------------------------- checar
def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("\u00ad", "")
    s = re.sub(r"[\u2018\u2019\u201a\u2032]", "'", s)
    s = re.sub(r"[\u201c\u201d\u201e\u2033]", '"', s)
    s = re.sub(r"[\u2010-\u2015\u2212]", "-", s)
    return re.sub(r"\s+", "", s).lower()


def citacoes(texto):
    achadas = []
    for m in re.finditer(r"\u201c([^\u201c\u201d]{30,600})\u201d", texto):
        achadas.append(m.group(1))
    # Aspas retas: dentro de cada parágrafo, os trechos de ordem ímpar estão entre aspas.
    for par in re.split(r"\n\s*\n", texto):
        partes = par.split('"')
        if len(partes) % 2 == 1:
            achadas += [x for x in partes[1::2] if 30 <= len(x) <= 600]
    for m in re.finditer(r"(?m)^>\s?(.{30,})$", texto):
        achadas.append(m.group(1))
    return [c.strip() for c in achadas if len(c.split()) >= 6]


def checar(a):
    par, art = ler(a.parecer), ler(a.paper)
    erros, avisos = [], []
    for s in SECOES:
        if not re.search(r"(?mi)^\s*(?:#+\s*|\*\*)" + re.escape(s), par):
            erros.append(f"seção ausente: {s}")
    linhas = par.split("\n")
    for rotulo, lista in (("veredito editorial", VEREDITO), ("marca de processo", PROCESSO)):
        for padrao in lista:
            for n, l in enumerate(linhas, 1):
                if re.search(padrao, l, re.I):
                    erros.append(f"{rotulo}, linha {n}: {l.strip()[:110]}")
    alvo = norm(art)
    sem_hifen = alvo.replace("-", "")
    cits = citacoes(par)
    for c in cits:
        pedacos = [p for p in re.split(r"\s*(?:\[\.\.\.\]|\[…\]|\.\.\.|…)\s*", c) if len(p.split()) >= 4]
        for p in pedacos or [c]:
            q = norm(p).strip(".,;:")
            if q and q not in alvo and q.replace("-", "") not in sem_hifen:
                avisos.append(f"citação não literal: \"{p[:120]}\"")
    def conta(nome):
        m = re.search(r"(?mis)^\s*(?:#+\s*|\*\*)" + re.escape(nome) + r".*?\n(.*?)(?=^\s*(?:#+\s*|\*\*)(?:" +
                      "|".join(map(re.escape, SECOES)) + r")|\Z)", par)
        return len(re.findall(r"(?mi)^\s*(?:#+\s*)?(?:\*\*)?(?:(?:major|minor)\s+|[Mm])?\d+[.):]", m.group(1))) if m else 0
    print(f"palavras: {len(par.split())}; pontos maiores: {conta('Major points')}; pontos menores: {conta('Minor points')}")
    print(f"citações conferidas: {len(cits)}; não literais: {len(avisos)}")
    for x in erros:
        print("ERRO  " + x)
    for x in avisos:
        print("AVISO " + x)
    if erros:
        sair("REPROVADO: corrija os erros antes de entregar.")
    print("APROVADO" + (" com avisos: resolva cada citação (corrija ou confirme que é de fonte externa)." if avisos else "."))


def main():
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8")
        except Exception:
            pass
    p = argparse.ArgumentParser(description="Apoio mecânico da skill revisao-paper.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("preparar"); s.add_argument("pdf"); s.add_argument("pasta")
    s.add_argument("--dpi", type=int, default=120); s.set_defaults(f=preparar)
    s = sub.add_parser("modelo"); s.add_argument("agente", choices=sorted(FAMILIA))
    s.add_argument("--conta"); s.add_argument("--upo", help="caminho do comando ou da pasta do UPO")
    s.set_defaults(f=modelo)
    s = sub.add_parser("saida"); s.add_argument("registro"); s.add_argument("saida"); s.set_defaults(f=saida)
    s = sub.add_parser("checar"); s.add_argument("parecer"); s.add_argument("paper"); s.set_defaults(f=checar)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
