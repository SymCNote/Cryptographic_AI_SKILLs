# Manuscript Revision Tracking, Technical Q&A Formatting & Soundness Self-Check

Practical guidelines for organizing concise author clarifications (`CRYPTO / EUROCRYPT / ASIACRYPT / ToSC / CiC`), tracking LaTeX revision diffs (`\rev{...}`), and running a comprehensive 12-point mathematical soundness check on a manuscript.

---

## Part I: Organizing Technical Clarifications & Revision Responses

### 1. Three-Pass Technical Clarification Workflow
When organizing technical responses to referee questions based on author-verified results:
1. **Triage Matrix (Chinese Summary)**: Group all raised points into *(A) Shared Cross-Question Technical Points*, *(B) Mathematical Clarifications & Complexity Recalculations*, *(C) Scope & Baseline Positioning*, and *(D) Minor Typos/Editorial Fixes*. Flag any number or claim requiring user verification before writing `ANS:`.
2. **Focus & Scope Pruning**: Strip every tangential analogy or untested cipher claim that could introduce unnecessary ambiguity. Every sentence must directly address the question with exact numbers.
3. **Polished English Response + Budget Check**: Output the formatted English response and report word/character counts against portal limits.

### 2. Two Standard Response Layouts

#### Layout A — Ultra-Compact `Bullet + ANS:` Format (`EC` / `ToSC` Standard, $\le 600\text{--}800$ words)
Best for tight character limits. Sweep minor typos into the 1-line closing pledge and dedicate 95% of space to prioritized `Questions/Clarifications` and factual misunderstandings:

```text
We thank all the referees for their helpful comments and will address them all. Below, we reply to selected technical points.

To Referee A:
1. [Crisp 1-line summary of Point 1]
ANS: [2–5 direct, quantitative sentences.]
2. [Crisp 1-line summary of Point 2]
ANS: [Yes. Thank you for pointing out this typo. We will correct it in the revised manuscript. Equation (X) already uses the exact data complexity, so this typo does not affect subsequent results.]

To Referee B:
1. [Crisp 1-line summary of Point 1]
ANS: [Direct technical distinction / theoretical lower-bound comparison.]

Finally, we will correct all minor typos and improve the presentation in the revised version.
```

#### Layout B — Cross-Question Grouped Format (`AC` Standard, when 2+ referees share a major point)
When multiple sets of questions ask about the same core topic (\eg code availability, key-schedule handling, or model details), open with **`To Referee A and C:`** after the 1-line thank-you so it is answered once with concrete manuscript cell counts (\eg *"42 involved cells reduce to $42 - 14 = 28$ information cells via `Key bridging`..."*) and an anonymized repository link, followed by individual points.

---

### 3. Seven Quantitative Clarification Patterns

1. **On-the-Spot Quantitative Recalculation (Zero Hand-Waving)**:
   - If asked about `memory accesses vs. encryptions`, `SNR / success probability`, or `alternative column patterns`, compute and report the exact exponent delta directly in `ANS:`:
     - *"We agree and will report complexities directly in memory accesses. Without converting memory accesses to encryptions, the 14-round complexities increase by $2^{7.8}$ and $2^{1.4}$, with no impact on other attacks where $T_3$ is non-dominant."*
     - *Realistic Memory-Cost Models (`2022`)*: When discussing $\sqrt{M}$ Expensive-Memory (`EM`) or VLSI Area-Time (`AT`) penalties (or $T_{\text{wall}} < 2^\kappa / M$), distinguish **L1/L2-cache-resident / sequential parity-array scans** (which enjoy $O(1)$ amortized cost even under `AT` pipelined broadcast, justifying $1\;\mathsf{MA} \approx 1$ \Sbb lookup) from **random probes into $2^{80+}$ tables** (for which a low-memory TMTO operating point should be offered).
     - *"Applying split-and-bunch reduces the SNR by $2^8$ on \deoxys-384; since the resulting SNR remains high, the success probability is $0.97$ by the normal order-statistic formula~\cite{...}."*
2. **Typo Admission + Instant Downstream Verification**:
   - When a display formula contains a typo, acknowledge it concisely and verify whether downstream numbers hold:
     - *"Yes. Thank you for pointing out this typo. We will correct it in the revised manuscript. Equation~(1) already uses the exact data complexity, so this typo does not affect any subsequent attack complexities."* *(Always verify the arithmetic before confirming non-impact.)*
3. **Clarifying Algorithmic Scope via Axis Shift, Subsumption, or Lower Bounds**:
   - *Axis Shift*: *"Flexible pre-guessing was previously introduced to optimize **time** via quartet filtering in rectangle attacks, whereas its time gain in ID attacks is often limited. Our work adapts pre-guessing primarily for **memory** optimization without sacrificing optimal time complexity."*
   - *Subsumption + New Configurations*: *"Our algorithm includes the 4 existing strategies as special cases and covers 5 previously unconsidered partial pre-guessing configurations (Figure~8), balancing the step complexities across all parameter ranges."*
   - *Provable Lower Bound*: *"Memory complexity is lower-bounded by $\min\{D,\; N + \min\{D, 2^{r_b}\}\}$. While this bound is not always simultaneously attainable with optimal time, every attack in Table~1 attains it except `\skinny-n-2n`."*
4. **Clarifying Key-Schedule & Code Modules Calmly**:
   - Avoid defensive phrasing; state concrete manuscript evidence:
     - *"All four applications account for the key schedule via the `Key bridging` module (and `keyBridge` in our code): for `\craft`, guessing $16 - 6 = 10$ cells deterministically derives 6 bridged cells..."*
5. **Distinguishing Core Technique from Related Concepts (`MiF`, `GnD`, `Truncated DC`)**:
   - Use sharp 2-sentence contrasts on **determinism vs. probability** or **lossless vs. lossy**:
     - *"Both `GnD` and `split-and-bunch` guess selected bits; however, `GnD` deterministically deduces unknown variables without losing information, whereas `split-and-bunch` trades a controlled SNR reduction for a smaller guessing space."*
     - *"Unlike classical truncated differential attacks, probabilistic and deterministic propagations may interleave within $E_{\text{out}}$ while the inner distinguisher retains fixed concrete differences."*
6. **Transparent Solver & Code Scope**:
   - Clarify runtime CLI parameters vs. static `.dzn`/`.mzn` files; be candid about cell-wise vs. bit-wise scalability, heuristic instantiation passes, and multi-day runtimes at high rounds; provide an anonymized link when possible.
7. **Cluster `EDP` Validation & Time–Data Endpoint Framing (`ToSC'25–'26`)**:
   - *Cluster `Key-as-Data` Check*: If individual trails in a truncated/D-MITM cluster fail under the key schedule, evaluate `Key-as-Data` exact `EDP`—even when $>50\%$ of trails have $\mathrm{EDP}=0$, positive cross-round correlations among surviving trails can **preserve or increase** total cluster `EDP`.
   - *Time–Data Spectrum & Counterfactual Extrapolation*: Frame minimal-data KP vs. full-codebook CC as **opposite ends of the same structural decomposition's Time–Data spectrum** (multi-metric incommensurability), and give an explicit **counterfactual baseline extrapolation** showing what prior methods cost under the exact same digest/data constraint.

---

## Part II: Revision Tracking (`ToSC / CiC` & Journal Revisions)

1. **Toggleable Revision Highlighting in `.tex`**:
   - Keep modular chapter files (`1_Introduction.tex` .. `99_Appendix.tex`) during revision and add a clean diff switch in `main.tex`:
     ```latex
     \newboolean{ShowRev}
     \setboolean{ShowRev}{true} % set false for final camera-ready upload
     \newcommand{\rev}[1]{\ifthenelse{\boolean{ShowRev}}{\textcolor{blue}{#1}}{#1}}
     ```
2. **Point-by-Point Revision Changelog**:
   - Structure each item as: **`[Comment X.Y]`** $\rightarrow$ **`Response:`** *(concise explanation)* $\rightarrow$ **`Changes in Manuscript:`** (*"Updated Equation (4) in Section 3.2 (p. 7) and added verification remarks in Appendix A.2 (p. 24)."*).
3. **Final Camera-Ready Cleanup**:
   - Flip `SetComment` and `ShowRev` to `false`; synchronize `\begin{abstract}` and `\begin{textabstract}` in `iacrcc`; replace anonymized repo URLs with the public GitHub repository; populate `\addfunding`, `orcid`, and `ror`; flatten `\input{...}` into a single `main.tex` only if the portal mandates single-file upload.

---

## Part III: Structured Technical Soundness & Manuscript Verification

### 1. Five-Part Technical Assessment Structure
1. **Scope Summary (1 neutral paragraph)**: Target primitives, attack setting (`SK/RK/RTK/NR/NM`), distinguisher rounds/probabilities, key-recovery rounds/complexities, and modeling approach.
2. **SOTA Positioning Check (1–2 paragraphs)**: Distinguish *best result within a specific attack family (\eg ID/IB)* from *best overall cryptanalytic result on the cipher across all attack families*, noting which derivations were verified step by step.
3. **Major Mathematical & Soundness Checks**: Numbered technical items (`1.`, `2.`, `3.`) checked against the 12-point matrix below.
4. **Page/Line Notation & Typography Audit**: Specific `Page X, Line Y / Below Fig. Z:` pointers paired with concrete drop-in rewrites: `Suggestion (Page 9, Line 14): "..." ==> "..."`.
5. **Open Technical Verification Questions (2–4 items)**: Exact mathematical or experimental checks needed to confirm edge cases.

### 2. Twelve-Point Cryptanalysis Soundness Matrix
Check every manuscript against these 12 high-frequency failure modes:
1. **Core Focus & Technique Attribution Ambiguity**: Does Section 1 clearly separate *new distinguishers*, *a new key-recovery algorithm*, and *a new automated model*? Does it avoid conflating *applying an existing technique* (\eg State Test or clustering) with *improving the technique itself*, or blurring *trail clustering* vs. *probabilistic extension (PE)*?
2. **Value vs. Difference Symbol & Font Drift**: Check every equation and paragraph below trail figures for missing `\Delta` / `\nabla` (\eg `W_9[10]` instead of `\Delta W_9[10]`, `\Delta K_0 \parallel K_1` instead of `\Delta K_0 \parallel \Delta K_1`, inconsistent uppercase `D` vs. lowercase `d`, font drift, or self-canceling typos like `\Delta X_1[2] = \Delta X_1[2] \oplus \Delta W_0[10]`).
3. **Round-Index Shift & Text $\leftrightarrow$ Figure Mismatch**: Check whether an outer/middle round (\eg $R_4$) was absorbed into the distinguisher while still reusing the probability of a shorter $R_5\text{--}R_{13}$ distinguisher. Verify boundary states across figures, duplicate input/output rows in trail tables, low-contrast colors, and undefined glyphs (`ART` vs. `ATK`).
4. **$\log_2$ vs. Linear Factor & Truncation Side-Effect Bugs**: Audit every probability/complexity drop for **linear-vs-$\log_2$ confusion** (dividing by $6$ reduces the exponent by $\log_2 6 \approx 2.58$ bits, NOT $6$ bits). Verify that truncating active differences properly accounts for the resulting **increase in involved key bits $k$**.
5. **Complexity Arithmetic & Unit Fairness**: Do all terms $T_0 \dots T_4$ sum properly in non-log space? Is $T_c \ge D_c$? Does memory $M_c$ include data/pair storage ($\ge \min\{D, N+\min\{D, 2^{r_b}\}\}$)? Are memory accesses (`MA`) fairly reported alongside encryptions near the exhaustive-search boundary?
6. **Codebook, Tweak & Weak-Key Baselines**: Single-key $D \le 2^n, T_c < 2^k$; beyond-codebook RTK $D \le 2^{n+t}, T_c < 2^{\mathcal{K}-t-\log_2 rk}$ with same-base-tweakey quartet binding; weak-key $T_c < 2^{\kappa - \dim W}$; nonlinear black-box key-schedule completion cost accounted for.
7. **Middle-Switch & Connectivity Table Soundness**: No raw `DBCT = 0` claims for 2-round IB without `DBCT* / iUBCT / 4-state SAT / 4-Wise` verification; no local `DLCT = 0` claims for fixed-key `ZCDL` without exact mix-basis verification; no single-layer independent BCT multiplication across correlated multi-round switches; no outer $\Delta=0$ value-dependency omission in `DATF`.
8. **Tweakey Cancellation Rank & DoF Exhaustion**: In multi-tweakey (`TK2/TK3/TK4`) cancellations, check MDS separation bounds ($\text{Rank}+1$) and available degrees of freedom before claiming extra cancellations.
9. **Statistical, WKR Crossover & Multiple-Testing Assumptions (`ToSC'25–'26`, `2026`)**:
   - Fixed-key vs. key-averaged/offset-sampled probability space precision; **middle-layer Full Diffusion Length** check (`Ascon` 1-round `DLCT` collapse) and **per-key sample floor $N_{\text{per-key}} \ge c_0 q^{-2}$** ($c_0\ge 8$, `int32/fp64` only—never multi-key medians or `fp16` Tensor Cores);
   - **WKR Breakdown Crossover $p_R^* \approx 2^{-n}/\bar{p}_G$** (convexity of $\phi_\tau$ for $\tau\ge 2$), 1-round-only **Differential Factors**, base-key $(K_0,K'_0)$ **vote deduction** in `Key Structures`, and **class-size-weighted stage-2 verification** $\sum_c m_c \Pr(A_c) \approx \alpha 2^\kappa$ (never $\alpha N_c$);
   - **No signed quasidifferential threshold truncation** (causes negative probabilities); **key-wise averaging of concave multi-trial detection** $1-(1-p_K)^m$; **hypergeometric** random-permutation baselines, **no multiplying dependent cosets/masks**, and **full-search-family union-bound correction** $|\mathcal{H}|$.
10. **Positive (`SAT`) vs. Negative (`UNSAT`) Solver & 2026 Automated-KR Checks**:
    - Distinguish negative (`UNSAT` infeasibility) ID/DP models from positive (`SAT` contradiction-propagation) models (4-wise vs. 3-wise IBD; feasible DP trail = *method-specific limit* only; MILP divisibility must read **certified solver lower bounds**, and SAT model counting must **project onto start input $x$**).
    - **Automated KR Traps (`AutoKR`, `ToSC'25–'26`)**: (i) **Outer $\Delta=0$ inactive S-boxes** in round 1 still require key guesses if their output *values* feed active S-boxes in round 2 (`Serpent` trap) or create nonlinear state cross-terms $k_0(y_3+1)$ (`GIFT-64` DL); (ii) **Never apply nonlinear KS equations directly to independent-round-key representatives** (`PRESENT-80` 67-bit trap); (iii) Check Gaussian rank of cycle-connected hypercube filters ($4s-2$ vs $4s$), lift $\bmod 2^v$ $d$-dim FWHT to $\bmod 2^{v+d}$, invert `Spectral Puncturing` covariance *after* puncturing ($\Omega_B^{-1}$), prove $\mathrm{Act}(\Lambda^f)\cap\mathrm{KeyDep}(\Lambda^b)=\emptyset$ in `ZIP` integrals, and include **verifiable hex witnesses** whenever distinguishing/collision cost $\le 2^{45}$.
11. **Baseline Fairness, Query Caps & Comparable Distinguishers**: Verify per-tweak $q_t$ and total $q$ query caps separately; never mix keyless inside-out internal-state distinguishers with black-box input-diff distinguishers in Table 1; verify CP-to-RKP trail optimality reversal and uniform $P_S$ / `MA` units.
12. **Objective Tone & Drop-In Rewrites**: Focus strictly on mathematical and presentation precision (`Page X, Line Y`), pairing every issue with concrete `Suggestion: "..." ==> "..."` rewrites.
