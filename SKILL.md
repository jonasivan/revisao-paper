---
name: parecer-artigo
description: Gera o parecer de revisão por pares que o revisor envia aos autores, a partir do PDF de um manuscrito. Três leitores independentes leem o artigo com o mesmo pedido, um redator unifica os relatos em um parecer só e um conferente checa cada ponto contra o artigo antes da entrega. Use quando o usuário entregar um artigo e pedir "/parecer-artigo", "gere o parecer deste artigo", "faça o parecer para os autores", "fui convidado para revisar este manuscrito" ou "monte o relatório do revisor". NÃO use para corrigir o manuscrito, responder a uma revisão recebida, revisar tese, projeto de fomento ou código, nem para só resumir um PDF.
---

# Parecer de artigo

Entrada: o PDF de um manuscrito. Saída: `parecer.md`, em inglês, pronto para o revisor ler,
ajustar e enviar aos autores, e `nota-ao-revisor.md`, em português, com o que conferir antes
de assinar.

O revisor humano assina. Você nunca decide por ele aceitar ou rejeitar, e o parecer nunca traz
veredito editorial.

## Regras fixas

- **O pedido dos leitores não se edita.** `references/prompt-leitor.md` venceu testes cegos na
  forma em que está, e uma versão emendada dele perdeu duas vezes. Melhorias entram nas etapas
  seguintes, nunca dentro dele.
- **Quem escreveu não confere.** O conferente da etapa 4 é um subagente novo, que não leu os
  relatos nem escreveu o parecer.
- **A conferência só corta e corrige.** Depois da etapa 3, nenhuma crítica nova entra.
- **Nada do processo aparece no parecer:** nem leitores, nem concordância entre revisores, nem
  modelos, nem arquivos.
- **Você coordena, não opina.** Não edite o conteúdo do parecer por conta própria, salvo para
  resolver o que `parecer.py checar` apontar.
- No Windows, Python é `py -3`. O script é `scripts/parecer.py`; use o caminho completo dele.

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

- **Leitor Claude:** subagente novo (ferramenta Agent), sem contexto. Peça que siga
  `pedido-leitor.txt`, leia só os arquivos listados nele e grave `PASTA/leitor-claude.md`.
- **Leitor Gemini e leitor Codex** (só com o "sim" da etapa 1 e com o UPO disponível), cada um
  na sua subpasta, somente leitura:
  ```
  cd PASTA/leitor-gemini && upo delegate gemini "$(cat ../pedido-leitor.txt)" --mode read --effort xhigh --timeout 2700 --purpose "parecer-artigo: leitor independente" > registro.json 2>&1
  py -3 -B <skill>/scripts/parecer.py saida registro.json ../leitor-gemini.md
  ```
  O Codex é igual, trocando `gemini` por `codex`. Use o comando completo do UPO informado no
  início da sessão. Modelo e conta: os de `~/.claude/skill-config/parecer-artigo.json`, se o
  arquivo existir (`{"gemini": {"model": "...", "account": "..."}, "codex": {...}}`); senão, os
  padrões do UPO. Passe o pedido como texto, não como `@arquivo` (o UPO recusa arquivo fora do
  projeto). Rode em segundo plano.
- **Leitor que faltar** (sem permissão, sem UPO, sem crédito, sem login, resposta vazia): troque
  por mais um subagente Claude novo, gravando `leitor-claude2.md` (e `leitor-claude3.md`). Não
  espere crédito voltar e não tente outra conta sem o usuário pedir. Anote quem leu de fato.

Siga com dois relatos se o terceiro falhar duas vezes. Com um relato só, pare e avise.

## 4. Unificar

Subagente novo, sem contexto. Entregue a ele `references/unificar.md` como instrução e a lista
de arquivos que pode ler: `PASTA/pedido-leitor.txt`, `PASTA/paper.txt`, `PASTA/paginas/`, e os
relatos `PASTA/leitor-*.md`. Ele grava `PASTA/parecer-unificado.md` e
`PASTA/unificacao-notas.md`.

## 5. Conferir cada ponto contra o artigo

Outro subagente novo, que não participou das etapas 3 e 4. Entregue `references/conferir.md`
como instrução e só estes arquivos: `PASTA/parecer-unificado.md`, `PASTA/paper.txt`,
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

1. Quem leu (os três leitores de fato usados) e se algum foi substituído.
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
