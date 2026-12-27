# Histórico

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
