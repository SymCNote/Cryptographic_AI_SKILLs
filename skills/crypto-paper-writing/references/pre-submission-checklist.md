# Pre-Submission Consistency & Error Self-Check

Run this checklist before finalizing a section or complete manuscript to verify notation consistency, complexity arithmetic, domain assumptions, and LaTeX build switches.

---

## 0. Eight Core Technical Editorial Gates (Run First)

- [ ] **No Double-Negative Probability Phrase**: Zero occurrences of `"impossible differential (\Delta x \nrightarrow \Delta y) with probability 1"` (use either `\Delta x \nrightarrow \Delta y` with no probability phrase, or `\Delta x \rightarrow \Delta y` with probability `0`).
- [ ] **Upfront Framework Attribution**: Every section summarizing an external generic framework attributes it in the **opening lead sentence**, never buried inside Step 1.
- [ ] **`skeleton / outline` vs. `detailed` Pseudocode**: High-level loop algorithms are explicitly called `a high-level skeleton / outline`, and loop nesting is **100% isomorphic** to the time-complexity equation (`Pseudocode–Complexity Isomorphism`).
- [ ] **Lowercase Inline Phase Names & Zero Hand-Waving**: Generic phases/techniques are lowercase inline (`the guess-and-filter phase`, `the early-abort technique`), and every `"many improvements have been proposed"` claim immediately names 3–4 concrete techniques with citations.
- [ ] **Explicit $\epsilon$ / Order Penalty & 4-Step Variant Arc**: No bare lower-bound formula omits $\epsilon$ (or order-peak $2^{d_\sigma}$), and every new variant bridges via `Why -> How -> Expected D/T/M Impact -> Toy Example`.

---

## 1. Mathematical & Cryptanalytic Soundness Gates

- [ ] **Table 1 $\leftrightarrow$ Main Text $\leftrightarrow$ Appendix Exact Match**:
  - Cross-verify every round number (`#R`), key/tweak size (`S_K, S_{TK}`), data ($2^d$), memory ($2^m$), and time ($2^t$) exponent between **Table 1**, the **Abstract**, **Contributions**, and **Section 5 / Appendix** derivations (eliminating off-by-one/two-bit drift like `2^{121.93}` vs `2^{123.93}`).
- [ ] **Dominant Term Sum, Partial-Structure `-1` & `Data <= T_0` Sanity Check**:
  - Re-sum $T_c = T_0 + T_1 + T_2 + T_3^1 + T_3^2 + T_4$ in non-log space (\eg three terms of $2^{236}$ sum to $\approx 2^{237.58}$, NOT $2^{236}$). Check negative signs on probabilities ($P_d = 2^{-58.5}$) and direction inequalities ($P_b \le 1$).
  - Verify partial-structure pair generation includes `-1`: $N = D^2 \cdot 2^{-1-n+\Delta}$ (never $D^2\cdot 2^{-n+\Delta}$), and check **$\mathcal{D}_c \le T_0$** (never omit active tweak traversal in $\mathcal{D}_c$ while counting it in $T_0$).
  - In single-pivot Diff-MITM (`BDMA`/`GDMAv` when $p \ge r_b$), enforce $\mathrm{INT}(\tilde{P}) > \mathrm{INT}(P)$ so 50% unordered duplicate pairs do not silently drop $P_S$ from $63.2\%$ to $39.4\%$.
- [ ] **Unit & S-Box Conversion Accuracy**:
  - Confirm the denominator in $\epsilon \times \frac{1}{R \cdot N_S}$ matches the **actual** cipher's S-boxes per round (\eg $N_S = 16$ for `\gift-64` / `\deoxysbc` / `\skinny`, $N_S = 32$ for `\gift-128`—never copy-paste `32` into a 64-bit cipher table).
  - Explicitly state whether time is in *full-round encryptions*, *memory accesses*, or both (`$2^{157.9}\;(2^{159.8})$`).
  - Include plaintext-ciphertext storage $\mathcal{D}$ AND any pair-oriented key-flag/counter array $2^{|\tilde{k}^*_b\cup\tilde{k}^*_f|}$ inside memory complexity $M_c$ (check against lower bound $\min\{D, N+\min\{D, 2^{r_b}\}\}$); in multi-tweakey RTK-ID with $2^{|\Delta_t|}$ tweak cosets, verify $M_c = N$ includes the $2^{|\Delta_t|}$ pair multiplier; in single-key DS-MITM, verify $T_{\text{total}} = T_{\text{off}} + T_{\text{on}} < 2^\kappa$ and ordered sequences (never multisets) whenever partial $\delta$-sets $q < 2^c$ are taken.
- [ ] **Codebook & Related-Key Baseline Validity**:
  - Single-key / standard codebook: verify $\mathcal{D} \le 2^n$ and $T_c < 2^k$.
  - Beyond full-codebook related-tweakey ($2^r$ linearly related keys, $t$-bit tweak, $\mathcal{K}$-bit tweakey): verify per-key data $\le 2^{n+t}$, total data $\mathcal{D}_c \le 2^{n+t+r}$, and **$T_c < 2^{\mathcal{K} - t - r}$** (under 4-RK with $r=2$, exhaustive coset baseline is $2^{|\mathcal{K}|-2}$, NOT $2^{|\mathcal{K}|}$).
  - Confirm fair exhaustive-search interpolation $T_{\text{exhaust}} = 2^{|\mathcal{K}|-r}\bigl(1-(1-p)^{2^r}\bigr)$ (for $p \ll 2^{-r}$, this equals $\approx p\cdot 2^{|\mathcal{K}|}$, **never** $p\cdot 2^{|\mathcal{K}|-r}$).
  - **STK LFSR 14-Round vs. 15-Round Off-by-One & AEAD Barriers**: For length-15 LFSR subtweakey cycles (`\deoxysbc`, `\skinny`), apply `"at most p-1 cancellations"` over **14-round windows (15 subtweakeys)**, NOT 15-round windows. Before claiming TBC $\to$ AEAD impact, verify 4-bit domain prefix ($D\le 2^{t-4}$), AE key cap, no decryption oracle (adaptive Boomerang blocked), and `SCT-2` tag-in-tweak barriers.
  - **Absorbed Boundary Rounds, `xDDT` Implicit Weak Keys & Periodic Round Offsets**: Fix any distinguisher boundary round absorbed into KR before computing clustering probability; check sparse linear layers (`ARADI`, `\gift`, `\skinny`) for implicit `xDDT` linear key constraints and test all `offset = r_0 mod p` starting round offsets; deduct $(255/256)^m$ zero-input miss probability when using cross-ratio invariants across $\mathbb{F}_{2^n}$ inverse S-boxes.
- [ ] **Domain Pitfall Guards**:
  - **2-Round & 4-Wise Boomerang / IB / Local-Zero Validity (`ToSC'24–'26`, `AC'26`, `2026`)**:
    - NEVER assert an IB solely from $\text{DBCT}(\alpha,\delta)=0$ (use `DBCT*`/`GDBCT`/`iUBCT`/`4-state SAT` or **Exact 4-Wise Mix-Basis**, noting 3-wise zero-sum models miss $a\neq a'$ boomerangs); NEVER assert fixed-key `ZCDL` from local `DLCT=0` + deterministic outer propagation (use exact mix-basis models).
    - Run automated boomerangs through the **4-Gate Check**: 4-execution Z3 check, SAT model counting **projected onto start input $x$**, separating degenerate returning quartets, and averaging concave $1-(1-p_K)^m$ **per key first**.
  - **WKR Crossover, Guessed-Subspace & `AutoKR` Gates (`ToSC'25–'26`, `AC'26`, `2026`)**:
    - Verify final survival search $2^\kappa e^{-N_p 2^{-c}}$ (and **class-size-weighted** $\sum_c m_c \Pr(A_c)\approx \alpha 2^\kappa$, never $\alpha N_c$) is included; check whether $p_R \gtrsim p_R^* \approx 2^{-n}/\bar{p}_G$ triggers convex WKR mixture survival or 1-round-only **Differential Factors** (`-1` bit advantage, `1/2` step cost); in `Key Structures` / RKP, deduce every vote back to the **single base key pair $(K_0,K'_0)$**.
    - Check outer $\Delta=0$ round-1 S-boxes for round-2 value dependencies and nonlinear inverse-S-box cross-terms $k_0(y_3+1)$; include affine offset $a$ in `Pair-DAG` guessed row space (omit $a$ only for $\bmod 2^v\mid N$ sums); **never** apply nonlinear KS equations directly to independent-round-key representatives (`PRESENT-80` 67-bit trap); lift $\bmod 2^v$ $d$-dim FWHT to $\bmod 2^{v+d}$; invert `Spectral Puncturing` covariance *after* puncturing ($\Omega_B^{-1}$) with $\sqrt{D-1}$ normalization and quantized $A_B$ re-eigenvalues.
  - **Solver `UNSAT`, Signed QD Truncation & Multiple-Testing Honesty**:
    - Scope `UNSAT` / feasible DP trails strictly to model assumptions; read **certified MILP lower bounds** for divisibility; **never** truncate signed quasidifferential trail sums by a correlation threshold; verify $N_{\text{per-key}} \ge c_0 q^{-2}$ ($c_0\ge 8$) in `int32/fp64` (no `fp16` Tensor Cores or multi-key medians), check middle-layer **Full Diffusion Length**, use hypergeometric baselines without multiplying dependent cosets, apply union bounds over the **entire searched family $|\mathcal{H}|$**, check `ZIP` disjoint integral sets $\mathrm{Act}(\Lambda^f)\cap\mathrm{KeyDep}(\Lambda^b)=\emptyset$, and provide hex witnesses for $\le 2^{45}$ claims.
  - **Probabilistic Extensions & CP-to-RKP Check**: Ensure structure count $\ge 2^{p_{\text{const}}}$, verify exact-DDT recalculation, re-optimize trails for RKP (`Trail Optimality Reversal`), and report both optimistic and conservative giant-table `MA` costs.
- [ ] **Additional Verification Red Lines**:
  - **True-Key Survival & Complete $K_{\text{in}}/K_{\text{out}}$**: In experimental filtering or complex linear layers, verify not just how many candidate keys survive, but that the **true master key** survives (no omitted dependent subkey bits).
  - **Fair Weak-Key Exhaustive Baseline**: When an attack holds on a weak-key subspace of codimension $\dim W$, verify $T_c < 2^{\kappa - \dim W}$ (not merely $< 2^\kappa$) and report the valid key space size `Keys` in Table 1.
  - **Cross-Characteristic Quasidifferential Sign Check**: When clustering multiple trails in the fixed-key model, check whether shared quasidifferential mask bases cancel with opposite signs (`+` vs `-`) rather than naively adding key-averaged probabilities.
  - **Same-Base-Tweakey Quartet Binding**: In beyond-full-codebook ($D > 2^n$) related-tweakey IB/boomerang attacks, verify quartets are only formed within the **same base master tweakey** $TK^j$ so $(\Delta TK, \nabla TK)$ relations hold.
  - **Single-Bit SK-ID, D-MITM `f_extra` & Black-Box Nonlinear KS Checks**:
    - Confirm no single-key ID attack uses a single fixed bit-level $\Delta_{\text{in}}\nrightarrow\Delta_{\text{out}}$ ($D \ge 2^{n+1} > 2^n$, invalid).
    - In D-MITM, verify $f_{\text{extra}} = |k_\cap|$ is claimed **only** when $k_{\text{in}}\cap k_{\text{out}}$ admits an explicit linear expression (otherwise $f_{\text{extra}}=0$) and add $k_{\text{extra}}$ for non-contiguous subkeys.
    - When $k_{\text{in}}$ and $k_{\text{out}}$ are separated by strong nonlinear key-schedule rounds without an explicit chunk reconstruction table, verify the black-box key-schedule term $\min(2^{\mathcal{K}+k_A}, 2^{\mathcal{K}+k_B})\cdot P\cdot C_{KS}'$ is included and $T_c \ge D_c$.
  - **TBC `z`-Active ZC/Integral Rule, Active-Tweakey Partial-Sum, DL `prq^2` & Pruned-FWT Gates**:
    - In $z$-tweakey ZC/Integral trails where an active position sequence has exactly $z$ nonzero masks, ensure **at least one mask is fixed nonzero `1`** (not all arbitrary `2`, `EC'23`); in chosen-tweak integral partial-sum KR (`zeroplus`), **never count public active tweakey cells `AT` as guessed secret keys `STKPS`** (only in uneliminated parity-table index width `ASTKC`).
    - In `DATF` / probabilistic middle-part DL (`CRYPTO'24`), verify total correlation is $p\cdot r\cdot q^2$ (data $O(p^{-2}r^{-2}q^{-4})$—never square $p$ or $r$), forbid XOR cancellation inside $E_m$ during truncated search, check outer $\Delta = 0$ S-boxes for inner value dependencies, declare `DLCT` normalization ($\pm 2^n$ vs. $\pm 2^{n-1}$), and never treat truncated signed DL hull sums as automatic lower bounds without empirical verification.
    - In affine-pruned FWT linear attacks that reject data into $Q_K$ ($\#Q_K < 2^n$, `TIT'24`), scale normal mean/variance by $\#Q_K 2^{-n}$; in weak-key attacks of fraction $\varepsilon$ and success rate $p_s$, verify $T_{\text{single}} < 2^\kappa \varepsilon p_s$ (and scale full-space expected cost by $(\varepsilon p_s)^{-1}$).
  - **Hash MitM & Multiset False-Positive Guards**:
    - Ensure backward `XOR-MC` is modeled as a composite operator (not split `XOR^-` + `MC^-`), Keccak 11-input $\theta$ is decomposed into 3 steps ($C^{(r)}, D^{(r)}$) without double-deducting DoF, non-uniform multiset false positives use the worst-case Poisson class (not `#admissible/#total`), and closed-form KR claims acknowledge potential list-merging improvements.

---

## 2. LaTeX, Macro & Typography Hygiene

- [ ] **Common Typo Watchlist (Search & Scrub)**:
  - `receptively` $\rightarrow$ `respectively`; `Compelxities` $\rightarrow$ `Complexities`; `avaliable` $\rightarrow$ `available`; `Disscusion` $\rightarrow$ `Discussion`; `Intorduction` $\rightarrow$ `Introduction`; `Premiliary` $\rightarrow$ `Preliminaries`; `lables` $\rightarrow$ `labels`; `GITF` $\rightarrow$ `GIFT`; `CARFT` $\rightarrow$ `CRAFT`; `Algorihtm` $\rightarrow$ `Algorithm`; `Dedicate Model` $\rightarrow$ `Dedicated Model`; `data time complexity` $\rightarrow$ `data complexity`; `the is 1 solution` $\rightarrow$ `there is 1 solution`; `Impossible difference attack` $\rightarrow$ `impossible differential attack`; `on overage` / `become lager` / `for each pairs` $\rightarrow$ `on average` / `become larger` / `for each pair`.
  - Scrub leftover publisher template boilerplate (\eg `"electrophoretic gels"`), back-to-back duplicate paraphrased sentences, inconsistent solver labels (`SAT` vs `SMT`), and empty `[]` or `[?]` citations.
- [ ] **Concise Technical Expression Scrub**:
  - Eliminate contrastive clichés (`"not an artifact of X; rather..."`, `"not merely X, but Y"`, `"where the present work enters"`), trailing commentary participles (`", thereby enabling/highlighting/underscoring..."`), decorative adjective triads (`"systematic, scalable, and unified"`), mid-sentence em-dash (`—` / `---`) clutter, and inflated verbs (*unlock, leverage, harness, orchestrate, delve, pivotal, cornerstone, through the lens of, bridge the gap*).
- [ ] **Macro & Cross-Reference Uniformity**:
  - No double-wrapped macros like `\texttt{\texttt{MITM}}` or `\texttt{\deoxysbcsmall}`.
  - Consistent cross-reference prefixes throughout (`Section~\ref{}` vs `Sect.~\ref{}`, `Table~\ref{}` vs `Tab.~\ref{}`, `Figure~\ref{}` vs `Fig.~\ref{}`).
  - Consistent trailing periods on all `\paragraph{Title.}` headings.
  - For `iacrcc.cls`, verify `\begin{abstract}` and `\begin{textabstract}` carry identical numbers and claims.

---

## 3. Tables, Figures & Submission Switches

- [ ] **Table Rule Purity**:
  - Zero vertical bars `|` in any `booktabs` (`\toprule/\midrule/\bottomrule`) table.
  - Verify `\toprule` is at the top and `\bottomrule` is at the bottom (never inverted).
  - Every abbreviation in Table 1 (`RTK`, `SK`, `IB`, `IBM`, `#R`, `#K`, `S_K`, `[E]`, `†`) is defined in the caption or table notes.
- [ ] **Figure & Label Audit**:
  - Check every state/tweakey label in multi-round attack PDFs for copy-paste index bugs (\eg `\Delta STK_2` where `\Delta STK_4` is expected, or leftover debug tags like `MDF`).
  - Confirm `figs/Attack_on_CipherB.pdf` is not accidentally a duplicate copy of `Attack_on_CipherA.pdf`.
  - Ensure bottom legends and captions explain every fill color, hatching `///`, border color, and step index.
- [ ] **Submission Build Flags**:
  - Set `\setboolean{SetComment}{false}` and grep for stray `\NoteA{`, `\NoteB{`, `\NoteC{` inside captions/footnotes.
  - Set `\setboolean{ReviewVersion}{true}` for double-blind submissions (verify anonymous author block, line numbers across `align` blocks, and anonymized code link) OR `false` with full ORCIDs, RORs, corresponding-author `\Letter`, and funding grants for camera-ready / ePrint builds.
