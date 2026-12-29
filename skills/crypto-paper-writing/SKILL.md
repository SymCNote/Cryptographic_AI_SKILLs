---
name: crypto-paper-writing
description: >-
  Assist with LaTeX project structuring, mathematical notation standardization,
  booktabs and grid table typesetting, standalone TikZ figure generation,
  English/Chinese technical expression polishing, revision diff tracking, and
  complexity/notation consistency self-checks for symmetric-key cryptanalysis
  manuscripts (LNCS, IACR CiC/ToSC, JoC, DCC, JCR/密码学报).
---

# Cryptanalysis LaTeX Typesetting, Polishing & Consistency Skill

Format, polish, typeset, and verify symmetric-key cryptography manuscripts in LaTeX so that notation, complexity derivations, declarative solver pseudocode, tables, and vector TikZ figures remain concise, mathematically transparent, and internally consistent across standard venues (`CRYPTO`, `EUROCRYPT`, `ASIACRYPT`, `ToSC`, `CiC`, `JoC`, `DCC`, and `密码学报`).

## Core Scope & Design Principles

1. **Modular LaTeX & Visual Engineering**:
   - Organize projects into clean multi-file chapter layouts (`00_Main` + `1_Introduction` .. `99_Appendix`) with unified semantic macros, `booktabs` summary tables, closed-grid step audit tables, and 4-channel orthogonal standalone TikZ attack figures.
2. **Comprehensive Symmetric-Key Domain Coverage**:
   - Maintain rigorous notation and sanity checks across **block / tweakable block ciphers & PRFs** (ID/IB, Exact 4-Wise & Retracing Boomerangs, CP-to-RKP conversion, WKR quasidifferential crossover, `What/When/How to Guess` automated key recovery, D-MITM/DS-MITM, List-Merging, Nonlinear Key Schedules & Key Structures, DL/RDL/IDL/DLCT, Spectral Puncturing & FWT Linear KR, Probabilistic Division Property & 2-Adic Divisibility, White-Box Neural-Translated Integrals, Oversized-Key Impossible Polytopic, `ZIP`/Parallel-Split/`ChiLow` constructions, Pairwise-Independence bounds) **and** **hash / sponge / AEAD / Rebound** constructions (PGV & Sponge MitM Preimage, Inbound `MitM-GnD` Rebound & Connector SAT Collisions, Conditional Cube Analysis), plus **《密码学报》(JCR)** bilingual formatting.
3. **Strict Literature Separation**:
   - When referencing recent (2025–2026) technical papers, extract **only** mathematical definitions, solver constraints, complexity formulas, and verification criteria; keep English and Chinese prose strictly grounded in classic, concise, equation-first technical style.

---

## Non-Negotiable Technical Standards

1. **Zero Fabrication & Exact Provenance**:
   - Never invent citation keys, DOIs, round counts, distinguisher probabilities, or complexity exponents ($2^x$).
   - Map every `\cite{...}` to a verified `.bib` entry. If missing, insert `% TODO_CITE: [description]` (or query `crypto-paper-search`). Mark uncomputed exponents explicitly as `\textcolor{red}{2^{\text{TBD}}}`.
2. **Concise, Direct Technical Expression**:
   - **Avoid Inflated Adjectives & Filler Rhetoric**: Never use *delve, tapestry, pivotal, testament, realm, metaphorical landscape, paramount, groundbreaking, revolutionary, shed light, vibrant, beacon, cornerstone, harness, orchestrate, unlock, head-on, through the lens of, bridge the gap, pave the way*.
   - **Avoid Cliché Sentence Patterns**:
     1. *Contrastive clichés*: Avoid *"This is not an artifact of X; rather, it originates from Y"*, *"It is not merely X, but Y"*, *"X is where the present work enters"*; state the concrete mathematical mechanism directly.
     2. *Trailing commentary participles*: Avoid ending sentences with `..., thereby enabling/underscoring/highlighting/demonstrating...`; use explicit `so that`, `which reduces $T_c$ by $2^{12}$`, or a separate sentence.
     3. *Mid-sentence em-dash (`—` / `---`) clutter & decorative triads*: Prefer parentheses `(\eg ...)` or commas/semicolons; avoid empty triads like *"systematic, scalable, and unified"*.
     4. *Throat-clearing openers*: Avoid *"At its core,"*, *"Crucially,"*, *"It is worth emphasizing that"*; use direct `"Note that"` or state the equation immediately.
   - **Preserve Clear Logical Connectors**: Use standard causal/sequential transitions (`Therefore,`, `However,`, `Consequently,`, `Specifically,`, `Subsequently,`, `In contrast,`, `Notably,`) without back-to-back repetition.
   - **Information Density**: Anchor every 40+ word paragraph to concrete mathematical objects, quantitative metrics ($2^{\dots}$), `\cite{...}`, or `Figure/Table/Section~\ref{...}`.
3. **LaTeX Source Hygiene**:
   - Place **one sentence per line** in `.tex` files for clean version-control diffs.
   - Wrap cipher names and attack acronyms in typewriter macros with `\xspace` (\eg `\deoxysbc`, `\skinny`, `\ib`), keeping generic inline phase names lowercase (`the guess-and-filter phase`, `the early-abort technique`).
   - Enforce 4-tier font layering: italic scalars ($r_b, m'_b, \epsilon$), bold vectors/polytopic $d$-differences ($\boldsymbol{\alpha}$), calligraphic totals/sets ($\mathcal{D}, \mathcal{Q}, \mathcal{K}$), sans-serif operations (`\mathsf{MC}`, `\Sbb`), and monospace solver variables/hex (`\mathtt{dX_r^c}`, `\mathtt{0x76}`).

---

## Operational Workflow

### Stage 1: Structure & Outline Planning
Confirm or infer before organizing `.tex` files:
1. **Manuscript Archetype**:
   - *Type A*: Unified Framework / `SAT/COP` or MILP Automatic Model
   - *Type B*: Single-Cipher Structural / Key-Schedule Optimization
   - *Type C*: Underlying Primitive $\rightarrow$ AEAD Mode Reduction
   - *Type D*: Specialized Symmetric-Key Topics (Automated `What/When/How to Guess` KR, Nonlinear KS & Key Structures, DL/RDL/IDL & Spectral Puncturing, Probabilistic Division Property / Divisibility / Translated Integrals, Oversized-Key Impossible Polytopic, Exact 4-Wise / Retracing Boomerangs & Quasidifferentials, `ZIP` / Parallel-Split / `ChiLow`, Hash/Sponge MitM & `MitM-GnD` Rebound/SAT Collisions, Pairwise-Independence Proofs, Short Technical Notes, Journal Expansions, 《密码学报》)
2. **Template Class**: Springer LNCS (`llncs`), IACR CiC/ToSC (`iacrcc` / `iacrtrans`), or Chinese Journal/Thesis (`密码学报` / `ctexbook`).
3. **Verified Parameters**: Target primitives, setting (`SK` / `RK` / `RTK` / `NR` / `NM`), round split, parameter tuple, and baseline SOTA metrics.

### Stage 2: Modular Typesetting & Polishing
Load only the reference module(s) relevant to the current task:
- **Sentence rhythm**: Target **20–24 words/sentence**; active `"we"` (~20–25%); period-terminated `\paragraph{Title.}` micro-headings.
- **4-Step Variant Progression & 3-Round Toy Example**: Present technical variants via `Bottleneck -> Structural change -> D/T/M impact -> 3-round Toy Example` (aligning text $\leftrightarrow$ algorithm lines $\leftrightarrow$ figure cell coordinates).
- **Delta Presentation**: Expand 1–2 primary applications in full (`Attack Parameters.` $\rightarrow$ `On \epsilon.` $\rightarrow$ `Complexity Analysis.`); present secondary variants via concise parameter deltas or `99_Appendix.tex`.

### Stage 3: Compilation & Self-Consistency Verification
1. Compile via `pdflatex` / `latexmk` when available to check undefined macros/citations and overfull boxes.
2. Run the verification checks in [pre-submission-checklist.md](./references/pre-submission-checklist.md) (Table 1 $\leftrightarrow$ text/appendix exponent sync, dual time/memory units, codebook/weak-key bounds, and `SetComment`/`ReviewVersion` build switches).

---

## Reference Router (Load On Demand)

- **Technical prose clarity, 8 core precision rules, `.tex` examples & phrasing upgrades**:
  $\rightarrow$ [references/academic-style-and-clarity.md](./references/academic-style-and-clarity.md)
- **Modular LaTeX file layout, preamble macros, `ReviewVersion`/`SetComment`, BibTeX keys**:
  $\rightarrow$ [references/latex-architecture.md](./references/latex-architecture.md)
  - Starter templates: [resources/main-template-llncs.tex](./resources/main-template-llncs.tex) | [resources/main-template-iacrcc.tex](./resources/main-template-iacrcc.tex)
- **Section organization blueprints & manuscript archetypes (Types A–H + switch proofs)**:
  $\rightarrow$ [references/section-blueprints.md](./references/section-blueprints.md)
- **Specialized symmetric-key genres & 《密码学报》(JCR) bilingual formatting**:
  $\rightarrow$ [references/specialized-domains-and-chinese-jcr.md](./references/specialized-domains-and-chinese-jcr.md)
- **Math notation, $T_0\text{--}T_4$ / List-Merging / ID-IB / DL / MitM formulas, CP/MILP pseudocode & tables**:
  $\rightarrow$ [references/math-algo-tables.md](./references/math-algo-tables.md)
- **Visual grammar, RGB palette, cell-wise/bit-wise/Sponge/DS-MITM/statistical TikZ specs**:
  $\rightarrow$ [references/figures-tikz-guide.md](./references/figures-tikz-guide.md)
  - Standalone TikZ templates: [resources/tikz-cellwise-attack-template.tex](./resources/tikz-cellwise-attack-template.tex) | [resources/tikz-kr-outline-template.tex](./resources/tikz-kr-outline-template.tex)
- **Bilingual academic phrasebank & standardized Chinese cryptanalysis terminology**:
  $\rightarrow$ [references/academic-phrasebank.md](./references/academic-phrasebank.md)
- **Revision diff tracking (`\rev{...}`), technical Q&A notes & 12-point soundness self-check**:
  $\rightarrow$ [references/revision-and-consistency-notes.md](./references/revision-and-consistency-notes.md)
- **Pre-submission consistency, domain soundness & typography checklist**:
  $\rightarrow$ [references/pre-submission-checklist.md](./references/pre-submission-checklist.md)

## Synergy with `crypto-paper-search`
When compiling **Table 1 (Summary of Results)** or checking prior round counts, complexity exponents, and BibTeX records, query `crypto-paper-search` against the local cache rather than relying on memory.
