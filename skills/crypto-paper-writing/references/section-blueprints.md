# Section-by-Section & Manuscript-Type Blueprints

Complete section-organization blueprints across primary and specialized symmetric-key cryptanalysis manuscript types.

---

## Part I: Universal Section Structure

### 1. Abstract (~160–220 words, 4-Step Funnel)
1. **Anchor (1–2 sentences)**: Origin/importance of the target primitive or attack paradigm (\eg *"At ASIACRYPT 2022, ... / Standardized in ISO/IEC ..."*).
2. **Core Proposal (2–3 sentences)**: What is discovered or built—explicitly naming the components (\eg *"In this paper, we present two generic key-recovery algorithms and a CP/MILP-based automatic search model..."*) and its conceptual edge (*"treats the distinguisher and the extended outer parts as an integrated entity"*).
3. **Target Scope (1 sentence)**: *"Applying our method to \deoxysbc, \joltikbc, and \skinnyev yields several improved cryptanalytic results."*
4. **Quantified Highlights (2–3 sentences)**: Lead with `"a 15-round attack"` or `"narrowing the security margin to..."`, followed by `"reduce the time complexity by factors exceeding $2^{27}$ and $2^{12}$, respectively."`
   *(Note: For `iacrcc.cls`, keep `\begin{abstract}` and `\begin{textabstract}` synchronized, using plain ASCII/Unicode math in `textabstract` if required by metadata parsers.)*

### 2. Section 1: Introduction
- **Technical Lineage (2–4 paragraphs)**:
  - Open with cryptanalytic significance or primitive family context (never start paragraph 1 by reciting bit-level S-box tables).
  - Trace the two converging threads chronologically (\eg Thread A: distinguisher advances like BCT/DBCT$^*$/MILP; Thread B: key-recovery advances like generic guessing, D-MITM, state-test) up to the immediate bottleneck.
- **`\paragraph{Motivations.}`**:
  - Present 2–3 crisp, numbered or bulleted research gaps/questions. Every motivation must map 1-to-1 to a contribution below.
- **`\paragraph{Our contributions.}`**:
  - Optional high-level architecture box figure (`IB_framework.pdf`) for multi-component pipelines.
  - Itemize methodological/modeling novelties (bolding the key technical hooks).
  - Summarize practical impact across target ciphers, immediately referencing **Table 1 (Master Summary of Cryptanalytic Results)** placed on page 2/3, with all column notations explained in the caption or linking paragraph.
  - Include design feedback (if applicable, \eg LFSR vs. $GF(2^8)$ multiplication), repository link (`\url{https://github.com/...}`), and full-version pointer if LNCS-abridged.
- **`\paragraph{Organization.}`**:
  - Single compact paragraph routing `Section~\ref{...}` through `Section~\ref{...}`.

### 3. Section 2: Preliminaries
- Keep strictly lean—include only definitions and properties actually used later.
- Pair side-by-side conceptual diagrams (`subfigure`: \eg Boomerang vs. Sandwich, or Classical vs. MITM) where helpful.
- Dedicate a unified **`\subsection{Notations}`** (or summary notation table) defining $E = E_f \circ E_d \circ E_b$, $(r_b, r_f, c_b, c_f, k_b, k_f, m_b, m_f)$, pre-guessed $(k'_b, m'_b, c'_b)$, and remaining $(k^*_b, m^*_b, c^*_b)$, paired with the clean black-and-gray outline figure (`outline_kr.pdf`).

---

## Part II: Primary Manuscript Archetypes

### Archetype A — Holistic Key-Recovery & Automatic Model Paper
- **Section 3 (Core Theory / Generic Key-Recovery Algorithms)**:
  - Derive shared invariants first (\eg `\paragraph{Data Complexity.}` & quartet count $\mathcal{Q}$, highlighting why local distinguisher optimization can be globally suboptimal).
  - For each generic algorithm:
    1. *Motivation / Setting*;
    2. *Algorithm Description* (`algorithm2e` box with `[linesnumbered,ruled,vlined]` or structured `[1.] -> [(a)] -> [[i]]` steps);
    3. *Complexities* (`Data`, `Time` decomposed into $T_0 \dots T_4$, `Memory`);
    4. *Comparison / Theoretical Lower Bound* (\eg `Property 1/2` + side-by-side comparison table of $T_1, T_2$ differences + strategy-coverage diagram `algo.pdf`).
- **Section 4 (Automatic CP / MILP Search Model)**:
  - Open by listing all modeled components via `\begin{description}` (`Distinguisher.`, `Probabilistic extension.`, `State test.`, `Key guessing strategy.`, `$\epsilon$ calculation.`, `Key bridging.`).
  - **Introduce a unified 3-round Toy Example** (\eg 3 rounds of `\deoxysbc` $E_f$) + **Main Variable Dictionary Table** (`Variables | Domain | Representation | Coverage`).
  - Present each sub-model (`Differential/Value Propagation`, `Contradiction`, `State Test`, `Guess-and-Determine / \epsilon Calculation`, `Key Bridging`) by pairing **declarative CP `algorithm2e` blocks** (or paired `cases`) with progressive toy figures (`toy_overview` $\rightarrow$ `toy_statetest` $\rightarrow$ `toy_epsilon` $\rightarrow$ `toy_KB`), explicitly referencing algorithm lines and toy cell coordinates.
  - **`\subsection{Elasticizing the Model}` & `\subsection{Objective Function}`**: Explain configurable switches (`FlagST`, staged bounds, hierarchical multi-objective `Tc > Dc > Mc`, or two-stage solving that fixes optimal time within $+0.01\text{ bit}$ to run a secondary memory-minimization pass) and report real solver runtime reduction (\eg $>20\text{h} \rightarrow <1\text{h}$ on CPU model/threads).
  - *(Optional `UNSAT -> SAT/COP` & All-in-One Enhancements)*:
    - Contrast legacy two-step solvers that detect distinguishers via **`UNSAT` under fixed boundaries** (which cannot attach a key-recovery objective) against unified **`SAT/COP` optimization** incorporating meeting-point contradiction constraints (`CSP_M` / `CSP_TK`).
    - When modeling movable non-round-aligned boundaries, include a short upfront proof that boundary placement leaves data $D$ and candidate pairs $N$ invariant, highlight *"shorter cores"* + never-verified outer S-boxes, and add a **Subsumption Mapping Table** showing how classical guess-and-filter, MITM, and GCDA/GCRA emerge as special step-assignment points $\sigma$.
  - *(5-Step Blueprint for New Algebraic Switch / Connectivity Tables — `BDT`, `UBCT`, `DBCT*`, `iUBCT`, `DLCT`)*:
    1. **Zero-Interaction Topological Lemma**: Prove $\Pr[E_m]=1$ whenever forward diffusion of active $\beta$ cells has zero interaction with backward diffusion of active $\gamma$ cells (illustrate with a multi-round free switch, \eg 4-round `\skinny`).
    2. **Minimal 2-Round Hex Counterexample**: Exhibit an explicit 2-round hex example where single-layer tables (`BCT > 0`, `DDT > 0`) appear compatible individually, yet zero state value $x \in \mathbb{F}_2^n$ satisfies both layers simultaneously.
    3. **Formal Definition, $O(2^{2n})$ Bucket Algorithm & 3 Degeneration Identities**: Anchor the new table back to `DDT` and `BCT` via marginal/slice identities and prove its uniformity bound.
    4. **Active-Overlap Case Taxonomy (`Case a / b / c`)**: Classify layers by whether upper/lower active S-boxes overlap, summing over internal sub-characteristics ($\sum_i p_{1,i}p_{2,i}$) when both layers overlap.
    5. **Isolated $E_m$ Experimental Verification**: Strip $E_b, E_f$ and report exact `# random key quartets x data pairs` alongside `average hits / pairs = 2^{-x}`.
- **Section 5 (Applications)**:
  - Start with an **Ablation Study Table** (`on/off` switches quantifying each new component's impact) or a **Control-Variable Baseline Revisited** (applying the new KR algorithm to a prior distinguisher). When attacking 5+ ciphers, add an **Internal Mechanism Summary Table** (`Algorithm | Parameters | Improvements | Complexity`) alongside Table 1.
  - Present 1–2 flagship attacks in full using the **4-Module Attack Pipeline**:
    1. Trail/Attack overview + full-width vector figure;
    2. `\paragraph{Attack Parameters.}` (full tuple + beyond-full-codebook tweak/structure accounting if applicable);
    3. `\paragraph{On $\epsilon$.}` (numbered step-by-step deduction or a Precomputation / Guess-and-Filter Table, converting S-box lookups/memory accesses to $\frac{1}{R \cdot N_S}$ full-round encryptions);
    4. `\paragraph{Complexity Analysis.}` (explicit $D_c$, $M_c$, aligned $T_0 \dots T_4$, final $T_c$ in both encryptions and memory accesses, followed by a **3–5 sentence Strategy Recap Paragraph** explaining why pre-guessing / Option 1 vs. 2 was chosen and whether theoretical lower bounds `Property 1 / 2` are reached). When directly improving a specific published attack, pair `\paragraph{Recall on X-round attack in [Ref].}` immediately before `\paragraph{Improved X-round attack.}`.
  - Defer remaining cipher variants/rounds to `99_Appendix.tex` using the exact same 4-module pipeline.
- **Section 6 (Discussion & Conclusion)**:
  - Address technical subtleties in dedicated subsections (beyond-full-codebook constraints, tweak-relation subtleties, why alternative techniques like multiple distinguishers or probabilistic extensions were omitted, generalization to other attacks).
  - Concise single-paragraph Conclusion + `\paragraph{Acknowledgements.}`.

### Archetype B — Single-Cipher Deep Structural Optimization
1. **Introduction**: Narrow funnel to the target cipher's standardization impact (\eg NIST LWC finalist primitive) $\rightarrow$ full cross-attack SOTA Table 1 $\rightarrow$ longitudinal evolution of the target attack (23r $\rightarrow$ 24r $\rightarrow$ 25r $\rightarrow$ 26r) $\rightarrow$ pinpoint phase imbalance & bit-wise complexity $\rightarrow$ candid paragraph distinguishing concurrent work.
2. **Preliminaries**: Target cipher specification (S-box table, bit permutation table, key schedule) + generic KR parameter dictionary + **explicitly lock the reused distinguisher** (declaring focus is strictly on optimal key recovery).
3. **New Attack (~60% of paper)**:
   - *Structural Mining*: Tabulate full extended differential + **Cross-Round Key Reuse Mapping Table** (bold = involved bits, color = shared master-key bits across $E_b \leftrightarrow E_f$) $\rightarrow$ distill 2 core observations.
   - *Dedicated Model*: Variable table + compact minimax model (`T >= T_s, MINIMIZE T`) + full bit-level attack figure (`draw_main.tex`).
   - *Step-by-Step Procedure*: 3-level nested `enumerate` tracking set sizes at every sub-step.
   - *Dual-Method Complexity Analysis*: Transparently compare **Guess-and-filter** vs. **Pre-constructed hash tables** (with explicit `Key : Value` hash index rows), reporting both `enc.` and `m.a.`, plus updated numbers under alternative distinguisher probabilities.
4. **Conclusion & Ultra-Compact ~14-Page `ToSC` Structural Variant**:
   - Summarize bit-wise key-reuse gains + proactively address related-key cryptanalysis relevance when designers only claim single-key security.
   - *(14-Page `ToSC` Variant)*: `1. Intro` (2.5p, multi-metric incommensurability + KP threat + Table 1) $\rightarrow$ `2. Preliminaries` (1p) $\rightarrow$ `3. Structural Decomposition` (1.5p, two-color split figure + 2-round decomposition table) $\rightarrow$ `4. Attack & Link to Prior Work` (5.5p, showing prior full-codebook CC and minimal-data $D=\lceil K/n\rceil$ KP are **opposite ends of the same decomposition's Time–Data trade-off**) $\rightarrow$ `5. Generic Rank-Tree Search` (1p) $\rightarrow$ `6. Negative Results on Other Ciphers` (1.5p) $\rightarrow$ `7. Conclusion & Patch Advice` (0.5p).

### Archetype C — Underlying Primitive $\rightarrow$ Upper-Layer AEAD Mode
Use the **4-Step Mode-to-Primitive Reduction**:
1. **Scope Upfront in Intro**: State explicitly in Contributions and Table 1 footnotes which phase of the AEAD mode is targeted (\eg *"targeted at the message processing phase"*), preventing confusion with tag forgery.
2. **Plant Constraints in Preliminaries**: When specifying the AEAD mode, highlight (i) the unknown masking state (\eg 64-bit $L$ in GIFT-COFB or $\Delta$ in HyENA) and (ii) the designer's IND-CPA data limit (\eg $D \le 2^{64}$).
3. **Visual Anchor & Visibility Reduction**: In the application opening paragraph, point to the pastel-pink highlighted $E_K$ block in the mode diagram and reduce the interface in 1–2 sentences (\eg known lower 64-bit input + full 128-bit output, subject to $D \le 2^{64}$).
4. **Seamless Primitive Reuse**: Immediately switch back to the underlying block cipher's standard state/subkey notation ($X_r, Y_r, Z_r, RK_r$) and execute the generic algorithm (using full prose for the 1st target, a compact Step-by-Step Table for the 2nd target, and Appendix placement for the 3rd).

---

## Part III: Auxiliary Archetypes

### Archetype D — Theoretical / Fixed-Key / Quasidifferential / Provable Bounds
Follow the **5-Step Theoretical Narrative**:
1. **Pinpoint the Consensus Crack**: Acknowledge why classical assumptions (Markov / stochastic equivalence) make search tractable, then show an exact mathematical or empirical breakdown (\eg $\mathbb{E}[1/p_{\mathbf{k}}] \neq 1/\mathbb{E}[p_{\mathbf{k}}]$ or negative probabilities in truncated QDCs).
2. **Analogy Scaffolding**: Anchor new mathematical objects to familiar ones (\eg QDTM $\leftrightarrow$ linear correlation matrices).
3. **Hand-Calculable Walkthrough**: Demonstrate on 2-round DES or a 2-nibble 3-round toy cipher before general theorems.
4. **Dual-Track Proofs + Sanity Checks**: Keep 4–8 line insightful proofs in main text, move heavy bit-level algebra to appendices, add geometric intuition diagrams, and immediately check degenerate cases ($u=v=0 \Rightarrow \text{DDT}$).
5. **Experimental Verification, Exact-Rational Proofs + Constructive Close**:
   - Validate statistical claims on reduced-round slices using **RTX 4090 bitsliced GPU verification** ($2^{33}\text{--}2^{37}$ enc/s; sample $N_{\text{per-key}} \ge c_0 q^{-2}$ with $c_0 \ge 8$ **per fixed key** across 100–1000 random master keys, reporting $\mu \pm \sigma$ and **Wilson score CIs**—never take medians of under-sampled multi-key runs!). Pair invalidated trails with **rectified attacks** or new search constraints.
   - For computer-assisted provable bounds (\eg 8r/10r/40r `\aes` MEDPD & pairwise independence, `EC'26` / `2026`), decompose $D^S = P + R$ into orthogonal activity/residual subspaces, retain common-source Weyl–Gram moments, and evaluate all finite recurrences in **exact rational arithmetic** (replacing square roots with rational ceiling $\mathrm{rt}(x)^2 \ge x$ at scale $\Lambda_{\text{rt}}=2^{320}$ verified by integer cross-multiplication, zero floating-point rounding).

### Archetype E — Automated Tool / Solver Benchmark Paper
Follow the **6-Part Industrial Tool Structure**:
1. *Intro*: Manual analysis is tedious and error-prone $\rightarrow$ **decoupling formulation from resolution** $\rightarrow$ Summary Table + repository URL on page 2.
2. *Preliminaries + Running Toy Cipher*: One 16-bit 4-S-box toy cipher carried across every optimization subsection.
3. *Encoding & Pruning Justification*: Justify encoding choices via **LP-relaxation tightness** (concrete fractional counterexample + runtime delta), **SAT clause width / zero-new-variable reuse**, or **CP `table` vs. `intension` memory trade-off** & **integer-domain objective preservation**.
4. *Dedicated `Parameters and Limitations` Subsection*: Document input format, upper/lower bound approximations for unsupported nonlinear key schedules, and fast heuristic vs. exact optimal modes.
5. *Benchmark & Dual Verification*: Specify exact CPU, thread policy, solver versions, Quick vs. Slow tests (`> 24h` timeouts), manual step-by-step verification (`verified by hand`), and strict `UNSATISFIABLE` scope disclaimers (*under model assumptions*).
6. *Conclusion & Open Problems*: Roadmap toward joint distinguisher + key-recovery search.

### Archetype F — Short Technical Note / Counterexample (~8–10 pages)
Follow a compact 2-section structure:
- **Section 1**: Fairly summarize the target paper, narrow focus to one specific claim, give minimal definitions (BCT/DBCT/DBCT$^*$), and reproduce the exact asserted impossibility.
- **Section 2**: Zoom into the local sub-circuit $\rightarrow$ expose the hidden assumption (\eg DBCT assumes equal opposite differences) $\rightarrow$ distinguish *"insufficient proof"* from *"actual refutation"* $\rightarrow$ exhibit an explicit, hand-verifiable hexadecimal counterexample quartet (highlighting differing bytes in red).
- **Conclusion**: Recommend the sound replacement tool (`DBCT*` / `GDBCT`) and include the **responsible disclosure sentence**: *"We reached out to the authors of~\cite{...} and they confirmed our findings."*

### Archetype G — Journal Expansion (`JoC` / `ToSC` / `DCC` / `TIT`) & Chinese Thesis / Grant
- **Conference $\rightarrow$ Journal Upgrade**:
  - Prepend a 2-page structured **`Summary of Changes from the Conference Version`** (4 numbered bullets recapping conference results + 3 major bullets detailing new journal algorithms, theorems, and cipher applications).
  - Add substantive theoretical depth: \eg introduce a memory-optimized sibling variant (`GDMAv` using integer ordering $\mathrm{INT}(\tilde{P}) > \mathrm{INT}(P)$ to eliminate duplicate unordered pairs), add a dedicated **`Success Probability` rigorous proof subsection** (exposing subtle binomial/duplicate-pair drops like `BDMA`'s $63.2\% \to 39.4\%$ when $p \ge r_b$), promote brief 4-tuple extensions (Boomerang, Boomeyong, Mixture, Retracing) to peer subsections with an **Applicability Matrix Table**, add multi-step practical-complexity or `isolate-and-unite` high-round applications, analyze **negative results** candidly, and make appendices 100% self-contained.
- **Chinese Thesis / Chinese Journal / Grant**:
  - Macro structure: 绪论（演进脉络 + 四分法综述 + 三层横向技术路线图 `攻击方法理论 → 自动化模型 → 算法应用` + 创新点） $\rightarrow$ 预备知识（前置统一符号对照表） $\rightarrow$ 核心各章（`X.1 本章概述` $\rightarrow$ 既有局限与反例 $\rightarrow$ 新表/新模型定义 $\rightarrow$ 覆盖性质与复杂度 $\rightarrow$ `优势与限制` 辩证小节 $\rightarrow$ 密码实例 $\rightarrow$ `X.k 本章小结`） $\rightarrow$ 总结与展望（逐章回扣 + 客观局限）。
  - First mention of acronyms: `中文全称（English Full Name, ABBR）`; use standardized translations from [academic-phrasebank.md](./academic-phrasebank.md).

### Archetype H — Automated `What/When/How to Guess`, Probabilistic Integral & Translated KR (2025–2026)
1. **The 2026 Automated Key-Recovery Triad (`What to Guess` $\rightarrow$ `When to Sieve` $\rightarrow$ `How to Guess`)**:
   - **`What to Guess` (`AC'26` & `AutoKR 2026`)**: Model the key-recovery map $f(k,c)$ via the **affine hull of its projected Fourier support** $A(f) = \mathrm{aff}\{u : \exists v,\widehat{f}(u,v)\neq 0\} = a + U$ (iteratively enumerating signed linear trails under $u_0 \notin \mathrm{aff}(L)$ and recording canceled triples $(u_0,v_0,v_r) \in Z$). For $\bmod 2^v$ single-state sums ($2^v \mid N$), global sign flip $a$ need **not** be guessed; for pair-filtering DAGs (`Diff/ID/Boomerang`), **every condition's affine offset $a$ MUST enter the guessed row space $M$**. Under nonlinear key schedules, **never** apply key-schedule shift/S-box equations directly to independent-round-key representatives—always pull back to a register bijective with the master key first.
   - **`When to Sieve` (`MINLP 2026`)**: Formulate bit-permutation SPN key recovery as an exact **MINLP** interleaving unkeyed S-box pair sieving ($2^{-s_i}$ pre-filter + compensated $2^{-(f_i-s_i)}$ solve filter) with key guessing over equivalence classes (`COPY`, 2-of-3 `XOR`, bidirectional `S-BOX`) using **acyclic sub-steps** $\omega_{c,t,l}$ to forbid circular deductions; verify via dual-track real + synthetic pairs.
   - **`How to Guess` (`AutoKR 2026`)**: Decouple distinguisher input from bit-level KR planning: (Stage 1) depth-$d$ lexicographic lookahead greedy ordering minimizing $(\max e_i, \sum 2^{e_i}, p_{\text{end}})$ over Gaussian-eliminated **cross-cell XOR table indices** (\eg $X_{14}[8]\oplus X_{14}[12]$) and interleaving enumeration vs. DDT deduction across $E_b \leftrightarrow E_f$; (Stage 2) $O(L^2)$ two-pass minimax/work DP choosing **Direct Partial Sum**, **Intermediate FWHT Convolution**, or **FWHT Direct Finish** (lifting $\bmod 2^v$ $d$-dim FWHT arithmetic to $\widetilde{m} = 2^{v+d}$ before right-shifting by $d$).
2. **Probabilistic Division Property (`2026`) & White-Box Translated Integral Pipeline (`EC'26`)**:
   - *Fixed-Key Probabilistic Integrals*: Fix key $k$, sample public affine coset $a+X \leftarrow \mathbb{F}_2^n/X$, and certify key-independent no-trail lower bounds $\underline{q}_{\mathcal{D}}(X,\beta) > 1/2$ ($\widehat{p} = (1+\widehat{q}_{\mathcal{D}})/2$, noting non-monotonicity: enlarging $X$ can destroy constant-locked S-box tables). Filter keys via **staged cumulative Neyman–Pearson tests** ($\mathrm{Bin}(m_i,1/2)$ vs. $\mathrm{Bin}(m_i,p)$, $\mu = 1 - h_2(p)$ bits/structure, optimal single-run $q \simeq 0.729$).
   - *4-Step White-Box Translated Integral Pipeline (`EC'26`)*: (i) Feed pure parity-set **Division Sequences (`DS`/`VDS`)** (stripping differential contamination) into a compact MLP and read active output bits $k$ from $\mathrm{Acc}\approx 1 - 2^{-(k+1)}$ at $\mathrm{TPR}=100\%$; (ii) Run **Bit Sensitivity Test $\rightarrow$ Truth-Table Enumeration $\rightarrow$ Espresso CNF Minimization** to extract explicit Boolean output combinations $C(b)$ (validated on fresh test sets); (iii) Prove algebraically via $q$-round backward ANF expansion (with dominance pruning) + $p$-round forward 2-subset MILP; (iv) Mount **Two-Branch Partial-Sum + MITM** key recovery.

---

## Part IV: Specialized Symmetric-Key Genres & 《密码学报》Format

For **Nonlinear Key-Schedule Related-Subkey Attacks**, **DL / Generalized FWT / Spectral Puncturing / Meet-in-the-Filter**, **Impossible Polytopic & Subspace DoF Search**, **Hash / Sponge / Rebound Preimage, Collision & Cube Attacks**, and **《密码学报》(JCR) Official Chinese Journal Papers**, load [specialized-domains-and-chinese-jcr.md](./specialized-domains-and-chinese-jcr.md).
