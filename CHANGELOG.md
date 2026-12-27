# Histórico

## 0.2.0 — 27/12/2026

- A skill passou a se chamar `revisao-paper` (antes, `parecer-artigo`), nos textos, no comando e
  no arquivo de endereço. As etapas e as regras de revisão não mudaram.
- Ela substitui a skill antiga de mesmo nome, retirada de uso, que também corrigia o manuscrito.
- Modelo e raciocínio de cada papel ficaram gravados na skill, todos em `xhigh`: leitor Claude e
  conferente no Fable, redator no Opus, Gemini no Carbon e Codex no Astra. Antes,
  os subagentes Claude herdavam a sessão, e o Gemini e o Codex, o padrão do UPO.
- `parecer.py modelo` consulta, antes de cada rodada, o modelo mais recente do Astra e do Carbon e o
  maior raciocínio que ele aceita, até `xhigh`.
- `parecer.py saida` mostra o modelo e o raciocínio usados, e a nota ao revisor passa a trazê-los.
- Resposta curta de um leitor deixou de ser relatada como falta de crédito.
- As regras fixas citam as etapas certas do redator e do conferente.
- A descrição passou a reconhecer também "revise esse paper", "faça o peer review" e pedidos
  parecidos.

## 0.1.0 — 27/12/2026

Primeira versão. Três leitores independentes com o mesmo pedido, unificação por um
redator e conferência de cada ponto contra o artigo. O pedido dos leitores é o PROMPT-OTIMIZADO
de 23/12/2026, sem alteração.

Ajustes feitos no mesmo dia, depois da primeira rodada completa em um artigo de teste:

- As regras do redator (`references/unificar.md`) e do conferente (`references/conferir.md`) foram
  escritas por um subagente que não viu nenhum julgamento anterior.
- `parecer.py saida` separa o fecho que o UPO acrescenta à resposta do Gemini e do Codex.
- `parecer.py checar` passou a ler aspas retas por parágrafo, a contar pontos no formato
  "Major 1." e a recusar menções ao coordenador e aos arquivos de trabalho.
