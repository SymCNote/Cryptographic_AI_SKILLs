# Visual Grammar, Figure Architecture & TikZ Guide

Vector PDF figure layout and standalone TikZ conventions for cell-wise SPNs, bit-permutation ciphers, AEAD/sponge modes, DS-MITM, and statistical verification plots.

---

## 1. Universal Figure Rules

1. **100% Vector Output**: Compile all schematic, trail, and plot figures to vector `.pdf` (never raster `.png` screenshots of state grids). Match math labels to LaTeX Computer Modern (`$X_r, \Delta STK_r, E_b$`).
2. **Standalone TikZ Compilation**: Keep heavy multi-round or bit-level TikZ code in standalone `.tex` files (`\documentclass{standalone}`), compile to `figs/*.pdf`, and insert via `\includegraphics[width=...]{figs/...}` so main-paper compilation stays fast. Ready-to-compile starter templates live in [tikz-cellwise-attack-template.tex](../resources/tikz-cellwise-attack-template.tex) and [tikz-kr-outline-template.tex](../resources/tikz-kr-outline-template.tex).
3. **Self-Contained Visual Legends & Captions**:
   - Every multi-round attack figure MUST include a clean bottom (or whitespace-tucked dotted-box) legend mapping every fill color, hatching pattern, border color, and step number.
   - Reinforce abbreviations, equivalent-key shifts (\eg `eqk` above `\SR`), and color meanings in `\caption{...}` so the figure is self-explanatory.

---

## 2. Four-Channel Orthogonal Visual Grammar for Cell-Wise Attack Figures

Used across `\deoxysbc`, `\joltikbc`, `\skinny`, `\skinnyev`, `\aes`, and `\craft`:

### Orthogonal Encoding Channels (4 Independent Layers on Each $4\times 4$ Cell)
Do NOT invent random rainbow colors. Encode orthogonal properties on separate visual channels:

1. **Channel 1 — Cell Fill Color (Differential Status)**:
   - **White** `RGB(255, 255, 255)`: Zero difference (`dV = 0`)
   - **Neutral Gray** `RGB(172, 172, 180)`: Arbitrary / truncated nonzero difference (`dV = 2`)
   - **Azure Blue** `RGB(48, 180, 255)`: Fixed nonzero **internal state** difference (`dV = 1`; print hex byte/nibble inside cell, \eg `76`, `4a`, `5`)
   - **Bright Green** `RGB(0, 255, 0)`: Fixed nonzero **subtweakey (`STK`)** difference (separates key differences visually from state differences in dense grids)
   - *(Optional highlight)*: **Bright Yellow** when highlighting a zero-difference cell whose concrete value is still required.
2. **Channel 2 — Diagonal Hatching Texture `///` (Value Involvement)**:
   - Overlay black $45^\circ$ diagonal hatching (`pattern=north east lines`) onto any fill color (white, gray, or blue) to mean **"Value is needed / can be determined during key recovery"** (`vV = 1` / `detV = 1`).
3. **Channel 3 — Thick Colored Cell Borders (Pre-Guessing & Filtering Roles)**:
   - **Thick Red Frame**: Pre-guessed subtweakey cell (`STK`, `gEK = 1`) needed to fast-filter pairs/quartets.
   - **Thick Orange Frame**: Pre-guessed *equivalent* subtweakey cell (`eqSTK`).
   - **Thick Magenta Frame** (or **Thick Black Frame** in step-numbered toy figures): **Filter** position (`frSB = 1` or `frMC = 1`) where impossible/wrong pairs or quartets are discarded.
4. **Channel 4 — In-Cell Markers (Steps, State Tests & Contradictions)**:
   - **Bold Black Integer `0..S`**: Processing step index `s` in $\epsilon$ calculation (`0` = pre-guessing phase).
   - **Bold Red Integer** or **Red $\mathcal{T}$ / italic `e`**: Cell tested via **State Test** and cells/subkeys consequently **eliminated**.
   - **Solid Red Circle (white hex inside) + Red Cross `×` between states**: **Contradictory point** (\eg $\text{BCT}(\mathtt{0x76}, \mathtt{0xc1}) = 0$).

### Multi-Round Page Layout Conventions
- **2 Rounds Per Row**: Place two rounds horizontally per row to fill `\linewidth` cleanly; place `\Delta STK_r` symmetrically on the far left / far right (routing via crisp top/bottom orthogonal arrows into `\oplus`), or as a $2\times 4$ half-height grid directly below `\oplus` for half-state tweakey ciphers like `\skinny`.
- **Phase Dividers & Sandwich Collapsing**:
  - For medium-length trails (10–15 rounds, \eg `\deoxysbc`): show all rounds and separate phases with a full-width gray dashed line labeled `Extension ↑  ---  ↓ Distinguisher` and `Distinguisher ↑  ---  ↓ Extension`.
  - For long trails (20–38 rounds, \eg `\skinny`, `\craft`): **collapse the inner distinguisher** into a centered full-width white box (`22-round IB distinguisher` or `22-round rectangle distinguisher: {X_5 - X_{27}}`), dedicating 100% of visual detail to the outer key-recovery rounds $E_b$ and $E_f$.
- **In-Cell Indices, Cumulative Byte Offsets & Inline Glyphs**:
  - Print tiny cell indices `0..15` inside reference grids—or print **hex permutation-tracking indices `0..f` directly inside `STK_r` grids** (`EC'23`) so cross-round tweakey reuse is visible at a glance.
  - **`AES-256` Dual-Track Layout**: Place the staggered 2-period key schedule on the left track (with diagonal staircase $\oplus$ chains, `SB`+`<<<` on even-to-odd vs. `SB`-only on odd-to-even blocks, and **cumulative byte-offset labels `0, 16, 32, ..., 128`** at the top-left of every $4\times 4$ block) paired with a compact 2-grid-per-round state track and right-side round braces; in nonlinear-KS cells, distinguish **guessed key value** (orange circle) from **guessed key difference** (cyan circle / green square).
  - **Inline Visual Glyphs, Dual Value/Diff Tracks & Step-Ledger Grids (`ToSC'19`, `EC'26`, `AutoKR'26`)**:
    - Embed miniature `1em x 1em` $4\times 4$ grid icons directly inside prose steps, wire headers, and `Algorithm` headers (`ToSC'19`, `JoC'25`); use orange/brown numbered-step badges for dual-branch partial-sum MITM (`EC'26`), or green-guess / blue-deduced / red-arrow ($\overrightarrow{k},\overleftarrow{k}$) cells for inbound `MitM-GnD` Rebound (`ToSC'26`); for multi-step Guess-and-Determine (`CR'11`), align a top value track (`X_r, Y_r, W_r`) above a bottom difference track (`\Delta X_r, \Delta Y_r, \Delta W_r`).
    - Stack a **step-numbered SPN state grid** (`0..S` inside state cells) directly above a borderless `booktabs` step ledger showing cross-cell XOR basis indices (`X16[10] \oplus X16[14]`), or draw a clean wire-free **$r \times 32$ Round $\times$ Column Step-Number Matrix** (`AutoKR'26`) to reveal interleaved $E_b \leftrightarrow E_f$ guessing switches.
    - For oversized-key impossible polytopic trails (`2026`), print reachable tuple cardinality bounds **`\beta^3 (2^{280})`** in red beside every round state label; for parallel half-state decompositions (`CRAFT ToSC'26`), color halves Blue/Orange with **colored-dot cells** for cross-half guesses, **two-color diagonal stripes** for shared matched cells, and in-cell `$\oplus$` for nibble-sum guesses; for `ZIP` dual-branch PRFs, route parallel tracks into a bottom `$\oplus \to C$` node; for `Break-and-Fix` cubes, shade bit-register heatbars by algebraic degree (`deg-0` gray, `deg-1` blue, `deg-2` green, red-framed `deg-3` break bit).
  - **Multi-Round Switch, Truncated Boomerang, Minimalist ID & `ToSC'27` B&W-Friendly Layouts**:
    - Frame multi-round boomerang switches across parallel $E_0 / E_1$ tracks with a **bold red dashed $E_m$ focus box** (`ToSC'19`), or embed a **3-block right-margin verification ledger** (`\Delta TK/\nabla TK` + probability/SNR ledger + experimental `p_th vs p_exp` row) on truncated boomerang figures (`EC'23`).
    - For B&W-print-safe ID/KR figures (`ToSC'27`), render nonzero state differences with $45^\circ$ black hatching, coral-pink $k_r/etk_r$ grids above $\oplus$, an orange dashed distinguisher box, and red `×` / blue `\lightning` contradiction markers; for positive `{0, *}` ID models (`CRYPTO'25`), split cells diagonally (**top-left red triangle** = forward `*`, **bottom-right blue triangle** = backward `*`) with thick colored group borders marking deduced new zeros (`z=1`).
    - For $4\times 32$ bitsliced ciphers (`ARADI`, `EC'26`), draw horizontal `31..0` column-indexed 4-row strips printing identical letters (`A, B, a, b`) inside initial-structure bits that share a key-aligned XOR equation; in nonlinear-KS deduction appendices (`JoC'25`), color known bytes `\textcolor{blue}{...}`, newly deduced bytes `\textcolor{red}{...}`, and mark 1-byte filter equations with trailing `◀` (`\blacktriangleleft`).

---

## 3. Progressive 3-Round Toy Example Series

When explaining a multi-component automatic model (Section 4), avoid forcing readers to decode constraints on a 15-round figure. Draw a **single 3-round Toy Example** ($r \in \{6,7,8\}$ of $E_f$) and present layered views:
1. `toy_overview.pdf`: Complete combined view of the 3 rounds with dotted-box legend tucked into the bottom-right empty space.
2. `toy_statetest.pdf` (paired with `Algorithm 1`): Strips step numbers to show only tested cell $\mathcal{T}$ and propagated eliminations `e` (\eg testing 1 state byte eliminates 5 subkey bytes).
3. `toy_epsilon.pdf` (paired with `Algorithm 2`): Overlays step indices `0..5` and thick filter frames, coloring state-test-linked steps in red.
4. `toy_KB.pdf` (paired with `Algorithm 3`): Isolates four $4\times 4$ tweakey grids aligning $h^{15}(\mathtt{vSTK}_0)$ with $\mathsf{MC}^{-1}(\mathtt{vSTK}_{15})$ using color-matched dashed column boxes and formula $\mathtt{vRd^0 = JTable[\textcolor{magenta}{3}, \textcolor{blue}{4}] = 12}$.

---

## 4. Bit-Oriented Cipher Attack Figures (`draw_main.tex` Standard)

To prevent 64-bit or 128-bit permutation wiring from turning into unreadable black clutter, apply 5 techniques:

1. **Parameterized `em` Grid**: Lay out 16 nibble columns horizontally at `2.8em` pitch; fix vertical layer offsets (`\Delta Z_r` $\rightarrow$ `\oplus` $\rightarrow$ `RK_r` $\rightarrow$ `\Delta X_{r+1}` $\rightarrow$ `GS` $\rightarrow$ `\Delta Y_{r+1}` $\rightarrow$ `6.5em` permutation zone $\rightarrow$ `\Delta Z_{r+1}`). For 128-bit states, split each round into two stacked 16-S-box rows (`[127-64]` and `[63-0]`).
2. **Staggered 64-Bit Header Indices**: Alternate even bits (`j=0,2` at `-8.35em`) and odd bits (`j=1,3` at `-8.1em`) at `scale=0.4` above the top state so all 64 bit numbers never collide.
3. **Stub-Diagonal-Stub Wiring**: Give each nibble 4 port anchors (`0.5em, 0.9em, 1.3em, 1.7em`) with `0.45em` vertical stubs top and bottom before the diagonal permutation segment.
4. **3-Pass Z-Order Layering (Grayscale De-Noising)**:
   - *Pass 1* (`[help lines]`, thin light gray): Draw all 64 background permutation wires.
   - *Pass 2* (`[semithick, black]`): Overdraw active structural propagation wires.
   - *Pass 3* (`[semithick, #fb4c1f]` warm vermilion for $E_b$; `[semithick, blue]` for $E_f$): Overdraw critical filtering / key-deduction wires on top.
5. **Half-Cell Overlay & Warm/Cool Key-Reuse Palette**:
   - Use warm tones for $E_b$ (`pink` guessed subkey bits, `#ef7a82` coral active S-boxes) and cool tones for $E_f$ (`#70f3ff` cyan newly guessed subkey bits, `#44cef6` sky-blue active S-boxes).
   - **Key-reuse visual encoding**: Paint **reused subkey bits in $E_f$ with $E_b$'s `pink` color** (or bold red master-key indices in two-tier key boxes below S-boxes), using half-width `1.5em` rectangle overlays when only 1 of the 2 subkey bits on an S-box is reused/guessed.
   - Center slightly wider-than-margin bit-level figures cleanly in LNCS via:
     `\makebox[\textwidth][c]{\includegraphics[width=1.15\textwidth]{figs/attack_gift64.pdf}}`.

---

## 5. Schematic Diagrams, AEAD Modes & Data Plots

1. **Key-Recovery Outline Schematics (`outline_kr.pdf` / `GCRA.tex` / `BDMA.tex`)**:
   - Build in `standalone` TikZ on an integer grid (`1x1` cells, `very thick` boxes for $E_b, E_d, E_f$, `fill=black!50` neutral 50% gray for active subspaces $r_b, \dim_\alpha, \dim_\beta, r_f$ and subkey bars $k_b, k_f$, `|<-` / `->|` dimension calipers, and `$\underbrace{...}$` braces). When outer boundaries are non-round-aligned S-box frontiers, draw **vertical wavy frontier lines** instead of straight round dividers.
   - For partial-sum dimension reduction, draw a **cyan $45^\circ$-hatched stepped bar** inside $E_f$.
   - For 3D quartet boomerang/sandwich diagrams (`ibbct dis.pdf`), draw parallel skewed planes $(P_1..P_4 \leftrightarrow C_1..C_4)$ with **red dashed upper differences** ($\alpha, \beta$), **blue dashed lower differences** ($\gamma, \delta$), and a light-blue slashed $E_m$ box when $\Pr(E_m)=0$.
2. **Overview & Strategy Coverage Diagrams**:
   - *Architecture Overview* (`IB_framework.pdf`): Minimalist black-and-white nested rectangular hierarchy, dashed internal divider, bold black module titles with light-gray 1-line subtitle descriptions.
   - *Strategy Space Matrix* (`algo.pdf`): Rounded-corner split pills (`[m'_b | m'_f]`) with left brace, white fill for `= 0`, soft radial green/magenta gradient for `0 < m' < m`, and solid green/pink fill for `= m`.
3. **AEAD Mode Diagrams (`GIFT-COFB_outline2.pdf` / `HyENA_outline2.pdf`)**:
   - Low-saturation pastel mint green for standard $E_K$ / feedback blocks; **pastel pink fill** exclusively on the attacked message-processing $E_K$ block (matching prose *"highlighted in red/pink in Figure X"*).
4. **Complexity Trend & Statistical Verification Plots**:
   - *Complexity vs. Rounds & Data-Budget Pareto Plots*: Export vector PDF from Matplotlib/pgfplots using **triple redundant encoding** (color + linestyle + marker: `r-o`, `g--*`, `b--^`), integer values printed cleanly above markers without overlap, and **colored vertical dashed lines** partitioning regime-change intervals. For probabilistic extensions under bounded data, plot $\log_2 T$ vs. $\log_2 D$ Pareto step curves with a top dashed horizontal exhaustive-search line and isolated prior-work scatter points.
   - *Experimental Probability, Wrong-Key Zero-Panel & Fixed-Key KDE Plots (`ToSC'25–'26`, `2026`)*:
     - **Separate Left Zero-Class Panel (`ToSC'26`)**: In $\log_2 p_G$ wrong-key quasidifferential histograms, place $p_G = 0$ in a **dedicated narrow left Zero-Class Panel** (never jammed onto $\log_2$) and annotate multi-decade empty gaps with double-headed span arrows (`"no class within a factor of 2^{44}"`); use broken Y-axes (`//`) when zero spikes coexist with Gaussian modes.
     - **Fixed-Key Signed Bias/Correlation KDE Histograms (`ToSC'25`, `LibFWHT'26`)**: Across 100–10,000 fresh master keys, overlay empirical histogram + KDE curve with vertical dashed lines for signed mean $\mu$ (red/amber), $\mu\pm\sigma$ or $\pm\text{RMS}$ (green), and moment-matched random-permutation baseline, annotating sign-retention $\rho = \bar{c}^2/\text{rms}^2$.
     - *Sorted Key-Space Step, Empirical $P_S$ & Solver Bar Plots*: Overlay predicted blue vs. empirical red step/success curves (`i.i.d.` solid vs. `structured` dashed); draw a top horizontal baseline (`4306.9s`) on solver runtime bar charts.
5. **ARX, 4-Wise Mix-Basis, Local-Zero Counterexample & Connector Diagrams**:
   - *4-Wise Quartet & Diagonal Split Cells (`AC'26`, `2026`)*: Draw 3D parallelepiped quartet geometry for 4-wise boomerangs and split overlaid $E_0/E_1$ cells diagonally (**upper-left blue / lower-right yellow**); use split-diagonal bit cells + **circular zoom loupe** on ARX/AndRX single-bit contradictions; to refute local `DLCT=0` stitching (`2026`), route warm downward diff arrows and cool upward mask arrows into a purple rounded central S-box.
   - *Quasidifferential Trails, Connector Brackets & Key-Reduction Wiring*: Color **differences in orange/blue** and **quasidifferential linear masks in blue/red** across data + key-schedule tracks (`ToSC'25`); in NLFSR binary trail tables (`TIT'25`), highlight feedback tap columns in red; frame `SHA-3` connectors with **top nested brackets (`2r / 3r Connector`) + middle dashed equation ovals $(y_i, E_{y_i})$ + bottom SAT phase braces** (`2026`); in partial-decryption key-reduction wiring (`AC'26`), color initial active wires **black**, Fourier-eliminated dependencies **red**, KS-bridged dependencies **orange**, and finally guessed independent key bits **blue** (or draw 128-bit 4-color `anchor / context / local-variable / free` master-key ribbons for equivalence-class counting).
   - *Early-Abort List Pipeline & Subkey Ladder Timelines*: Illustrate multi-stage pair sieving via a horizontal 4-box pipeline (`List L_1 -> List L_2 -> List L'_3 -> List L_4`) annotated with bucket range (`0..2^{32}-1`), per-bucket load, and surviving pair count $N_i$ (`JoC'18`); visualize 4-key related-subkey boomerangs with 4 parallel horizontal timelines ($K_C, K_A, K_B, K_D$) bifurcating at the ladder-switch boundary (`AC'09`), and plot DL supporting-subspace bias convergence ($\log|V|$ vs. $\log|\text{bias}|$) against a solid horizontal empirical baseline (`JoC'17`).

---

## 6. Hash, Sponge (Keccak / Xoodoo / Ascon) & Cube Attack Figures (`EC'21`, `FSE'18`, `EC'23`)

1. **AES-like PGV MitM Dual-Track Architecture (`EC'21`)**:
   - Draw the feed-forward loop wrapping around the left of the main vertical encryption track (`#SB^r -> #SR^r -> #MC^r -> #AK^r`) and align the key/message schedule track `k_r` on the far right.
   - Color code: **Blue** (`forward`), **Red** (`backward`), **Gray** (`constant`), **White** (`uncertain`), **Purple** (`match`), plus **`/` diagonal hatching (`bypassed`)** when composite `XOR-MC-RULE` skips an intermediate `#AK` state; print inverted **`C`** inside cells where DoF is consumed for constant impact, and place a full-width bottom **`Config: (λ+, λ-) & (DoF+, DoF-, DoM)`** ledger banner for instant DoF auditing.
2. **Keccak ($5\times 5\times w$) vs. Xoodoo ($4\times 3\times 32$) 3D Coordinates & Slice Grids**:
   - **Axis Warning**: In Keccak `5x5` lane top-views, `(0,0)` is at the **top-left** ($x$ right, $y$ **downward**); in Xoodoo `4x3` grids, **$y$ is opposite** (`y=0` bottom row, `y=2` top row—always state *"The order in $y$ is opposite to Keccak"* in the caption).
   - **Key Pack Grayscale Lane Maps (`FSE'18`)**: Shade secret `Key` lanes **dark gray**, fixed `Padding/Constant` lanes **light gray** (splitting a single cell proportionally left/right if partially padded), and controllable `Nonce/Message` lanes **white**.
   - **Multi-Slice Landscape Bit Grids (`EC'23`)**: Rotate full-state bit grids $90^\circ$ (15–16 slices per page); **explicitly insert two $1\times 5$ parity-bar rows $C^{(r)}$ and $D^{(r)}$ between $A^{(r)}$ and $\theta^{(r)}$**; overlay 5-color fills (`Gray/Blue/Red/Green/White`) with thick yellow/dark-blue borders for Red/Blue DoF consumption, `0/1` static bit conditions, and `m` match bits.
3. **Ascon $5\times 64$ 2D Bit Arrays & Sponge Mode Diagrams**:
   - Label Ascon $5\times 64$ bit matrices **big-endian from `63` (left) to `0` (right)** to match $64$-bit right-rotations `>>`; stack $S_0 \to S_{0.5} \to S_1$ vertically, coloring conditional cube bits ($\mathcal{V}_0$) **red** and ordinary cube bits ($\mathcal{V}_1$) **gray** so same-column quadratic collisions stand out visually.
   - Draw Sponge/Duplex modes as horizontal dual-rail buses (top `Rate r`, bottom `Capacity c`); for multi-block conditional MitM, draw diagonal condition-control arrows from prefix block $M_1$ into the final block's `MITM` episode box.

---

## 7. DS-MITM `"3+1 View"` Standalone TikZ Architecture (`AC'18`, `EC'23`, `ToSC'26`)

Avoid cramming DS-MITM distinguisher hatching, outer envelopes, and online equivalent-key guesses into one unreadable mega-figure. Split into **`3+1` clean standalone views** (`scale=0.35`, `1x1` cells, `\fill` layers first, `\draw[step=1] grid` + orthogonal `|-` arrows last):
1. **`Distinguisher` View ($E_1$ Only)**: `Type-X` forward diff = `north east lines` (`///`); `Type-Y` backward determination = `north west lines` (`\\\`); linear overlap = white `XXX`; active DoF-consuming S-box match `Type-Z` = **`\fill[red]` + `XXX`**; `Non-full Key Addition` cut cells = light blue fill + column cut integers (`0 0 2 0`) under `MC`; `Key-Sieve` cut cells = cyan circle; bottom quantitative ledger: `$\mathbf{B}_{\text{off}}: 50 \quad \mathit{Cut}_{\text{Nonfull}}: 17 \quad \mathit{Cut}_{\text{Keysieve}}: 2$`.
2. **`Keyrecovery` View (Outer $E_0 + E_2$ Envelope)**: Collapse $E_1$ into a single `... Distinguisher ...` arrow; highlight active `Type-M` ($E_0$) and `Type-W` ($E_2$) state cells in solid `red` (omitting key grids).
3. **`GuessedValue` / Value-Constraint Lookup View**: Mount external $K_r$ and $\mathsf{MC}^{-1}(K_r)$ grids onto the folded skeleton; color online computed states & guessed subkeys `orange` (for value-constraint lookups `ToSC'26`, fill backward-known `D=1` coral red, forward-needed `H=1` mint green, **diagonal green/red split + `⋆`** for lookup-index cells $\mathcal{J}_t = D\land H$, and `✓` for table-supplied keys $\mathcal{K}_t$).
4. **`Keyschedule` & Determination Flow DAG Views (`AC'18`, `Autoguess`, `zeroplus`)**:
   - Stack master-key bit arrays vertically, shading bridged/guessed master-key bit indices in `green` (or mark target involved subkeys with `×`, dark-red fill for the minimal guess basis $G$, and light-green fill for bridged subkeys).
   - For **Determination Flow DAGs**, color known inputs `blue`, guessed basis nodes `red`, and deduced nodes `green`, drawing **solid arrows** for primary derivations and **dashed arrows** for secondary derivation paths (early-abort filters).
   - For **Partial-Sum Step Matrices (`zeroplus`)**, print step integers `0..S-1` in active cells with 5 fills (`red` guessed key, `orange` balanced cell, `light purple` determined, `dark blue` stored in parity-table index, `gray` unvisited involved).
