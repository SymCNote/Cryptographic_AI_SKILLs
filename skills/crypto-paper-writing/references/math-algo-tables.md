# Mathematical Notation, Complexity Formulas, CP/MILP Algorithms & Tables

Standardized mathematical typography, key-recovery formulas, declarative solver pseudocode, and table rules for symmetric-key cryptanalysis manuscripts.

---

## 1. Strict Font Semantic Hierarchy

Never mix font families arbitrarily. Maintain a 4-tier typographic separation:

| Semantic Layer | Font Command | Canonical Examples |
| :--- | :--- | :--- |
| **1. Cipher States, Attack Scalars & Sets** | Math Italic (`$...$`) + Calligraphic (`\mathcal`) | States: $W_{i-1}, X_i, Y_i, Z_i$, $STK_i, eqSTK_r$; Scalars: $r_b, r_f, c_b, c_f, m_b, m_f, x, y, z, t, \epsilon$; Totals/Subspaces: $\mathcal{D}, \mathcal{D}_c, \mathcal{P}, \mathcal{Q}, \mathcal{Q}_r, \mathcal{K}, \mathcal{C}_i$ |
| **2. Matrices, Vectors, Polytopic $d$-Diffs & RVs** | Bold Math (`\bm{...}` / `\boldsymbol`) | LFSR matrices $\bm{L_2}, \bm{L_3}, \bm{I}$; $(d+1)$-polytope $d$-differences $\boldsymbol{\alpha} = (\alpha_1,\dots,\alpha_d) \in \mathbb{F}_2^{dn}$; random variables $\mathbf{x}, \mathbf{k}$ (declare bold = RV when analyzing fixed-key model) |
| **3. CP / MILP Model Variables & Hex Constants** | Monospace (`\mathtt{...}`) | $\mathtt{dX_r^c}, \mathtt{vEK_r^c}, \mathtt{tX_r^c}, \mathtt{eEK_r^c}, \mathtt{gEK_r^c}, \mathtt{detX_r^c}, \mathtt{frSB_r^c}, \mathtt{sX_r^c}, \mathtt{FlagST}$, hex $\mathtt{0x76}, \mathtt{0xc1}$ |
| **4. Round Primitives, Labels & Counters** | Sans-Serif (`\mathsf{...}`) / Typewriter (`\texttt`) | Operations: $\mathsf{SB}, \mathsf{SR}, \mathsf{MC}^{-1}, \mathsf{AK}$; Model tags: $\mathsf{Det}, \mathsf{FSB}, \mathsf{FMC}, \mathsf{LANE}_1$; Counters: $\mathsf{Cnt}_i$; Cipher macros: `\deoxysbc`, `\skinny` |

### Indexing, Slicing & Difference Conventions
- **Cell-wise ciphers** (`\aes`, `\deoxysbc`, `\skinny`, `\joltikbc`, `\craft`): Square brackets with commas for discrete cells and `~` for contiguous ranges: `$STK_{10}[2,5,8,15]$`, `$X_9[8\sim 11]$`, `$eqSTK_{13}[0\sim 3]$`. Prefix equivalent subtweakeys with `eq` ($eqSTK_r = \mathsf{SR}^{-1}\circ\mathsf{MC}^{-1}(STK_r)$).
- **Bit-wise ciphers** (`\gift`, `\katan`, `PRESENT`): Hardware MSB-first colon slicing for contiguous ranges (`$X_2[3:0]$`, `$Y_{26}[47:44]$`), comma list for discrete key bits (`$k_2[15,13,0]$`), and 4-bit grouped ternary alphabet `{0, 1, ?}` (or `{-1, 0, 1}` in CP models). Always declare whether bit 0 is LSB or MSB in Preliminaries.
- **ARX ciphers** (`SPECK`, `SIMON`, `ARADI`): Explicitly separate $\boxplus$ (modular add), $\boxminus$ (modular sub), $\oplus$ (XOR), $\wedge$ (bitwise AND), $\ll/\gg$ (shift), and $\lll/\ggg$ (rotation); distinguish XOR difference $\Delta x$ from additive/signed differences $\Delta^+ x, \Delta^{\pm} x$.
- **Two-trail directional differences & nonlinear key blocks** (Boomerang / Rectangle / IB / Related-Subkey): Upper/forward trail uses $\Delta$; lower/backward trail uses $\nabla$; impossible transition uses $\nrightarrow$ (\eg $(\alpha,\alpha') \nrightarrow (\beta,\beta')$, **never** adding `"with probability 1"`). When $N_k > N_b$ (\eg `\aes-192/256`), separate $N_k$-column subkey blocks $K^l$ from $N_b$-column encryption round keys $k_r$; use compact angle-bracket XOR subscripts `$k^r_{\langle 9\oplus 13, 12\rangle}$` for untwisted invariant key combinations.

---

## 2. The 3-Tier Key-Recovery Parameter System & $T_0\text{--}T_4$ Pipeline

Decompose the target cipher as $E = E_f \circ E_d \circ E_b$ (or outer/inner parts when probabilistic extensions $P_b, P_f \le 1$ have flexible boundaries). Standardize parameters across three tiers:

- **Unprimed (Total Involved in Outer Rounds)**:
  - $r_b, r_f$: active difference space dimensions at plaintext / ciphertext sides;
  - $c_b, c_f$: filtering bit conditions in $E_b, E_f$ ($c_b = r_b - \dim_\alpha$);
  - $k_b, k_f$: involved subkey bit subsets, with $|k_b|=m_b$, $|k_f|=m_f$, and independent union $|k_b \cup k_f|$ after key bridging.
- **Primed (Pre-Guessed / Early-Filtered Before Quartet/Pair Generation)**:
  - $k'_b \subseteq k_b$, $k'_f \subseteq k_f$ with $|k'_b|=m'_b$, $|k'_f|=m'_f$;
  - $c'_b, c'_f$ (or $r'_b, r'_f$): bit filters immediately verifiable under $(k'_b, k'_f)$.
- **Starred (Remaining Unguessed / Extracted During $\epsilon$ Phase)**:
  - $k^*_b = k_b \setminus k'_b$, $m^*_b = m_b - m'_b$, $c^*_b = c_b - c'_b$ (analogously for $E_f$).

### Standardized 5-Component Time Complexity Presentation
Always expand time complexity in an aligned block showing **symbolic formula $\rightarrow$ substituted exponents $\rightarrow$ dominant total**, reporting **both full-round encryptions and memory accesses**:

```latex
\begin{equation}\nonumber
\begin{aligned}
    & T_0 = \mathcal{D}_c = 4 \cdot \mathcal{D} = 2^{133.8},\\
    & T_1 = 2^{m'_b + m'_f} \cdot 4 \cdot \mathcal{D} \cdot \frac{r_b + r_f}{R} = 2^{235.34},\\
    & T_2 = 2^{m'_b + m'_f} \cdot \mathcal{D} \cdot \min\{2^{r_b - c'_b},\; \mathcal{D}\cdot 2^{r_f - c'_f - n}\} \cdot 2 = 2^{236.8},\\
    & T_3^1 = 2^{m'_b + m'_f - 2c'_b - 2c'_f} \cdot \mathcal{Q} = 2^{235.8},\\
    & T_3^2 = 2^{|k_b \cup k_f| + z} \cdot \epsilon = 2^{236.3},\\
    & T_4 = 2^{\mathcal{K} - x} = 2^{236}.
\end{aligned}
\end{equation}
The overall time complexity is $T_c = T_0 + T_1 + T_2 + T_3^1 + T_3^2 + T_4 \approx 2^{237.5}$ 11-round encryptions and $2^{237.4}$ memory accesses.
```

### Crucial Complexity & Domain Verification Rules
1. **Explicit $\epsilon$ Conversion**: Sum step costs $\epsilon = \sum_i \epsilon_i$ in S-box lookups (or table accesses) and convert explicitly via $\times \frac{1}{R \cdot N_S}$ (\eg $\frac{1}{11 \cdot 16}$ for 11-round 16-S-box SPN) into full-round encryptions.
2. **Beyond Full-Codebook & Related-Tweakey Bounds** (`CiC'25` / `DCC'25` / `ToSC'24`):
   - When $\mathcal{D} > 2^n$ on a tweakable block cipher with $t$-bit tweak and $\mathcal{K}$-bit tweakey under $rk$ related keys ($rk=4$), verify:
     $$\mathcal{D} \le 2^{n+t}, \qquad \mathcal{D}_c \le 2^{n+t+\log_2 rk}, \qquad T_c < 2^{\mathcal{K} - t - \log_2 rk}.$$
   - In BCT-based related-tweakey IB attacks, each tweak tuple must simultaneously preserve both $\Delta K$ and $\nabla K$ (never mix structures arbitrarily across unrelated tweaks).
   - **General $r$-Dimensional Related-Key Exhaustive Baseline & Interpolation (`ToSC'24`)**: Under $2^r$ linearly related keys (\eg $r=1$ for 2-RK ID, $r=2$ for 4-RK Boomerang/Rect/IB), coset testing lowers the exhaustive baseline strictly to **$2^{|\mathcal{K}|-r}$** (or $2^{\mathcal{K}-t-r}$ beyond codebook), and final candidate testing costs $T_{\text{exhaust}} = 2^{|\mathcal{K}|-r}\bigl(1 - (1-p)^{2^r}\bigr)$ (note: for $p \ll 2^{-r}$, this approaches $p\cdot 2^{|\mathcal{K}|}$, **never** $p\cdot 2^{|\mathcal{K}|-r}$; for large $p \approx 1/e, r=2$, $0.210\cdot 2^{|\mathcal{K}|} < 2^{|\mathcal{K}|-2}$ rescues near-codebook attacks).
   - **Multi-Tweakey RTK-ID Coset Rule (`CiC'24`)**: Tweakey differences cannot be picked dynamically after key guessing; encrypt across full $2^{|\Delta_t|}$ tweak cosets and add $|\Delta_t|$ to $c_{\text{in}}$ (keeping $D, T$ unchanged for $2^x\ge 1$ while multiplying stored pairs / memory $M=N$ by $2^{|\Delta_t|}$).
3. **Order-Statistic Success Probability Formulas (*J. Cryptol.* 2008 & *J. Cryptol.* 2017)**:
   - For $a$-bit advantage ($a = m - \log_2 r$):
     - Linear (folded normal, unknown key flips bias sign): $P_S = \Phi\!\left(2\sqrt{N}|p - 1/2| - \Phi^{-1}(1 - 2^{-a-1})\right)$.
     - Differential-Linear (one-sided normal, key bits cancel across pair $\implies$ **+1-bit advantage**): $P_S = \Phi\!\left(2\sqrt{N}\mathcal{E}_{\delta,w} - \Phi^{-1}(1 - 2^{-a})\right)$ (with correlation $\operatorname{Cor} = 2\mathcal{E}_{\delta,w}$).
     - Differential / Rectangle: $P_S = \Phi\!\left(\frac{\sqrt{\mu S_N} - \Phi^{-1}(1 - 2^{-a})}{\sqrt{S_N + 1}}\right)$ with $\mu = pN$, $S_N = p / p_{\text{rand}}$.
   - Note that the normal order-statistic formula assumes independent key counters (accurate for LC and high-$P_S$ DC; approximate at low $P_S$).
4. **Single-Row Parameter Verification Bar**:
   - For multi-parameter MITM / State-Test / Rectangle attacks, place a compact 1-row horizontal parameter table right beside the complexity block so every exponent addition can be checked at a glance.
5. **Key-Recovery Soundness & Transferability Formulas**:
   - *Two-Regime Structured Data*: Explicitly distinguish multi-structure linear scaling vs. single-partial-structure square-root scaling: $D^x = \max\bigl(D + \log_2 x,\; (D + \log_2 x + s_P)/2\bigr)$ (fixing $a$ plaintext bits leaves $2^{n-1-2a}$ in-set pairs, not $2^{n-2a}$).
   - *Exact vs. Compressed Filters & List-Merging KR*: Define $(2n - |K|)$-bit compressed S-box/Super-S-box filters verifiable *without* guessing $K$; check whether **Parallel Matching** (breaking classical pair-generation floor $N$), **Gradual Matching**, or sorted precomputation tables $L_C$ on static zero-diff bits lower $T_c$ or $D_c$ (and note that closed-form automated KR models do not rule out faster list-merging attacks).
   - *D-MITM `f_extra`, `k_extra` & Black-Box Nonlinear Key Schedule*: In D-MITM, $f_{\text{extra}} = |k_\cap|$ holds **only** if $k_{\text{in}}\cap k_{\text{out}}$ has an explicit linear expression (otherwise $f_{\text{extra}}=0$, \eg `SPECK`); non-contiguous recovered round keys require extra guesses $k_{\text{extra}}$ during exhaustive search. In single-key ID/ZC/MITM across strong nonlinear key schedules without an explicit chunk reconstruction table, add the black-box verification term $\min(2^{\mathcal{K}+k_A}, 2^{\mathcal{K}+k_B})\cdot P \cdot C_{KS}'$.
   - *ID / IB Formal Theorems & Connectivity Tables*:
     - A single fixed bit-level single-key ID ($\|\text{ID}(\mathcal{A},\mathcal{B})\|=0$) requires $D \ge 2^{n+1} > 2^n$ (always invalid).
     - Dependent subkeys induce guessing-order peak exponent $d_\sigma = \max_j\bigl\{\|\bigcup_{i\le j} k'_{\sigma(i)}\| - \sum_{i\le j} c_{\sigma(i)}\bigr\}$; pre-guessing reduces $T_1$ iff $|k'_B\cup k'_F| < c'_B+c'_F$ (ID) vs. relaxed $< 2(c'_B+c'_F)$ (IB).
     - Multi-round switch & complete IBD hierarchy (`ToSC'24`): $\text{DDT}(\Delta_0,\Delta_1) = \text{BDT}(\Delta_0,\Delta_1,0) = \text{BDT}(\Delta_0,\Delta_1,\Delta_1)$ and $\text{BCT}(\Delta_0,\nabla_0) = \sum_{\Delta_1}\text{BDT}(\Delta_0,\Delta_1,\nabla_0)$; `DBCT = 0` is exact iff linear branch number forbids sparser nonzero $\beta'=M\alpha'$ (\eg `\aes` column with $\le 4$ active S-boxes), otherwise use $O(2^{3n})$ `iUBCT/iLBCT`, `DBCT*/GDBCT`, or **4-state SAT ($T_2/T_3$)**—since $(S_{T_0}\subseteq)S_{T_1}\subseteq S_{T_P}\subseteq S_{T_C}=S_{T_2}\subseteq S_{T_3}=S_{\text{IBD}}$, 4-state SAT finds all IBDs directly without building high-dimensional BCT tables.
   - *Memory-Efficient ID Bounds (`ToSC'26/'27`), `GDMAv` (`JoC'25`) & `Isolate-and-Unite` (`DCC'25`)*:
     - Partial-structure ID pair count is $N = \min_{\Delta\in\{r_b,r_f\}}\{D^2\cdot 2^{-1-n+\Delta}\}$ (**never omit `-1`**); ID time lower bound (`Property 1`) is $2^{|k_b\cup k_f|}N 2^{-(c_b+c_f)}$ and general memory lower bound (`Property 2`) is $\min\{D,\; N + \min\{D, 2^{r_b}\}\}$ (if $N \ge D$, pre-guess $(k'_b,k'_f)$ until $N' < D$ and run Option 1/2 until remaining key flags $\le M_{\text{lower}}$).
     - In single-pivot Diff-MITM (`GDMAv`), enforce integer ordering $\mathrm{INT}(\tilde{P}) > \mathrm{INT}(P)$ so unordered duplicate pairs do not halve independent pairs and drop $P_S$ from $63.2\%$ to $39.4\%$ ($p \ge r_b$).
     - In `IDMA` / MITM (`Isolate-and-Unite`), peel outer S-boxes/cells with cost-free isolable key bits $k^*_b = g_b(k'_b)\oplus g_f(k_f)$ to balance $|k_b|$ and $|k_f|$ at sub-round granularity.
   - *Weak-Key Quotient MITM & Beyond-Codebook Multi-Diff IB*: Under a $W$-dimensional linear weak-key space, use quotient filter dimension $\dim V_{\text{in}} + \dim V_{\text{out}} - \dim(V_{\text{in}}+V_{\text{out}}) - \dim W$ and compare $T_c < 2^{\kappa - \dim W}$; bind beyond-codebook ($D > 2^n$) IB quartets to the **same base master tweakey** $TK^j$.
   - *WKR Quasidifferential Crossover & Convex Mixture Survival (`ToSC'26`)*: Right-pair structured signal overwhelms noise iff **$p_R > p_R^* \approx 2^{-n}/\bar{p}_G$** (check effective guessed dimension $d \le m$ of $G_{k,k'}=F_{k'}^{-1}\circ F_k$ via Mask-First FWHT + Bitwuzla SMT). When $p_R \gtrsim p_R^*$, use mixture survival $N_{\text{surv}}^{(\tau)} = |\mathcal{K}_w|\sum_i \omega_i \phi_\tau(p_R p_{G,i} + (1-p_R)2^{-n})$—for $\tau \ge 2$, $\phi_\tau$ is strictly **convex** on $[0,\frac{\tau-1}{N-1})$, so point-mass mean WKR **underestimates** surviving wrong keys. Also check 1-round adjacent S-box **Differential Factors** $\lambda$ (`-1` bit advantage, `1/2` step guessing cost—never valid $\ge 2$ rounds away).
   - *CP-to-RKP (Random Known-Plaintext) Data Conversion & Trail Optimality Reversal (`SAC'26`)*:
     - Standard / Truncated / ID: $d_{\text{RKP}} \ge d_{\text{CP}} + \frac{n - \max(d_{\text{CP}}, \delta_{\text{in}})}{2}$; Mixture Diff: $d_{\text{RKP}} \ge \frac{2 d_{\text{CP}} + 3n - \max(d_{\text{CP}}, \delta_{\text{in}})}{4}$; Rectangle: $d_{\text{RKP}} \ge \frac{2 d_{\text{CP}} + 2n + 2 - (\delta_{\text{in}} + \max(d_{\text{CP}}, \delta_{\text{in}}))}{4}$; Probabilistic DS-MITM: $\theta_k$-of-$m$ partial $\delta$-set matching $q_{\text{succ}} = 1 - \sum_{k=0}^{\theta_k-1}\binom{m}{k}(2^{d-n})^k(1-2^{d-n})^{m-k}$.
     - **Trail Optimality Reversal**: CP-optimal trails are often RKP-suboptimal (RKP favors wide $|\mathcal{D}_{\text{in}}|$ for statistical attacks, narrow `1-to-1` + Online-first for DS-MITM, and multi-diagonal pigeonhole voting for RKP Rectangle). State both optimistic and conservative (`1 giant-table random MA ≈ 1 encryption`) memory-access conversions.
   - *`AutoKR` $\bmod 2^v$ FWHT Lifting, Sieve/Solve Recurrence & Exhaustive Tail (`2026`)*: Run $d$-dim $\bmod 2^v$ FWHT modulo lifted $\widetilde{m} = 2^{v+d}$ ($(v+d)$-bit integers) before right-shifting by $d$; track interleaved sieve/solve log-list $\ell_t = \ell_{t-1}-s_t+g_t-(f_t-s_t)$; always include final survival search $2^\kappa e^{-N_p 2^{-c}}$ (balanced at $N_p 2^{-c} = (\kappa-d)\ln 2$) and $d_0$-bit outer loop when a $2^d$-bit key-flag sieve exceeds pair storage.
   - *Generalized FWT Bit-Op Conversion & Hash MitM Formulas*: Convert FWT steps via $\rho_A = 2n$ bit-ops/addition and Karatsuba $\rho_M = 3n^{\log_2 3}$ bit-ops/multiplication ($\rho_A/\rho_E$, $\rho_M/\rho_E$); for PGV vs. Sponge MitM preimage (`Time-1` vs. `Time-2`) and Subspace DoF $|S_1|\approx 2^{8(|X_1|-\dim\mathcal{E}(X_1))}$, see [specialized-domains-and-chinese-jcr.md](./specialized-domains-and-chinese-jcr.md).

---

## 3. Algorithm & Automatic Model Presentation

**Do NOT paste 50 lines of raw linearized MILP inequalities into the main text.** Choose one of two clean representations and link the repository for full solver code:

### Option A (Declarative Standard): CP `algorithm2e` + Variable Dictionary
1. Summarize all variables in a 4-column **Variable Dictionary Table** (`Variables | Domain | Representation | Coverage`).
2. Write clean declarative `algorithm2e` (`[linesnumbered,ruled,vlined]`) blocks using reverse-implication arrays (`\leftarrow`), local `let [...]` blocks, and gray italic comments `\textcolor{gray}{\tcp{\textit{...}}}`:

```latex
\begin{algorithm}[tb!]
\normalsize
\caption{Model for the state test aligning with Figure~\ref{fig:toy_statetest}}
\label{algo:statetest}
\KwIn{Variables in Table~\ref{tab:var}, state-test switch $\mathtt{FlagST \in \{0,1\}}$.}
$\mathtt{\forall_{r\in\{6,7,8\}}^{c\in\{0,\dots,15\}} tX_r^c = 0} \;\leftarrow\; \mathtt{FlagST = 0}$\;
\For{$\mathtt{r \in \{6,7,8\},\; c \in \{0,\dots,15\}}$}{
    \textcolor{gray}{\tcp{\textit{Select states eligible for testing}}}
    $\left\{
        \begin{array}{lcl}
        \mathtt{tX_r^c \in \{0,1,2\}} & \leftarrow & \mathtt{vX_r^c = 1 \land dX_r^c = 1}\\
        \mathtt{eX_r^c = tX_r^c = 0}  & \leftarrow & \mathtt{vX_r^c = 0}
        \end{array}
    \right.$\;
}
\end{algorithm}
```

### Option B (Compact MILP Component Constraints): Side-by-Side `cases`
When showing exact linear inequalities for primitive operations, pair forward/backward or `Det`/`Filter` side-by-side in `align*` + `cases` to save vertical space and highlight symmetry:
```latex
\begin{align*}
&\mathsf{Det}
    \begin{cases}
        \mathtt{DetC^r_0 \le DetZ^r_i}\\
        \mathtt{\sum_{i=0}^3 DetZ^r_i - DetC^r_0 \le 3}\\
        \mathtt{DetC^r_0 = DetW^r_i}
    \end{cases}
& \mathsf{FMC}
    \begin{cases}
        \mathtt{TC^r_0 \ge FrMC^r_i}\\
        \mathtt{DetW^r_i \ge FrMC^r_i}\\
        \mathtt{dw^r_i + FrMC^r_i \le 1}.
    \end{cases}
\end{align*}
```

*(Modular CSP/COP & Specialized Modeling Enhancements: (i) Compose `M <- CSP_prop \land CSP_kr \land COP_obj` and linearize survival $P = 2^{-g}$ via precomputed 3-decimal table `LG(g) = \log_2(g) - 0.53`; or use `CRYPTO'25` two-state `{0, *}` positive ID generator + indirect new-zero `z=1` inequalities + Gurobi lazy `UNSAT` validator callback; (ii) Follow `ToSC'27`'s **5-Layer CP Prefix System** separating asynchronous diff vs. value involvement (`XU/XL` $\to$ `Xb` $\to$ `DXb` vs `VXb, iKb` $\to$ pre-guessed `gKb, gDXb, gVXb` $\to$ stepwise `sKb` + intra-round free MDS-deduced `sdKb` in `{-1,0,1..S}`); (iii) Enforce **Pseudocode–Complexity Isomorphism** and call high-level outer-loop blocks `a high-level skeleton / outline`; (iv) Highlight modified lines across progressive `Algorithm 2 -> 3 -> 4` evolutions in `\textcolor{blue}{...}`.)*

---

## 4. Dual Table Aesthetic

Enforce a clean **two-tier table rule**—never mix `booktabs` (`\toprule`/`\midrule`/`\bottomrule`) with vertical bars `|` (which creates broken vertical line gaps):

### Tier 1: Showcase & Comparison Tables (Table 1 Master Summary, Ablation Table, Solver Benchmarks)
- **Style**: Pure **borderless `booktabs`** (zero vertical lines `|`).
- **Highlighting**: Shade new result rows with `\cellcolor{gray!30}` (keeping the `\multirow` cipher-name column `\cellcolor{white}` so shading does not bleed) and bold key round/complexity numbers with `\textbf{...}` or `\bm{...}`.
- **Self-Contained Caption**: Place caption **above** the table (`\setlength{\abovecaptionskip}{0pt}`) and define all abbreviations (`Rect./IB/ID`, `RTK/SK`, time/data units, `†` flags) directly in the caption or `threeparttable` `tablenotes`.

```latex
\begin{table}[t!]
\setlength{\abovecaptionskip}{0pt}
\caption{Summary of cryptanalytic results. Rect./IB/ID = Rectangle / Impossible Boomerang / Impossible Differential. RTK/SK = related-tweakey / single-key. Time is in encryptions (memory accesses in parentheses where dominant).}
\label{tab:summary}
\centering
\small
\setlength{\tabcolsep}{1.2mm}
\begin{tabular}{lcllllccc}
\toprule
Cipher & \#R/\#F & Data & Mem. & Time & Att. & Setting & $|\mathcal{K}|$ & Ref. \\
\midrule
\multirow{2}{*}{\cellcolor{white}{\deoxysbcbig}}
  & 15/16 & $2^{115.7}$ & $2^{128}$ & $2^{371.7}$ & Rect. & RTK & 384 & \cite{EC24_ProbExt} \\
  & \cellcolor{gray!30}{15/16} & \cellcolor{gray!30}{$2^{115.7}$} & \cellcolor{gray!30}{$2^{128}$} & \cellcolor{gray!30}{$\bm{2^{331.7}}$} & \cellcolor{gray!30}{Rect.} & \cellcolor{gray!30}{RTK} & \cellcolor{gray!30}{384} & \cellcolor{gray!30}{Section~\ref{sec:deoxys384}} \\
\bottomrule
\end{tabular}
\end{table}
```

### Tier 2: Dense Technical & Audit Tables (Variable Dictionary, LFSR Specs, Guess-and-Filter / Precomputation Hash Tables)
- **Style**: Classic **full closed grid** (`|c|l|...|` + `\hline` / `\cline`, without `booktabs` rules), `\renewcommand{\arraystretch}{1.25}`, wrapped in `\resizebox{\linewidth}{!}` or fixed `p{...}` columns if wide.
- **Guess-and-Filter $\epsilon$ Table**:
  - 5 columns: `Guess | Determine $X_i$ | Filter | Quartets remain | $\epsilon_i$`
  - Use `\makecell[l]{...}` for multi-line state lists; color-code key-bridge lanes (`\textcolor{red}{1}`, `\textcolor{blue}{3}`) and mark bridge-deduced free subkey cells with `$^*$` (or red text with `†` footnote).
- **Precomputation Hash Table**:
  - Columns: `No. | Starting cells/bits | Involved subkeys | Deduced states | Filter condition | T & M | Remaining`
  - Underline input bits that determine table lookup size, or add a merged bottom row (`\multicolumn{4}{|l|}{Index Key : Stored Value}`) to make hash indexing 100% reproducible.
- **Statistical / Solver Benchmark & Genre-Specific Table Columns**:
  - **Third-Party / Beyond-Codebook TBC / Large-Memory DS-MITM Columns**: Embed designer `(D: 2^x / T: 2^y)` claims in Col 1 when non-standard; for beyond-codebook TBCs, split **`Key Size` (\eg `(183, 192]`) and `Tweak Size` (\eg `[0, 9)`)** into explicit twin columns; add `# keys`, `Weak Key Size` (`Full` vs `$2^{231}$`), `Can target all keys (✓/✗)`, or `Keyschedule (Yes/No)` (`AES-IND`); for large-table DS-MITM, split `Enc. | MAs` across `Key recovery | Offline | Data collection`; when two heterogeneous phases balance closely, display `$2^{240.13} + 2^{238.98}$`.
  - **Hash MitM & Sponge AEAD Columns**: Report both `Time-1 (Pseudo-preimage)` and `Time-2 (Preimage)` for hash MitM; format sponge AEAD rounds as `(r_init, r_proc, r_fin)` (\eg `(\star, 7, \star)`) alongside `NR/NM` and `KR/SR/F`.
  - **Early-Abort Dual-Column Audit Table**: For 5–8 step early-abort ID/KR attacks with parametric $2^n$ structures, list `Step | Guessed Subkeys | Remaining Pairs (in n) | Symbolic Time (E / MA) | Instantiated Time`.
  - **Heterogeneous $P_S$ & Step-Colored ASCII Trails**: Split Table 1 metrics with `\cmidrule` into **`Fastest Variant (Data | Time | Mem. | P_s)`** and **`P_s >= 0.80`**; for many-round bit-permutation SPNs, use a single-page **step-colored `.1*` ASCII truncated-differential table**.
  - **Fixed-Key Sampling, CP/MILP Benchmarks & 2026 Frontier Audit Tables**:
    - Report **Wilson score CIs** (`[low, high]`, `[E]`, `✘`) for sampling, and `bin solutions | byte-consistent S | Choice Points (CP) | CPU Time` (`> 24h`) for CP; when tabulating multi-stage native bit-ops (`Spectral Puncturing`), **sum exact big integers before dividing by $E_r$ and taking $\log_2$** (never sum $\log_2$ rows).
    - **Dual-Level Guessed-Key `x(y)` & Sieve/Solve Schedule Tables (`AC'26`, `2026`)**: Format guessed key counts as `x(y)` (`x` = independent round-key dim, `y` = post-key-schedule dim, negative `∆ = Before - After` flagging prior undercounts); in `t | Sieved | Solved | Key bits | \ell_{t-1} | s | f-s | T_t^{solve} | \ell_t`, print previously guessed key bits in `\textcolor{gray}{...}` and KS-deduced bits after `⇒`; in `sidewaystable` Partial-Sum tables (`ZIP`), print redundant key bits in gray, free KS bits in yellow, and recursive $S_0, S_1,\dots$ definitions in a merged footer.
    - **Query-Capped Split `Table 1a/1b`, Connector Trade-offs & Semantic Hex Witnesses**: Split query-capped results (`ChiLow-32`) into `Table 1a (Distinguishers: ST/MT, Per-tweak / Total Data)` and `Table 1b (Key-Recovery)`; include `#constraints | DF | Data | Connector | Brute-Force | Total` trade-off tables bolding the balanced row; print verifiable hex witness pairs/collisions ($\le 2^{45}$) coloring `00` gray, `??`/matched diffs red, and `**`/collision digests blue.
