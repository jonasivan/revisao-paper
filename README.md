# revisao-paper

**Um revisor de artigos em que se possa confiar.** Skill para o Claude que lê o PDF de um manuscrito e entrega um parecer de revisão por pares pronto para o pesquisador conferir, ajustar e assinar.

Três leitores independentes, um redator que decide pela evidência e um conferente que checa cada afirmação contra o artigo.

> [!NOTE]
> **Quer entender a ideia desde o começo?** A [aula em 36 slides](docs/aula-revisao-paper.pdf) foi feita para autoestudo: conta o problema, os erros encontrados, a hipótese, a construção e os testes. Também em [PowerPoint](docs/aula-revisao-paper.pptx).

[![Capa da aula: Um revisor de artigos em que se possa confiar](docs/img/capa-aula.png)](docs/aula-revisao-paper.pdf)

## O problema

Peça a uma IA "revise este artigo" e ela devolve, em minutos, um texto fluente e seguro. O difícil é confiar nele. Ao estudar pareceres gerados por IA e compará-los com os de revisores humanos, seis problemas apareceram:

| | Problema | O que acontece |
|---|---|---|
| **P1** | Lacunas | Não aponta o que o estudo deixou de testar |
| **P2** | Falsos positivos | Pede algo que o artigo já traz |
| **P3** | Afirmação sem lastro | Usa trecho, página ou referência que não sustenta a crítica |
| **P4** | Figuras não vistas | Opina sobre a imagem lendo só a legenda |
| **P5** | Síntese falha | Perde bons achados ou repete o mesmo defeito em vários itens |
| **P6** | Autoaprovação | Quem escreveu diz que conferiu, e os erros continuam lá |

Cada etapa da skill existe para enfrentar pelo menos um deles.

## Como funciona

```mermaid
flowchart LR
    A[PDF do artigo] --> B[Preparo<br/>texto e imagem<br/>de cada página]
    B --> L1[Leitor 1]
    B --> L2[Leitor 2]
    B --> L3[Leitor 3]
    L1 --> R[Redator<br/>um parecer único]
    L2 --> R
    L3 --> R
    R --> C[Conferente<br/>checa cada ponto<br/>no artigo]
    C --> P[Parecer +<br/>nota ao revisor]
```

1. **Sigilo primeiro.** Antes de abrir o arquivo, a skill pergunta se o manuscrito pode ir a outros fornecedores de IA. Sem um "sim" claro, só o Claude lê.
2. **Preparo.** O texto é separado por página, e cada página vira imagem, para que as figuras sejam vistas de fato.
3. **Três leitores.** Cada um lê o artigo **inteiro**, com o mesmo pedido, sem ver o trabalho dos outros.
4. **Redator.** Junta os relatos e verifica cada achado no manuscrito. Concordância entre leitores não conta como prova.
5. **Conferente.** Não participou da escrita. Procura no artigo o apoio de cada afirmação e só pode corrigir ou cortar.
6. **Entrega.** O parecer sai em inglês, com uma nota em português sobre o que checar antes de assinar.

## Diferenciais

- **Repete a leitura em vez de dividir o artigo.** Muitos problemas só aparecem no cruzamento entre métodos, figuras e conclusão.
- **Quem escreve não confere.** A checagem é feita por outro agente, sem acesso aos relatos dos leitores.
- **Nada some em silêncio.** Os achados descartados ficam registrados, com o motivo.
- **Nenhum veredito editorial.** A skill não recomenda aceitar nem rejeitar. Essa decisão não é dela.
- **O pesquisador tem a palavra final.** Tudo o que depende de fonte externa vai para uma lista, para você verificar.

## O que os testes mostraram

A skill foi comparada, em julgamento cego, com outras formas de revisar o mesmo artigo público. A referência foi uma lista de **73 críticas escritas por revisores humanos** e publicadas pela revista. Os dois juízes não sabiam quem havia escrito cada parecer.

| Método | Escolha dos dois juízes | Críticas humanas cobertas (de 73) | Achados confirmados além dos humanos |
|---|:---:|:---:|:---:|
| **revisao-paper** | **1º e 1º** | 65 | **43** |
| Leitura dividida por seções, com o redator e o conferente desta skill | 2º e 2º | 67 | 37 |
| Um leitor só, com o mesmo pedido | 3º e 3º | 59 | 22 |
| Leitura dividida por seções, versão original | 4º e 4º | **68** | 36 |

- **Achar mais não bastou.** O método que mais encontrou problemas ficou em último na escolha dos juízes, por repetir críticas e tratar quase tudo como grave.
- **Conferir fez diferença.** Na rodada de teste, 362 afirmações foram checadas uma a uma e 17 foram corrigidas antes da entrega.
- **Menos tempo.** Cerca de 46 minutos, sem decisão manual no caminho. A leitura por seções levou cerca de 3 horas, mais a triagem à mão.

![Resultado final: ordem de escolha dos juízes e cobertura de cada método](docs/img/resultado-final.png)

**Alcance do teste.** Essa rodada usou um artigo, com dois leitores Claude e um Gemini, e os dois juízes eram um modelo Claude diferente do que escreveu os pareceres. A diferença de cobertura para o leitor único (65 a 59) teve p = 0,07. O próximo passo é repetir em um artigo novo. O caminho completo, com os artigos anteriores, está na [aula](docs/aula-revisao-paper.pdf).

## Instalação

A skill trabalha com vários agentes em paralelo, por isso foi feita para o [Claude Code](https://code.claude.com/docs/en/skills). Você precisa de Git, Python 3 e uma conta no Claude.

**1. Baixe a skill para a sua pasta de skills**

Windows (PowerShell):

```powershell
git clone https://github.com/jonasivan/revisao-paper "$HOME\.claude\skills\revisao-paper"
```

macOS ou Linux:

```bash
git clone https://github.com/jonasivan/revisao-paper ~/.claude/skills/revisao-paper
```

**2. Instale a biblioteca que lê o PDF**

```
py -3 -m pip install pymupdf
```

No macOS ou Linux, troque `py -3` por `python3`.

**3. Abra uma conversa nova no Claude Code** e digite `/revisao-paper`.

Só com o Claude, a skill já funciona: os três leitores são agentes Claude. Para ter leitores Gemini e Codex, é preciso também o plugin UPO, que não faz parte deste repositório.

## Uso

Entregue o PDF e peça:

```
/revisao-paper artigo.pdf
```

ou, em linguagem comum, "gere o parecer deste artigo". Saem dois arquivos:

| Arquivo | Para quem | Conteúdo |
|---|---|---|
| `parecer.md` | os autores | resumo, pontos fortes, pontos maiores e menores, avaliação de cada figura e tabela |
| `nota-ao-revisor.md` | você | quem leu, quantos pontos foram corrigidos e o que conferir antes de assinar |

> [!IMPORTANT]
> Manuscrito recebido para revisão costuma ser sigiloso, e várias revistas proíbem enviá-lo a serviços de IA. Confira a política da revista antes de usar. Para aprender, prefira artigos já publicados ou preprints.

## O que há no repositório

| Caminho | O que é |
|---|---|
| [`SKILL.md`](SKILL.md) | o roteiro que o Claude segue, etapa por etapa |
| [`references/prompt-leitor.md`](references/prompt-leitor.md) | o pedido que os três leitores recebem |
| [`references/unificar.md`](references/unificar.md) | as regras do redator |
| [`references/conferir.md`](references/conferir.md) | as regras do conferente |
| [`scripts/parecer.py`](scripts/parecer.py) | prepara o PDF e faz a checagem mecânica do parecer |
| [`tests/autoteste.py`](tests/autoteste.py) | testes automáticos do script |
| [`docs/`](docs) | a aula, em PDF e PowerPoint |

Mudanças de cada versão: [`CHANGELOG.md`](CHANGELOG.md).

## Licença

- **Skill** (instruções, código e testes): [MIT](LICENSE). Use, copie e modifique, mantendo o aviso de autoria.
- **Aula e imagens** (pasta `docs/`): [CC BY 4.0](docs/LICENSE.md). Compartilhe e adapte, dando o crédito.
