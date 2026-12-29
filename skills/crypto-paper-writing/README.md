# `crypto-paper-writing` — 密码学 LaTeX 排版规范、记号/复杂度自查与英文润色辅助 Skill

本目录为 [Cryptographic_AI_SKILLs](https://github.com/SymCNote/Cryptographic_AI_SKILLs) 套件中的 **LaTeX 模块化工程模板、TikZ/三线表排版、记号与复杂度一致性自查及中英文学术表达校对模块**（位于 `skills/crypto-paper-writing/`）。

本模块为 **纯 Markdown 规范库 + LaTeX/TikZ 模板文件，零 Python 与第三方运行依赖**，可单独挂载，也可与同仓库的 [`crypto-paper-search`](https://github.com/SymCNote/Cryptographic_AI_SKILLs/tree/main/skills/crypto-paper-search) 配合核对已有文献结果与 BibTeX 条目。

---

## 单独接入本模块（新环境一键提示词，零环境依赖）

如果你在新环境中只需要 LaTeX 模板排版、TikZ/表格代码生成与稿件记号/复杂度自查辅助（无需配置 Python 环境），可将下方提示词直接发给 AI Agent：

```text
请帮我从 https://github.com/SymCNote/Cryptographic_AI_SKILLs.git 单独接入 `crypto-paper-writing` LaTeX 排版与稿件自查辅助 Skill：
1. 将仓库克隆到本机固定目录（如 D:\Tools\Cryptographic_AI_SKILLs 或 ~/tools/Cryptographic_AI_SKILLs）；
2. 运行 `python scripts/install_skills.py --skills writing --force`（若无 Python，直接将 `skills/crypto-paper-writing` 软链接或目录联接到全局 Skills 目录，如 Antigravity 的 `~/.gemini/config/skills/crypto-paper-writing` 或 Claude Code 的 `~/.claude/skills/crypto-paper-writing`）；
3. 验证 `SKILL.md`、`references/` 与 `resources/` 下的 LaTeX / TikZ 模板文件全部可读。
```

---

## 主要辅助功能

1. **模块化多文件 LaTeX 工程结构与标准模板**：
   - 提供 `00_Main` + `1_Introduction` .. `99_Appendix` 分章组织规范，内置协作批注开关 `SetComment`、双盲行号补丁 `ReviewVersion`（修复 `align` 环境漏行号问题）、会议版/完整版同源开关 `FullVersion` 及修订高亮宏 `\rev{...}`；
   - 自带开箱即用的 Springer `llncs` 主模板、IACR `iacrcc` 主模板及两套 `standalone` TikZ 矢量图模板。
2. **数学记号分层、CP/MILP 声明式伪代码与双层表格排版**：
   - 统一四层数学字体语义（斜体状态标量、粗体向量/多胞体差分、等宽求解器变量与十六进制、无衬线轮运算宏）与三层密钥恢复参数体系；
   - 提供声明式 `algorithm2e` 建模伪代码 + 变量字典表排版规范、**无竖线 `booktabs` 主结果对比表**（`\cellcolor{gray!30}` 高亮）与 **闭合网格分步过滤表**，兼顾《密码学报》(JCR) 双语三线表与题注格式。
3. **单元级 / 比特级 / 海绵结构 / DS-MITM `standalone` TikZ 绘图规范**：
   - 内置四通道正交视觉编码（底色区分差分状态、$45^\circ$ 斜线纹理标示值依赖、粗彩色边框区分预猜测密钥与过滤点、格内数字/符号标示步骤与矛盾点）、比特级置换三遍 Z-order 去噪连线与 DS-MITM `3+1` 拆分视图规范。
4. **稿件记号/复杂度健全性自查与中英文表达校对**：
   - 内置提交前一致性核对清单（`Table 1` 与正文/附录指数核对、非对数空间主项求和、码本/相关调柄/弱密钥穷举基线、S-box 折算分母、连接表与统计假设适用边界、常见拼写与冗余句式清理）以及修改说明排版整理模板。

---

## 常用交互示例

- **初始化 LaTeX 工程与表格排版**：
  > 「基于 `llncs` / `iacrcc` 模板生成模块化分章 LaTeX 骨架，并排一张无竖线 `booktabs` 格式的 Table 1 结果对比表和一张 $\epsilon$ 分步过滤网格表。」
- **生成 `standalone` TikZ 矢量图代码**：
  > 「参考 `tikz-cellwise-attack-template.tex` 生成多轮状态网格的 `standalone` TikZ 代码，中间区分器折叠，外层按四通道正交图例标出预猜测边框、过滤位置、斜线值依赖与步号。」
- **稿件一致性自查与英文语法校对**：
  > 「按 `pre-submission-checklist.md` 帮我核对这几节 `.tex` 草稿中的复杂度指数求和、$\Delta/\nabla$ 差分符号一致性、双单位折算与常见拼写错误，并精简冗余英文句式。」
- **修订版本高亮与修改记录整理**：
  > 「在 LaTeX 中配置可开关的 `\rev{...}` 修订高亮宏，并按逐点修改清单整理技术澄清与页码对照说明。」

---

## 目录结构（按需渐进式加载）

```text
skills/crypto-paper-writing/
├── SKILL.md                                           # 核心排版准则、工作流与模块路由
├── README.md                                          # 本说明文档
├── references/
│   ├── academic-style-and-clarity.md                  # 技术表达清晰度、8 项精确性准则与冗余句式精简对照表
│   ├── latex-architecture.md                          # 模块化分章结构、统一宏系统、双盲/全版开关与 BibTeX 规范
│   ├── section-blueprints.md                          # 常见对称密码分析稿件章节组织参考
│   ├── specialized-domains-and-chinese-jcr.md         # 各细分分析方向记号约定与《密码学报》双语格式规范
│   ├── math-algo-tables.md                            # 字体语义分层、复杂度核对公式、CP 伪代码与双层表格规范
│   ├── figures-tikz-guide.md                          # 单元级/比特级/海绵/DS-MITM/统计图正交配色与 TikZ 指南
│   ├── academic-phrasebank.md                         # 常用英文学术过渡表达与中文密码学规范术语对照表
│   ├── revision-and-consistency-notes.md              # 修订差异跟踪 (\rev)、技术答复排版与 12 项数学健全性自查
│   └── pre-submission-checklist.md                    # 提交前记号一致性、复杂度算术与常见拼写核对清单
└── resources/
    ├── main-template-llncs.tex                        # Springer LNCS 主文件模板
    ├── main-template-iacrcc.tex                       # IACR CiC / ToSC 风格主文件模板
    ├── tikz-cellwise-attack-template.tex              # 单元级多轮状态网格与四通道图例 standalone TikZ 模板
    └── tikz-kr-outline-template.tex                   # 通用密钥恢复三段式轮廓 standalone TikZ 模板
```
