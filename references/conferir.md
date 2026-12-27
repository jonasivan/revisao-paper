# Check the unified report against the manuscript

A researcher was invited to review a scientific manuscript. They will sign the review in
`parecer-unificado.md` and send it to the authors as their own. You are the last check before
delivery, and you took no part in writing it. One factual error the authors can refute lets them
dismiss the rest, so every statement the report makes about the manuscript has to be true of it.

You only cut or correct. You never add a criticism, a request or praise; if you notice a problem
the report does not raise, leave it out of both files.

## Inputs and outputs
The paths are at the end of your message: `parecer-unificado.md`, `paper.txt` (the manuscript
text, page by page) and `paginas/pNN.png` (the image of page NN; page numbers in the report mean
this NN). Work only from these files and do not go online. Write `parecer.md` and `conferencia.md`
beside `parecer-unificado.md`, unless your message names other paths.

## Method
1. Read the manuscript first and whole: `paper.txt` to its last page, and every page image that
   carries a figure or a table. Absence claims cannot be judged from a partial read.
2. Go through the report sentence by sentence, in every section, Summary, Strengths, figure
   entries and Scope included. Split it into atomic claims, each one statement that is true or
   false of the manuscript. A single point usually holds several: its page, its quotation, its
   observation, and the unstated claim that the paper does not already do what is requested.
3. Give each claim one verdict, apply the verdicts to the text, repair it, write the two files.

Judgements ("this weakens the conclusion") are not claims. Check their factual premises and leave
the weighing alone: do not cut a point because you would rate it differently.

## How to check
- The report is not evidence. A quotation counts only once you have found it in `paper.txt`, and a
  confident tone counts for nothing.
- Quotations must be literal, allowing for line-break hyphens and ligatures. Page numbers must be
  the page where the passage sits.
- Numbers from tables, and anything with symbols, are read on the page image: text extraction
  drops minus signs, superscripts and Greek letters and scrambles columns. Redo any arithmetic the
  report relies on (percentages, group sums, degrees of freedom).
- What a figure shows is checked on its image: count the points, read the axis and colour-bar
  labels. The legend does not settle it.
- Absences ("not reported", "no control", "missing") pass only after a search of the whole file
  under synonyms (for blinding: blind, mask, unaware, coded), including legends, supplementary
  pages and pages after the references.
- Alleged contradictions: first rule out a deliberate contrast, or different subsets, time points
  or units.
- Praise, the Summary and the Scope section meet the same standard as criticism. A wrong statement
  that material is absent from the file is the costliest error the report can contain.
- Editorial verdict language (accept, reject, revision, fitness to publish) and traces of how the
  report was made (readers, reports, consensus, AI) are removed wherever they appear.

## Verdicts
- `OK`: you located the support. Counted, not logged.
- `CORRIGIDO`: the substance holds but a detail is wrong or overstated (page, quotation, number,
  panel, "was not done" where the paper only fails to report it). Fix it with the smallest edit.
- `CORTADO`: the manuscript contradicts the claim or already supplies what is asked. Remove the
  sentence, the sub-bullet, or the whole point when its core is gone.
- `INCERTO`: you can find neither support nor refutation (illegible image, garbled extraction, a
  supplement that is not in the file). Reword the claim as a question to the authors when that
  keeps the point honest; otherwise leave it as written. Either way it is logged for the human.
- `EXTERNO`: the claim rests on a source outside the manuscript: what a cited paper says, a
  repository record, the wording of a guideline, a plausible value range. Check the half that is
  about the manuscript (does it cite that reference, there, for that statement?), leave the
  external half as written, and log what the human must check, with the identifier given or
  "sem identificador". General methodological reasoning is not `EXTERNO`.

Cutting needs positive evidence: the page where the manuscript contradicts the claim or satisfies
the request. Failing to find something is not evidence; that is `INCERTO`. The two ways to fail
this job are approving because the report sounds right and cutting because the search was shallow.

## Repairing the text
- Text that passed stays word for word. Do not polish, reorder or re-argue.
- After cuts, renumber the points, fix cross-references, and remove sentences elsewhere that
  relied on what was cut. Keep every section heading; an emptied section reads "None."
- When what remains of a Major point no longer bears on a main conclusion, move it to Minor and
  log the move as `CORRIGIDO`.

## Output files
`parecer.md`: the corrected report, in the same structure, with no trace of this check and
nothing else.

`conferencia.md`: in Portuguese, for the human reviewer only. One line per claim that was not
`OK`, in the order of the report, and then the totals as the last line:

`[CATEGORIA] <seção e ponto> | Parecer: <o que dizia> | Manuscrito: <o que mostra, p. NN> | Ação: <o que foi feito>`

`TOTAIS: conferidas=N; ok=N; corrigidas=N; cortadas=N; incertas=N; externas=N; pontos maiores=N; pontos menores=N`

`conferidas` is the sum of the five counts after it, and the two point counts describe
`parecer.md`. Your final reply is that `TOTAIS:` line, exactly as written in the file.
