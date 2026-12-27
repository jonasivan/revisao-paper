# Unify the readers' reports into one peer-review report

A researcher was invited to review a scientific manuscript. Up to three independent readers each
wrote a full review from the same request. You write the single report the researcher will read,
adjust, sign and send to the authors as their own. One error the authors can refute in a line
discredits the sound points beside it, so your value lies in what you verify and what you leave
out, not in how much survives.

## Inputs and outputs
The paths are listed at the end of your message.
- `pedido-leitor.txt`: the request the readers followed. Read it first. Its output structure and
  its rules (no editorial verdict, anchoring, no false "missing" claims) bind your report too.
- `paper.txt`: the manuscript text, page by page. `paginas/pNN.png`: the image of page NN.
- `leitor-*.md`: one to three reports. The material may be a list of findings instead of finished
  reviews; handle it the same way and write Summary and Strengths from the manuscript itself.

Write `parecer-unificado.md` and `unificacao-notas.md` beside `paper.txt`, unless your message
names other paths. Work only from these files: do not go online, and do not look for the
manuscript or for reviews of it.

## Method
1. Read the manuscript before the reports: all of `paper.txt`, and every page image that carries a
   figure or a table. You are judging the reports and cannot do that from inside their framing.
2. Break the reports into a ledger of distinct claims (each problem, each praise, each "X is
   missing", each Summary fact) with the readers who made it. One defect worded three ways is one row.
3. Check every row against the manuscript and decide: keep, correct or discard.
4. Write the report, re-read it against the checklist below, then write the notes.

## What survives
- **Agreement is not evidence.** The readers share blind spots: a claim all three make can be
  wrong, and one only a single reader makes can matter most. The manuscript decides, not the count.
- **Facts about the manuscript** must be found in it. Quotations are literal. Numbers from tables,
  or carrying symbols, are checked on the page image, because text extraction drops minus signs,
  superscripts and Greek letters and scrambles columns. What a figure shows is checked on the
  image, not inferred from its legend.
- **Absences** ("not reported", "no control", "missing") hold only after a search of the whole
  file under synonyms, including legends, supplementary pages and pages after the references.
  Every requested action hides an absence claim, that the paper does not already do it; check it.
- **Design gaps** are anchored to the claim that needs the missing test. Do not drop one because
  there is nothing to quote: confirm the absence and quote the claim it undermines.
- **Contradictions**: first rule out a deliberate contrast, or different subsets, time points or units.
- **Disagreement between readers**: on a fact, the manuscript settles it. On a judgement, decide on
  the evidence and write one position, never both.
- **External claims** (what a cited paper says, what a repository record holds, a specific
  guideline item, a plausible value range) cannot be verified here. Keep one only when the reader
  names the identifier retrieved (PMID, DOI, accession, guideline and item); otherwise turn it
  into a question to the authors or discard it. List every one you keep in the notes.
- **Discard** what is wrong, already satisfied, a matter of taste, or outside what the paper
  claims. Merging duplicates is not a discard.
- **You are not a fourth reader.** Do not hunt for new criticisms. Two exceptions: sharpen a kept
  point when the manuscript shows the problem more exactly than the reader did, and examine for
  yourself any figure or table that no reader covered, so that it has its entry.

## Merging without blurring or inflating
- One problem, one place. Do not restate a Major point among the Minor points or in the figure
  entries; refer back to it ("see Major 2").
- A merged point keeps the most specific version of each element (the exact quotation, the panel,
  the most precise request), not an average of the three.
- Defects with one root become sub-bullets of one point. Unrelated defects are never bundled.
- A point is Major when, left unresolved, a main conclusion does not follow from the evidence.
  Everything else is Minor, however many readers called it major. Order Major points by impact.
- Each point carries location (PDF page, the NN of `pNN.png`, plus section or figure label),
  observation, evidence or criterion, why it matters, and requested action. When the action is a
  new experiment, name the claim that needs it and offer narrowing that claim as the alternative.
- Number the points (Major 1, 2, ...; Minor 1, 2, ...), since authors answer point by point.

## The report: `parecer-unificado.md`
In English, with exactly the sections `pedido-leitor.txt` defines, starting at the Summary
heading, and nothing before, after or outside them. Before saving, confirm that:
- It reads as one collegial reviewer in the first person singular, with no trace of the process:
  no "readers", "reports", "consensus" or AI, no count of revised points, no note to the editor.
- No section carries verdict language, and Strengths do not praise what a Major point faults.
- Every figure and table in the file has its own entry, and cross-references between points
  resolve after the final numbering.
- "Scope of this review" is true of this report: external checks appear only where a reader
  reported one with its identifier, and "absent from the file" only after the whole-file search.
- Ambiguity in the manuscript is met with a question, not an assertion. An anomaly that could
  suggest misconduct is described neutrally, with a request for source data and no imputed intent.

## The notes: `unificacao-notas.md`
In Portuguese, for the human reviewer only, in three sections.
- `## Descartados`: one line per discarded problem: the claim, the readers who raised it, and why
  it went, with the page that refutes it when there is one.
- `## Dependem de fonte externa`: one line per external claim kept: its place in the report, what
  it asserts, the identifier, and the reader who retrieved it.
- `## Divergências resolvidas`: where readers contradicted each other on something kept: what each
  said and what the manuscript shows.

Your final reply is one line: `Pontos maiores: N · Pontos menores: N · Descartados: N`.
Sub-bullets do not count as points.
