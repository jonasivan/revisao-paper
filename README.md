# parecer-artigo

Skill do Claude que gera o parecer de revisão por pares de um manuscrito, para o revisor ler,
ajustar e enviar aos autores.

1. Três leitores independentes leem o artigo com o mesmo pedido (`references/prompt-leitor.md`).
2. Um redator unifica os relatos em um parecer só (`references/unificar.md`).
3. Um conferente checa cada ponto contra o artigo e só corta ou corrige (`references/conferir.md`).
4. `scripts/parecer.py checar` confere seções, citações literais e palavras proibidas.

Uso: entregue o PDF e peça `/parecer-artigo`. Teste: `py -3 -B tests/autoteste.py`.

Depende de Python 3 e PyMuPDF. Os leitores Gemini e Codex dependem do plugin UPO; sem ele, os
três leitores são subagentes Claude.
