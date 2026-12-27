---
name: revisao-paper
description: Gera o parecer de revisão por pares que o revisor envia aos autores, a partir do PDF de um manuscrito. Três leitores independentes leem o artigo com o mesmo pedido, um redator unifica os relatos em um parecer só e um conferente checa cada ponto contra o artigo antes da entrega. Use quando o usuário entregar um artigo e pedir "/revisao-paper", "revise esse paper", "revisa esse artigo", "faça o peer review", "gere o parecer deste artigo", "fui convidado para revisar este manuscrito" ou "avalie criticamente esse preprint". NÃO use para corrigir o manuscrito, responder a uma revisão recebida, revisar tese, projeto de fomento ou código, nem para só resumir um PDF.
---

# Revisão de paper

Entrada: o PDF de um manuscrito. Saída: `parecer.md`, em inglês, pronto para o revisor ler,
ajustar e enviar aos autores, e `nota-ao-revisor.md`, em português, com o que conferir antes
de assinar.

O revisor humano assina. Você nunca decide por ele aceitar ou rejeitar, e o parecer nunca traz
veredito editorial.

## Regras fixas

- **O pedido dos leitores não se edita.** `references/prompt-leitor.md` venceu testes cegos na
  forma em que está, e uma versão emendada dele perdeu duas vezes. Melhorias entram nas etapas
  seguintes, nunca dentro dele.
- **Quem escreveu não confere.** O conferente da etapa 5 é um subagente novo, que não leu os
  relatos nem escreveu o parecer.
- **A conferência só corta e corrige.** Depois da etapa 4, nenhuma crítica nova entra.
- **Nada do processo aparece no parecer:** nem leitores, nem concordância entre revisores, nem
  modelos, nem arquivos.
- **Você coordena, não opina.** Não edite o conteúdo do parecer por conta própria, salvo para
  resolver o que `parecer.py checar` apontar.
- No Windows, Python é `py -3`. O script é `scripts/parecer.py`; use o caminho completo dele.

## Modelos e raciocínio

| Papel | Modelo | Raciocínio |
|---|---|---|
| Leitor Claude, e o Claude que substitui outro leitor | `fable` | `xhigh` |
| Redator (etapa 4) | `opus` (Opus 5.6 ou mais novo) | `xhigh` |
| Conferente (etapa 5) | `fable` (o Claude mais recente e mais capaz) | `xhigh` |
| Leitor Gemini | o Carbon mais recente | `xhigh`, ou o maior que o modelo aceitar |
| Leitor Codex | o Astra mais recente | `xhigh`, ou o maior que o modelo aceitar |

- Subagentes Claude: passe `model` e `effort` na ferramenta Agent, sempre, sem herdar os da
  sessão. `fable` e `opus` apontam para a versão mais recente disponível de cada família. Nunca use
  `fork`: ele herda o modelo da sessão.
- Peça a cada subagente Claude que termine a resposta a você (não o arquivo) com o ID do modelo
  que está usando. O ID vai para a nota da etapa 6.
- Gemini e Codex: descubra o modelo com `parecer.py modelo` logo antes de cada rodada (etapa 3).
  Não use de memória um nome de modelo.
- Modelo recusado ou indisponível: use o mais recente da mesma família; se não houver, o da
  sessão. O conferente nunca usa o mesmo modelo do redator, salvo se só houver um. Diga a troca na
  nota.

## 1. Sigilo: uma pergunta, antes de tudo

Manuscrito recebido para revisão costuma ser sigiloso, e várias revistas proíbem enviá-lo a
serviços de IA. Pergunte uma vez, antes de ler o arquivo:

> Este manuscrito pode ser enviado ao Gemini (Google) e ao Codex (OpenAI)?
> **Sim** (três leitores de fornecedores diferentes) · **Só Claude** (três leitores Claude)

Não pergunte se o usuário já disse isso no pedido ou se o artigo é público (preprint, artigo
publicado). Sem resposta clara, use só Claude. Nunca envie senhas, chaves ou tokens.

## 2. Preparar

```
py -3 -B <skill>/scripts/parecer.py preparar "ARTIGO.pdf" "PASTA"
```

`PASTA` é `parecer-<nome-curto>` ao lado do PDF, ou onde o usuário indicar. Use caminho curto e
sem espaços quando puder. O comando grava `paper.pdf`, `paper.txt` (texto por página),
`paginas/pNN.png` e `pedido-leitor.txt` (o pedido com os caminhos preenchidos). Se avisar que o
PDF tem pouco texto, diga isso ao usuário e siga: os leitores usarão as imagens.

## 3. Três leitores independentes, em paralelo

Os três recebem exatamente `pedido-leitor.txt` e não veem o trabalho uns dos outros.

- **Leitor Claude:** subagente novo (ferramenta Agent, `model: fable`, `effort: xhigh`), sem
  contexto. Peça que siga `pedido-leitor.txt`, leia só os arquivos listados nele e grave
  `PASTA/leitor-claude.md`.
- **Leitor Gemini e leitor Codex** (só com o "sim" da etapa 1 e com o UPO disponível), cada um
  na sua subpasta, somente leitura:
  ```
  cd PASTA/leitor-gemini
  read -r MODELO ESFORCO < <(py -3 -B <skill>/scripts/parecer.py modelo gemini | tr -d '\r')
  upo delegate gemini "$(cat ../pedido-leitor.txt)" --mode read --model "$MODELO" --effort "$ESFORCO" --timeout 2700 --purpose "revisao-paper: leitor independente" > registro.json 2>&1
  py -3 -B <skill>/scripts/parecer.py saida registro.json ../leitor-gemini.md
  ```
  O Codex é igual, trocando `gemini` por `codex`. Se a conta não for a padrão, passe
  `--conta NOME` em `modelo` e `--account NOME` em `delegate`. Se `modelo` avisar que a consulta
  falhou, ele devolve o último modelo conhecido: siga com ele e diga isso na nota. Use o comando
  completo do UPO informado no início da sessão. `parecer.py saida` mostra o modelo e o raciocínio
  de fato usados; anote-os para a nota. Para trocar modelo ou conta sem editar
  a skill, ponha em `~/.claude/skill-config/revisao-paper.json` as chaves
  `{"gemini": {"model": "...", "account": "..."}, "codex": {...}}`; sem elas, valem o modelo
  que o comando mostrou e a conta padrão do UPO. Passe o
  pedido como texto, não como `@arquivo` (o UPO recusa arquivo fora do projeto). Rode em segundo plano.
- **Leitor que faltar** (sem permissão, sem UPO, sem crédito, sem login, resposta vazia): troque
  por mais um subagente Claude novo (`fable`, `xhigh`), gravando `leitor-claude2.md`
  (e `leitor-claude3.md`). Não espere crédito voltar e não tente outra conta sem o usuário pedir. Anote quem leu de fato.

Siga com dois relatos se o terceiro falhar duas vezes. Com um relato só, pare e avise.

## 4. Unificar

Subagente novo (`model: opus`, `effort: xhigh`), sem contexto. Entregue a ele
`references/unificar.md` como instrução e a lista de arquivos que pode ler: `PASTA/pedido-leitor.txt`, `PASTA/paper.txt`, `PASTA/paginas/`, e os
relatos `PASTA/leitor-*.md`. Ele grava `PASTA/parecer-unificado.md` e
`PASTA/unificacao-notas.md`.

## 5. Conferir cada ponto contra o artigo

Outro subagente novo (`model: fable`, `effort: xhigh`), que não participou das etapas 3 e 4. Entregue
`references/conferir.md` como instrução e só estes arquivos: `PASTA/parecer-unificado.md`, `PASTA/paper.txt`,
`PASTA/paginas/`. Ele não vê os relatos nem as notas. Grava `PASTA/parecer.md` e
`PASTA/conferencia.md`.

Depois rode a checagem mecânica:

```
py -3 -B <skill>/scripts/parecer.py checar "PASTA/parecer.md" "PASTA/paper.txt"
```

- `ERRO` (seção ausente, veredito, marca de processo): corrija só a linha apontada e rode de novo.
- `AVISO` de citação não literal: abra o artigo. Se o trecho existe com outra grafia, corrija a
  citação para o texto exato. Se é citação de fonte externa, deixe e anote. Se não existe, tire
  as aspas ou o trecho.

Não entregue com `REPROVADO`.

## 6. Entregar

Escreva `PASTA/nota-ao-revisor.md`, em português, curta:

1. Quem leu (os três leitores de fato usados), quem unificou e quem conferiu, cada um com modelo e
   raciocínio, e se algum foi substituído ou trocou de modelo.
2. Números: pontos maiores e menores no parecer; quantos problemas o redator descartou; o que a
   conferência removeu, corrigiu e reescreveu (linha `TOTAIS` de `conferencia.md`).
3. **Confira antes de assinar:** cada afirmação marcada `EXTERNO` na conferência (depende de
   fonte que ninguém abriu nesta etapa), com o ponto onde está.
4. O que ficou de fora e pode interessar: os descartes de `unificacao-notas.md` que não foram
   por erro (baixo valor, repetição).

Na resposta ao usuário: o caminho de `parecer.md` e de `nota-ao-revisor.md`, os números do item 2
e os itens do item 3. Não cole o parecer inteiro na conversa. Diga que o texto é um rascunho
para ele revisar e assinar.

Se o usuário pedir o parecer em outro idioma, traduza `parecer.md` depois da checagem, sem
traduzir as citações do manuscrito, e grave `parecer-<idioma>.md`.

## Quando parar e avisar

- PDF ilegível ou que não é um manuscrito científico.
- Menos de dois relatos de leitores.
- O conferente remove mais da metade dos pontos maiores: o parecer não é confiável; mostre
  `conferencia.md` e pergunte se refaz.
