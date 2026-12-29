# Bilingual Cryptanalysis Phrasebank & Chinese Terminology Glossary

Concise, equation-first academic phrasing templates for top symmetric-key venues (`CRYPTO`, `EUROCRYPT`, `ASIACRYPT`, `ToSC`, `CiC`, `JoC`, `DCC`) and standardized Chinese cryptanalysis terminology & prose templates.

---

## 1. Opening, Gap Framing & Motivations

- **Establishing Primitive / Security-Margin Context**:
  - *"Over the past three decades, considerable research effort has been devoted to developing methods that accurately evaluate the security margin of block ciphers."*
  - *"Keeping the security margin of standardized primitives up to date is essential for maintaining trust in symmetric-key constructions."*
- **Pinpointing Overlooked Features or Imbalances**:
  - *"Firstly, we highlight the following features of [the tweakey schedule / primitive], which have received little attention and, to our best knowledge, have not been exploited in prior attacks:"*
  - *"While considerable effort has been directed toward constructing longer distinguishers, the associated key-recovery procedure has received comparatively less scrutiny."*
  - *"Examining previous [attacks] on [Cipher], we observe that the time complexities across different attack phases are severely imbalanced."*
  - *"Even though [key-guessing strategy] has received attention in both [Domain A] and [Domain B], its meaning differs fundamentally. In [A], it refers to ... In contrast, in [B], ..."*
  - *"However, prior models neglect [the cost $\epsilon$ of extracting unguessed key bits], implicitly assuming $\epsilon = 1$. In practice, $\epsilon$ can reach $2^{24}$, and this oversimplification may overlook faster attacks."*
  - *"Despite these advances, the memory requirements of existing [ID] attacks remain insufficiently understood and were often either left unspecified~\cite{...}, roughly approximated~\cite{...}, or underestimated~\cite{...}."*
  - *"Standard MILP/SAT models for impossible differentials are negative models certifying impossibility via solver infeasibility, which prevents embedding them directly into a positive optimization model for full key recovery."*
- **Precision on Implicit Assumptions (Fixed-Key / Markov / Minimal Guessed Subspace)**:
  - *"These assumptions make automated trail search tractable, but they replace the fixed key with an average over all keys, even though the key is fixed during an attack and $\mathbb{E}[1/p_{\mathbf{k}}] \neq 1/\mathbb{E}[p_{\mathbf{k}}]$ in general."*
  - *"Most existing works optimize how the key-recovery statistic is computed, whereas determining the smallest subspace of key bits that must actually be guessed has received less attention."*
  - *"We decouple key-recovery search from distinguisher search: given an input distinguisher, we model key recovery at the bit level under the actual key schedule and select between partial sums and FWHT at each step."*
  - *"Note that a property holding with high probability over a random key is a weak-key or key-averaged property. Here we fix the key first and sample only the public affine offset $a + X$."*
  - *"In standard differential-linear (\texttt{SDL}) attacks, a linear mask on the difference coincides with a linear mask on the state; this does not hold for \texttt{RDL} or \texttt{IDL}, where the two masks must be tracked separately."*
- **Transitioning to Research Questions & Multi-Round/DL Motivations**:
  - *"These observations motivate three natural questions: (1) ... (2) ... (3) ... These questions form the starting point of this paper."*
  - *"However, consecutive \Sbb layers are correlated: several individually compatible boomerang switches may become mutually incompatible when concatenated across multiple rounds."*
  - *"In previous works, artificial restrictions (\eg forcing cube variables into the CP-like kernel) were imposed to keep manual analysis tractable, yielding suboptimal solutions. Here we remove these restrictions and cover the complete first-round-linearizing solution space."*
  - *"Unlike ordinary differential probabilities or squared linear correlations, terms in a differential-linear hull may take either positive or negative signs; hence, summing over a subset of intermediate masks is not guaranteed a priori to yield a lower bound on the bias magnitude."*

---

## 2. Core Intuition, Generalization & Declarative Modeling

- **Distilling the Essence (Before General Math)**:
  - *"In essence, we guess selected internal state cells instead of a large set of subkey bits to reduce the total guessing space."*
  - *"In a nutshell, balancing the individual components of the time complexity ($T_0$ through $T_4$) makes the overall key recovery substantially more efficient."*
  - *"Since probabilistic transitions may occur in the extended rounds, we refer to the rounds involved in key recovery as the \textbf{outer part} and the remaining rounds as the \textbf{inner part}."*
- **Claiming Strict Subsumption**:
  - *"Notably, both the impossible-differential-style ($m'_b = m'_f = 0$) and boomerang-style ($m'_b = m_b, m'_f = m_f$) algorithms are special instances of our generic algorithm."*
  - *"Our algorithm includes the existing strategies as special cases and also covers intermediate partial pre-guessing configurations that were not considered previously."*
- **Introducing Toy Examples, `SAT/COP` Unification & Declarative Models**:
  - *"For clarity, we use three rounds of \deoxysbc as a toy example to illustrate our model."*
  - *"To clearly describe the constraints for [state testing], we present Algorithm~\ref{...}, which aligns step by step with the toy example in Figure~\ref{...}."*
  - *"Previous solver-based models detect distinguishers via unsatisfiability ($\mathsf{UNSAT}$) under fixed boundary patterns, which prevents direct optimization ($\mathsf{COP}$) of full key recovery; moreover, the longest distinguisher does not necessarily yield the fastest full-round attack."*
  - *"We state all propagation rules declaratively in CP/MILP so that each constraint can be checked directly against the toy example."*
  - *"Modeling $\mathsf{AddRoundKey}$ and $\mathsf{MixColumns}$ separately misses configurations where active differences in the key and state mutually cancel; hence, we model their composition $\mathsf{XOR\text{-}MC}$ jointly."*
  - *"To balance global optimality and solving runtime, each component of our model is equipped with a configurable switch."*

---

## 3. Applications, Standard Attack Blocks & Results

- **Beyond Full-Codebook Tweak Accounting**:
  - *"For the beyond full-codebook attack, tweaks are utilized to supply the required number of quartets. Let the number of tweaks be $2^t$. Under each of the four related tweakeys, we collect $y = 2^{\dots}$ structures of $2^{r_b}$ plaintexts each across $2^t = 2^{\dots}$ tweaks, yielding $\mathcal{D} = y \cdot 2^{r_b} \cdot 2^t = 2^{\dots}$ data per key and $\mathcal{Q} = 2^{\dots}$ quartets in total."*
- **$\epsilon$ Conversion & Non-Bottleneck Dismissal**:
  - *"Note that after this filtering step, only $2^{\dots}\cdot\mathcal{Q}_r$ quartets survive; consequently, the time cost of subsequent steps is negligible compared to $\epsilon_0$."*
  - *"Consequently, $\epsilon = \sum_i \epsilon_i \approx 2^{24}$ \Sbb lookups, \ie $\epsilon \approx 2^{24} \cdot \frac{1}{11 \cdot 16} \approx 2^{16.5}$ equivalent 11-round encryptions."*
- **Highlighting Improvements**:
  - *"Notably, we mount a 15-round attack on \deoxysbcbig, narrowing its security margin to a single round."*
  - *"Using the exact same distinguisher, previous key-recovery methods cannot cover as many rounds, confirming the net advantage of our flexible guessing strategy."*

---

## 4. Academic Diplomacy: Limitations, Concurrent Work & Polite Literature Corrections

- **Candid Limitations & Solver Boundaries**:
  - *"Returning $\mathsf{UNSATISFIABLE}$ indicates that, under the assumptions of our model (\eg round independence and deterministic truncated propagation), no such distinguisher exists for $r$ rounds; we do not claim this as an unconditional impossibility proof."*
  - *"All attack parameters output by our automatic tool were independently verified by hand, step by step, to rule out solver or modeling artifacts."*
  - *"We also searched for attacks on [Cipher-$n$-$2n$], where our MITM variant did not outperform the classical approach because balancing $|k_b|$ and $|k_f|$ at $k = 2n$ enlarges $|k_b \cup k_f|$."*
  - *"Although the designers of [Cipher] did not claim security in the related-key setting, evaluating its structural resistance against related-key attacks remains informative for understanding its security margin."*
- **4-Step Concurrent Work Footnote**:
  - *"A concurrent and independent work~\cite{...} (see ePrint archive record) also investigates [topic]. While~\cite{...} models [approach A], our work differs by integrating [our 2–3 specific components], achieving [objective comparison, \eg a 33-round attack with $2^{17}$ lower time complexity]."*
- **Polite Correction of Prior Literature & Trade-Off Diplomacy**:
  - *"In~\cite{...}, the time complexity was reported as $2^{206}$; however, after contacting the authors, we confirmed that [the data-generation term $2^{214}$] was inadvertently omitted."*
  - *"When reproducing~\cite{...} with our automated model, the constraints became infeasible under the claimed filter count $c_b + c_f$; relaxing the bounds reveals that... We contacted the authors of~\cite{...}, and they confirmed our observation."*
  - *"Note that the $n_i$ involved key bits counted by the MILP model may not be linearly independent, as exact algebraic rank calculation is beyond linear programming; we resolve this via a symbolic rank postprocessing step (Algorithm~1), finding almost optimal solutions within $\pm 2$ bits."*
  - *"Outer \Sbb{}es that are inactive in difference ($\Delta = 0$) may still alter concrete internal state values required by inner probabilistic conditions; we explicitly account for these value dependencies during key guessing."*
  - *"To be completely fair, we charge for all operations carried out during the attack, including the time and memory required to precompute lookup tables."*
  - *"Since an $m$-bit key-schedule relation links $\mathcal{K}_{\text{off}}$ and $\mathcal{K}_{\text{on}}$, we partition the attack into $2^m$ sub-attacks executed sequentially in streaming mode. This covers the full key space without any weak-key assumption and reduces the peak memory by a factor of $2^m$."*
  - *"One should distinguish between incompatible characteristics, which invalidate a claimed trail probability, and a genuine impossible boomerang distinguisher, where no quartet returns through any intermediate trail."*
  - *"Note that our attacks operate in the round-reduced (or nonce-misuse / weak-key) setting and do not contradict the designers' full-round security claims."*
  - *"Attacks on the same number of rounds trade off data, time, and memory differently; in particular, the previous full-codebook attack uses an unbalanced instance of the same decomposition and corresponds to the high-data end of the same attack family."*
  - *"For three recent attacks, we show analytically (independently of our tool) that the reported complexities do not follow from the stated key-equivalence or filtering arguments, while the underlying distinguishers remain valid."*
  - *"An infeasible division-property model proves balance for every fixed key, whereas a feasible trail only shows the limit of this proof method and does not rule out longer integral distinguishers."*
  - *"Because $p \mapsto 1 - (1-p)^m$ is strictly concave, substituting the key-averaged single-trial probability overestimates the detection rate; we therefore compute the acceptance probability for each key first and average over keys afterward."*
  - *"We reached out to the authors of~\cite{...}, and they confirmed our findings."*

---

## 5. Standardized Chinese Cryptanalysis Glossary & Templates (中文论文 / 学位论文 / 基金)

### Standard English–Chinese Term Mapping (Zero Awkward Literal Translation)
| English Term | 规范中文译法 | English Term | 规范中文译法 |
| :--- | :--- | :--- | :--- |
| Block cipher / Tweakable BC | 分组密码 / 可调分组密码 | Tweak / Tweakey / Subtweakey | 调柄 / 调柄密钥 / 子调柄密钥 |
| Tweakey schedule | 调柄密钥编排 | Single-key / Related-tweakey | 单密钥 / 相关调柄密钥 |
| Boomerang / Rectangle attack | 飞去来器攻击 / 矩形攻击 | Impossible boomerang (IB) | 不可能飞去来器攻击 |
| Impossible differential (ID) | 不可能差分攻击 | Differential-linear (DL) | 差分-线性攻击 |
| Sandwich framework / Quartet | 三明治框架 / 四元组 | BCT / UBCT / LBCT / DBCT | (上/下/双)飞去来器连接表 |
| Miss-in-the-middle | 中间相错技术 | Meet-in-the-middle (MITM) | 中间相遇技术 |
| Early abort / Pre-sieving | 早夭技术 / 预筛技术 | Key bridging / Strong key bridge | 密钥桥接 / 强密钥桥 |
| State-test technique | 状态测试技术 | Probabilistic extension | 概率扩展技术 |
| Arbitrary pre-guessing strategy | 任意预猜测策略 | Partial-sum technique | 部分和技术 |
| Beyond full-codebook attack | 超越全码本攻击 | Clustering effect / Security margin | 聚类效应 / 安全裕量 |
| Active cell / Filtering condition | 活动单元（活跃 S 盒）/ 过滤条件 | MILP / CP / SAT / SMT | 混合整数线性规划 / 约束规划 / 可满足性 / 可满足性模理论 |
| Neutral words / Degrees of freedom | 中立字 / 自由度（DoF） | Splice-and-cut / Feed-forward | 割接法 / 前馈机制 |
| Conditional cube / Ordinary cube | 条件立方变量 / 普通立方变量 | Sponge / Rate / Capacity | 海绵结构 / 吞吐率（外态）/ 容量（内态） |
| Polytopic / Supporting subspace | 多胞体密码分析 / 支撑子空间 | Compressed filter / List merging | 压缩滤波器 / 列表合并 |
| Differential vs. Diff. trail | 差分 vs. 差分特征（差分路径） | Division property / Division trail | 可分性质（可分性）/ 可分迹（禁译除法性质） |
| Integral 4 states (`A, B, C, U`) | 遍历（活跃）/ 平衡 / 常数 / 未知 | Differential uniformity / Branch number | 差分均匀度 / 分支数 |
| Positive / Negative solver model | 正向（可满足性）/ 负向（无解性）模型 | Hard S-box / Cross-ratio invariant | 硬 S 盒 / 交比不变量 |

### Chinese Academic Prose Templates
- **摘要与章节创新点闭环句**：
  - 「针对 [现有瓶颈] 的问题，本文深入剖析了 [结构机理]，提出了 [通用算法/联合搜索模型]。该模型将 [区分器] 与 [外围密钥恢复扩展] 纳入同一联合约束系统，实现了对 [$\epsilon$ / 强密钥桥 / 状态测试] 的精确刻画。将该模型应用于 [目标密码] 后，实现了 [X] 轮攻击 / 将时间复杂度降低了 [$2^k$] 倍。」
- **综述段尾自然引出本文**：
  - 「总体来看，现有工作虽在区分器构造与局部密钥恢复上取得进展，但对 [要素 A]、[要素 B] 与 [要素 C] 的联合自动寻优刻画仍不充分，这正是本文第 X 章重点解决的问题。」
- **严谨辩证声明（优势与限制）**：
  - 「需要指出的是，[某连接表/模型] 仅构成矛盾判定的充分条件而非充要条件；换言之，模型在预设假设下返回无解（UNSAT）并不等同于无条件的不存在性证明。」
