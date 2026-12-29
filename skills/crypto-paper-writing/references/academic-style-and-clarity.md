# Technical Prose Clarity, Precision Rules & Argumentation Structure

Empirically calibrated technical prose, structural logic, and precision rules for symmetric-key cryptanalysis manuscripts across `CRYPTO`, `EUROCRYPT`, `ASIACRYPT`, `ToSC`, `CiC`, `JoC`, and `DCC`.

---

## 1. Quantitative Technical Style Profile

```yaml
Active_Style_Profile:
  avg_sentence_length: "20–24 words (mix 10–14 word direct claims with 25–32 word conditional derivations; split sentences > 36 words)"
  one_sentence_per_line: "Enabled in .tex source (end each logical sentence with a newline)"
  active_we_ratio: "20%–26% of sentences use active first-person plural ('we propose', 'we obtain', 'we guess', 'we apply', 'we denote')"
  primary_transitions: "Explicit causal & sequential markers ('Therefore,', 'However,', 'Consequently,', 'Specifically,', 'Subsequently,', 'In contrast,', 'Notably,')"
  micro_signposting: "Heavy use of period-terminated \\paragraph{Title.} (or \\mypar{Title.}) to chunk technical prose every 1–3 paragraphs"
  epistemic_stance: "Direct, quantitative, engineering-driven; zero promotional adjectives; candid about limitations, solver boundaries, and non-improvements"
```

### Core Action Verbs After `"we"`
- **Framing & Contribution**: *propose, present, introduce, develop, conduct, revisit, reevaluate, explore, generalize, remove (artificial limitations)*
- **Mathematical Setup**: *denote, define, regard, treat, set, let, derive, formulate, incorporate, unify, partition*
- **Attack Execution**: *collect, guess, pre-guess, deduce, determine, construct, match, filter, discard, extract, obtain, achieve, extend, reduce*

---

## 2. Eight Core Technical Precision Rules

Apply every single rule before finalizing any section:

1. **No Double-Negative Probability Ambiguity**:
   - **NEVER** write *"an impossible differential $(\Delta x \nrightarrow \Delta y)$ with probability 1"*.
   - Write **either** *"an impossible differential $(\Delta x \nrightarrow \Delta y)$"* (no probability phrase) **or** *"a differential $(\Delta x \rightarrow \Delta y)$ with probability 0"*.
2. **Framework-Level Upfront Attribution**:
   - When summarizing a prior generic framework (\eg generic ID key recovery or `CRYPTO'23` D-MITM), formally cite it in the **opening lead sentence** of the subsection (*"A generic key-recovery framework for impossible differential attacks was formalized in~\cite{...}, whose skeleton proceeds as follows."*). Never start anonymously and bury *"According to~\cite{...}"* inside Step 1.
3. **`skeleton / outline` vs. `detailed` Pseudocode Framing**:
   - If an `Algorithm` block only displays high-level outer loops while detailed filtering steps live in prose, describe it as **`a high-level skeleton`** or **`an attack outline`**, never *"a detailed attack algorithm"*.
4. **Lowercase Inline Phase & Technique Names**:
   - Keep generic attack phases and techniques **lowercase** mid-sentence (`the guess-and-filter phase`, `the pair-generation step`, `the early-abort technique`, `impossible differential cryptanalysis`), never arbitrary Title Case (`Guess-and-Filter`) or `impossible difference attack`.
5. **Never Omit the Extraction / Guessing-Order Factor $\epsilon$**:
   - Never state bare lower-bound time formulas like $2^{|k_b\cup k_f|} N 2^{-(c_b+c_f)}$ unconditionally; always include the extraction/order factor $\epsilon$ (or order-dependent peak penalty $2^{d_\sigma}$), or explicitly state that $\epsilon = 1$ holds only as a theoretical lower bound under independent subkeys.
6. **Pseudocode–Complexity Isomorphism**:
   - The loop nesting inside `Algorithm X` **must match** the complexity equation derived in the text. Never write a naive full-key-guess outer loop in `Algorithm 1` while computing sequential early-abort / partial-guess complexity in prose.
7. **Zero Bare Hand-Waving Claims**:
   - Never write bare sentences like *"Subsequently, many improvements have been proposed."* Immediately instantiate 3–4 concrete named techniques with citations via `such as` / `including` (\eg *"including the early-abort technique~\cite{...}, state testing~\cite{...}, key bridging~\cite{...}, and meet-in-the-middle key recovery~\cite{...}"*).
8. **4-Step Variant Pedagogical Arc (`Why -> How -> Impact -> Toy Example`)**:
   - Before introducing a new attack variant, model refinement, or toy example, write 1–2 intuitive bridging paragraphs covering:
     1. **Why change** (what exact bottleneck dominates the baseline);
     2. **How to change** (the structural shift, \eg moving from full pre-guessing to partial pre-guessing or removing artificial CP-kernel restrictions);
     3. **Expected impact** (exact trade-off direction across $D_c, T_c, M_c$);
     4. **Concrete 3-round toy example** before any general notation wall.

### Seven Journal-Grade Refinement Rules (`ToSC` / `JoC` Standard)
1. **Restraint on `"Framework"` vs. `"Algorithm"`**: Do not overlabel a key-recovery procedure + search model as `"a framework"` when its core novelty is algorithmic; call it **`"a memory-efficient / generic key-recovery algorithm"`**.
2. **Unambiguous Dual Trade-Off Naming**: When presenting two complexity trade-offs on the same distinguisher/round count, never vaguely label one `"the attack with lower time complexity"`; name them **`"trading data for time"`** and **`"trading time for data"`**.
3. **3–5 Sentence Post-Application Strategy Recap**: Close every flagship cipher application with a short recap explaining *why* pre-guessing was or was not triggered (\eg *"Since $N < D$, no key bits are pre-guessed..."* vs. *"Since $D < N$, we pre-guess $k'_f$ so that at most $D$ pairs survive..."*), which extraction options ran, how the time/memory lower bound (`Property 1 / Property 2`) was attained, and why prior attacks had higher complexity.
4. **Explicit Manual vs. Automated Boundary**: Always state clearly which enhancements (\eg `multiples` or post-hoc memory ordering on lightweight ciphers) were applied analytically on top of the solver output rather than implying one-click code generation.
5. **Same-Page Mechanism Footnotes for Literature Audits**: Whenever the Introduction notes that prior memory or time complexities were *"either left unspecified, roughly approximated, or incorrectly estimated"*, attach a concise footnote on the same page explaining the exact omitted term (\eg omitted $2^{|k_b\cup k_f|}$ pair-oriented key-flag array or unordered duplicate-pair $P_S$ drop).
6. **`Rethinking` Diagnostics $\rightarrow$ `Core ideas.` Subsections**: End Section 2 (or open Section 3) with a short `Rethinking of Previous Attacks` subsection distilling 2–3 italicized structural bottlenecks, then open each new technical subsection with a 1-sentence bold **`Core ideas.`** anchor before formal equations or `Algorithm` blocks.
7. **Counterfactual Fair-Baseline Extrapolation & Paired Negative-Result Subsections**: When introducing a relaxed target parameter (\eg truncated digest $d=160$, known-plaintext RKP, or bounded data), proactively extrapolate what the best prior method achieves *under that exact parameter* (clearly marking analytical estimates vs. experiments); pair positive breakthroughs with an explicit negative-result subsection (*"Inapplicability to \aes-192"* / *"Negative Results on Other Ciphers"*).

---

## 3. Structural Argumentation Patterns

1. **1-to-1 Mirror Between `Motivations.` and `Our contributions.`**
   - Number or bullet 2–3 specific technical blind spots in `\paragraph{Motivations.}` (\eg overlooked key-schedule LFSR bridges, ignoring $\epsilon$ in one-step models, unmodeled state-test, artificial input-space restrictions).
   - Address those exact 2–3 blind spots in the same order in `\paragraph{Our contributions.}`, bolding the core technical hooks (`\textbf{state-test}`, `\textbf{automatically computes} $\epsilon$`, `\textbf{strong key bridges}`).
2. **Control-Variable & Progressive Baseline Auditing**
   - Before claiming a new highest-round attack from a unified model, first apply the new key-recovery algorithm/strategy to an **existing published distinguisher** (\eg 10-round `\deoxysbcsmall`, 20-round `\gift-64`, 12-round `\aes-256`)—or audit progressive intermediate baselines (`Naive -> Partial-Sum -> Early-Abort -> Proposed`)—so the exact net complexity gain attributable solely to the new technique is isolated.
3. **Stage-Balancing & Regime-Dichotomy Philosophy**
   - Frame key-recovery optimization around **balancing $T_0, T_1, T_2, T_3^1, T_3^2, T_4$** (or balancing preprocessing $2^{d+n_i}$ vs. online $2^{d+n_a}$ in cube attacks).
   - When comparing two competing paradigms (\eg MITM vs. classical KR, or Conditional Cube vs. Cube-like), explicitly map out the **parameter regime dichotomy** (key-to-block ratio $k/n$, or available degrees of freedom `DF` per column) and run one extra boundary experiment to show *where stopping is safe*.
4. **Intuition First via Clean Functional Contrasts**
   - Anchor reader intuition with clear technical pairs:
     - **outer part** vs. **inner part** (replacing rigid distinguisher boundaries);
     - **friendly key bits** vs. **unfriendly key bits** (explaining split-and-bunch);
     - **Strong Key Bridges** vs. local in-distinguisher cancellations;
     - **exact filters** vs. **compressed filters** (list-merging KR);
     - **pre-guessing before pair generation** vs. **guessing order after pair generation**.
5. **Candid Boundary, Postprocessing & Negative-Result Reporting**
   - Proactively explain where a method or linear solver reaches its boundary (\eg MILP cannot directly compute the exact algebraic rank of nonlinear/dependent key expressions, requiring a symbolic `BooleanPolynomialRing` rank postprocessing step to find *"almost optimal"* solutions; closed-form KR models do not rule out better list-merging attacks; FFT fails on `\gift` due to half-state key addition).

---

## 4. Reference `.tex` Anchors

### Anchor A — Opening `Motivations.` & `Our contributions.`
```latex
\paragraph{Motivations.}
Firstly, we highlight the following features of the tweakey schedule, which have received little attention and, to our best knowledge, have not been exploited in prior attacks:
\begin{itemize}
    \item \deoxysbc and \skinny-128 employ the same 8-bit LFSRs to update tweakey cells.
    These extremely lightweight LFSRs induce deterministic dependencies between subtweakeys separated by specific round offsets.
    \item \skinny-64 uses 4-bit LFSRs, whose period causes subtweakeys to reappear after 30 rounds.
\end{itemize}
We refer to these dependencies as \textit{Strong Key Bridges}.

Secondly, with respect to automatic search models for rectangle attacks, the existing approaches~\cite{...} unify the rectangle distinguisher and key recovery into a single model to enjoy global optimality.
However, these models neglect the time required for extracting unguessed key bits (typically denoted by $\epsilon$), assuming it to be negligible.
In practice, $\epsilon$ can be significant (\eg $2^{24}$), and ignoring it may result in overlooking optimal attacks.
```

### Anchor B — Introducing a 3-Round Toy Example
```latex
For clarity, we use three rounds of \deoxysbc as a toy example to illustrate our model.
Suppose these correspond to the final rounds of an attack and equivalent subtweakeys $\mathtt{EK = \sr^{-1} \circ \mc^{-1}(STK)}$ are employed instead.
Accordingly, the state transitions for the $r$-th round ($r \in \{6,7,8\}$) are given by $\mathtt{X_r \xrightarrow[\mathtt{AEK}]{\s} Y_r \stackrel{\sr}{\longrightarrow} Z_r \stackrel{\mc}{\longrightarrow} X_{r+1}}$, as depicted in Figure~\ref{fig:toycipher}.
The primary variables used in our model are summarized in Table~\ref{tab:var}; variables specific to the three critical components will be introduced in the respective subsections.
```

### Anchor C — Explaining Trade-offs & Complexity Balance
```latex
Our algorithm adopts a more general and efficient approach to manage the relationships between attack steps.
Compared to the previous attack, the time complexity of each step is balanced as much as possible by flexibly selecting the pre-guessed subkeys.
When $r_b$ is large, whether the $(n - r_f)$-bit ciphertext filter can be exploited early or not makes a significant difference.
In a nutshell, balancing the different components of the time complexity makes the attack substantially more efficient.
```

---

## 5. Concise Technical Phrasing & Word-Choice Upgrade Map

| Wordy / Ambiguous / Inflated Draft Pattern (Avoid) | Concise Top-Venue Technical Upgrade (Use) |
| :--- | :--- |
| *Impossible differential $(\alpha \nrightarrow \beta)$ with probability 1.* | *An impossible differential $(\alpha \nrightarrow \beta)$ [or: a differential $(\alpha \rightarrow \beta)$ with probability 0].* |
| *Impossible difference attack / on overage / become lager.* | *Impossible differential attack / on average / become larger.* |
| *Subsequently, many improvements have been proposed.* | *Subsequently, several key-recovery enhancements have been introduced, including early abort~\cite{...}, state testing~\cite{...}, and key bridging~\cite{...}.* |
| *Limited by the piece space, the full version is on eprint.* | *Due to space constraints, full details are deferred to the full version~\cite{...}.* |
| *There are none bit / non-guessed any subkey bits.* | *No subkey bits are pre-guessed (\ie $m'_b = m'_f = 0$).* |
| *Combining with X is also a worthwhile work.* | *Integrating X into the \ib model is therefore a natural and promising direction.* |
| *The consensus is well-recognized that...* | *It is well known that the optimal distinguisher does not necessarily yield the best key-recovery attack.* |
| *Calculate $\Delta X$, the is 1 solution according the property...* | *Given $Y_{11}[5]$, $\Delta X_{11}[5]$ is uniquely determined by the differential property of the \aes \Sbb.* |
| *The time complexity is a trade-off as much as possible.* | *The time complexities of individual steps are balanced as closely as possible.* |
| *Data time complexity / $2^{131}$ and $2^{307}$, receptively.* | *Data complexity / $2^{131}$ and $2^{307}$, respectively.* |
| *Our groundbreaking framework revolutionizes cryptanalysis...* | *Our method reduces the time complexity of the 14-round attack by a factor exceeding $2^{27}$ (Table~\ref{tab:Results}).* |
| *This gain is not an artifact of parameter tuning; rather, it originates from high-dimensional filtering, thereby unlocking new regimes.* | *This improvement comes from filtering $d$-differences jointly across the target bytes, reducing the data complexity from $2^{64}$ to $2^{24}$.* |
| *At its core, our systematic, scalable, and unified methodology bridges the gap between X and Y—shedding light on Z.* | *We combine X and Y in a single CP model to evaluate Z directly.* |
| *No low-data KP attack is known; this is where the present work enters, leveraging F to orchestrate key recovery.* | *To mount a low-data KP attack, we apply F to recover the outer subkeys on both sides of the distinguisher.* |
| *在当今密码学飞速发展的背景下，X 展现出强大的潜力，并非仅仅是 A，更是通往 B 的桥梁。* | *现有工作多集中于 A，尚未给出针对 B 的低数据复杂度攻击；本文利用 X 构造了 [轮数] 轮密钥恢复方法。* |
