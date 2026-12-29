# Modular LaTeX Project Architecture & Macro Standards

Standardized multi-file LaTeX engineering layout for symmetric-key cryptanalysis manuscripts (`LNCS`, `iacrcc`, `iacrtrans`).

---

## 1. Directory & Multi-File Chapter Split

Structure new LaTeX projects into flat, number-prefixed chapter files so individual sections can be toggled via `\input{...}` during editing and revision:

```text
paper-root/
├── main.tex                       # (or 00_Main.tex) Preamble, macros, metadata, abstract, \input assembly
├── 1_Introduction.tex             # Background, Motivations, Contributions, Table 1, Organization
├── 2_Preliminary.tex              # Cipher/attack preliminaries, unified Notations + outline figure
├── 3_Methods.tex                  # Core theoretical findings / generic key-recovery algorithms
├── 4_Model.tex                    # Automatic CP / MILP model (Toy example + Variables + Constraints + Objective)
├── 5_Application.tex              # Flagship cipher applications (or shell file \input-ing 5-1_Deoxys.tex, etc.)
├── 6_Discussion_Conclusion.tex    # Technical discussions, limitations, design feedback, conclusion, acknowledgements
├── 99_Appendix.tex                # Starts with \appendix; component tables (LFSRs) + secondary round/cipher attacks
├── figs/                          # All vector .pdf figures (+ standalone TikZ .tex sources if complex)
├── abbrev0.bib                    # (or abbrev3.bib) Standard IACR venue abbreviations
└── mybib.bib                      # Project-specific DBLP BibTeX database
```

### Multi-Target Application Shell Pattern
When 3+ distinct cipher families are analyzed in parallel, keep `5_Application.tex` as a short introductory shell that dispatches sub-files:
```latex
\section{Applications}\label{sec:application}
To demonstrate the effectiveness of our approach, we apply it to \deoxysbc, \skinny, and \aes.
\input{5-1_Deoxys}
\input{5-2_SKINNY}
\input{5-3_AES}
```

### Conference vs. ePrint Full-Version Toggle
Maintain a single codebase for both the page-limited conference submission and the ePrint full version:
- Introduce `\newboolean{FullVersion}` in `main.tex`.
- When `FullVersion` is `false`, branch out `\input{99_Appendix}` and cite `\cite[Appendix~B.1]{fullversion}` while keeping `% Section~\ref{sec:deoxys384_13r}` right beside it in source comments for full-version restoration.
- For final single-file camera-ready upload (when required by publisher portals), flatten `\input{...}` files only at final packaging, add author `orcid` / affiliation `ror`, avoid negative `\vspace{-8mm}` hacks, and place `\FloatBarrier` at appendix section boundaries.

---

## 2. Standard Macro System (De-Duplicated Clean Convention)

Import each package **once** in `main.tex`. Starter files are provided in [main-template-llncs.tex](../resources/main-template-llncs.tex) and [main-template-iacrcc.tex](../resources/main-template-iacrcc.tex).

### Mandatory Semantic Macros
1. **Latin Abbreviations (with trailing comma on `\ie` and `\eg`, plus `\xspace`)**:
   ```latex
   \newcommand{\ie}{\textit{i.e.},\xspace}
   \newcommand{\eg}{\textit{e.g.},\xspace}
   \newcommand{\etal}{\textit{et al.}\xspace}
   ```
2. **Cipher Names & Attack Acronyms (Monospace `\texttt` + `\xspace`)**:
   ```latex
   \newcommand{\aes}{\texttt{AES}\xspace}
   \newcommand{\deoxys}{\texttt{Deoxys}\xspace}
   \newcommand{\deoxysbc}{\texttt{Deoxys-BC}\xspace}
   \newcommand{\deoxysbcsmall}{\texttt{Deoxys-BC-256}\xspace}
   \newcommand{\deoxysbcbig}{\texttt{Deoxys-BC-384}\xspace}
   \newcommand{\skinny}{\texttt{SKINNY}\xspace}
   \newcommand{\skinnyev}{\texttt{SKINNYe\,v2}\xspace}
   \newcommand{\joltikbc}{\texttt{Joltik-BC}\xspace}
   \newcommand{\gift}{\texttt{GIFT}\xspace}
   \newcommand{\craft}{\texttt{CRAFT}\xspace}
   \newcommand{\tweakey}{\texttt{TWEAKEY}\xspace}
   \newcommand{\stk}{\texttt{STK}\xspace}
   \newcommand{\ib}{\texttt{IB}\xspace}
   \newcommand{\id}{\texttt{ID}\xspace}
   \newcommand{\ibm}{\texttt{IBM}\xspace}
   \newcommand{\mitm}{\texttt{MITM}\xspace}
   ```
   *(Never double-wrap `\texttt{\deoxysbcsmall}`.)*

3. **Round Operations (Sans-Serif `\mathsf`)**:
   ```latex
   \newcommand{\AK}{\ensuremath{\mathsf{AddRoundKey}}\xspace}
   \newcommand{\ATK}{\ensuremath{\mathsf{AddRoundTweakey}}\xspace}
   \newcommand{\SB}{\ensuremath{\mathsf{SubBytes}}\xspace}
   \newcommand{\SC}{\ensuremath{\mathsf{SubCells}}\xspace}
   \newcommand{\SR}{\ensuremath{\mathsf{ShiftRows}}\xspace}
   \newcommand{\MC}{\ensuremath{\mathsf{MixColumns}}\xspace}
   \newcommand{\AC}{\ensuremath{\mathsf{AddConstants}}\xspace}
   \newcommand{\Sbb}{\ensuremath{\mathsf{S\text{-}box}}\xspace}
   ```

4. **Inline TikZ State-Color Legend Cells (Exact RGB Sync with Figures)**:
   ```latex
   \definecolor{fixkey}{RGB}{0, 255, 0}       % bright green: fixed nonzero subtweakey diff
   \definecolor{fixstate}{RGB}{48, 180, 255}  % azure blue: fixed nonzero state diff
   \definecolor{truncated}{RGB}{172, 172, 180}% neutral gray: arbitrary nonzero diff
   \newcommand{\zrcell}{\relax\tikz{\draw[solid, fill=white, scale=0.2] (0,0) rectangle (1,1);}\xspace}
   \newcommand{\fscell}{\relax\tikz{\draw[solid, fill=fixstate, scale=0.2] (0,0) rectangle (1,1);}\xspace}
   \newcommand{\fkcell}{\relax\tikz{\draw[solid, fill=fixkey, scale=0.2] (0,0) rectangle (1,1);}\xspace}
   \newcommand{\ttcell}{\relax\tikz{\draw[solid, fill=truncated, scale=0.2] (0,0) rectangle (1,1);}\xspace}
   ```

---

## 3. Collaboration & Review Switches

Equip `main.tex` with two boolean switches:
1. **`SetComment`**: Toggles color-coded co-author inline notes (`\NoteA{...}`, `\NoteB{...}`, `\NoteC{...}`). Set to `false` (and inspect captions/footnotes for stray notes) before submission.
2. **`ReviewVersion`** (for double-blind LNCS submissions):
   - Anonymizes `\author{}` and `\institute{}` (and switches code URLs to an anonymized repository);
   - Enables `lineno` with the AMS math environment patch (`\patchBothAmsMathEnvironmentsForLineno`) so `align` and `equation` blocks preserve surrounding line numbers.

---

## 4. Cross-References & BibTeX Conventions

- **Consistent Cross-Reference Prefixes**: Enforce one convention per manuscript (`Section~\ref{sec:...}`, `Figure~\ref{fig:...}`, `Table~\ref{tab:...}`, `Algorithm~\ref{alg:...}`, `Equation~\eqref{eq:...}`, `Appendix~\ref{app:...}`; or abbreviated `Sect.~` / `Fig.~` for tight LNCS limits—never mix randomly).
- **BibTeX Key Naming Pattern**:
  - Format: `<VenueAbbr><YY>_<TopicKeyword>` (\eg `EC24_ProbExt`, `AC22_OptRect`, `ToSC24_IB`, `C23_DMITM`) or standard DBLP keys (`DBLP:conf/eurocrypt/...`).
  - Pair `mybib.bib` with IACR's `abbrev0.bib` / `abbrev3.bib` and protect capitalization inside `.bib` titles with braces: `{Deoxys-BC}`, `{SKINNYe}`, `{MILP}`, `{AES}`.
