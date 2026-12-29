# Cryptographic AI Skills (密码学科研检索与 LaTeX 排版自查 Skills 套件)

一套面向密码学与网络空间安全研究的、可通过 Git 直接分发与复用的模块化 **Agent Skills 套件**。仓库采用标准 `skills/<skill-name>/` 物理分目录与根目录 [`plugin.json`](plugin.json) 双模组织，既支持在 **Antigravity / Claude Code / Codex / Cursor** 中**整套挂载**，也支持**按需单独选装其中任意一个 Skill**：

| 模块目录 | 功能定位 | 运行依赖 |
| :--- | :--- | :--- |
| **[`skills/crypto-paper-search/`](skills/crypto-paper-search/)** | **密码学与安全文献检索 Skill + 本地混合检索工具**（ePrint / arXiv / 19 会议 + 16 期刊、CACR 2025 / CCF 2026 / ICORE 2026 权威分级、SQLite FTS5 + `sqlite-vec` 本地极速检索与 GitHub Release 共享缓存） | Python 3.10+ |
| **[`skills/crypto-paper-writing/`](skills/crypto-paper-writing/)** | **密码学 LaTeX 排版规范、TikZ/三线表模板与记号/复杂度一致性自查辅助 Skill**（模块化多文件 LaTeX 骨架、`llncs`/`iacrcc`/《密码学报》排版、正交 TikZ 模板、稿件记号/复杂度算术核对与英文语法精简校对） | **零依赖**（纯 Markdown + LaTeX/TikZ 模板） |

---

## 新项目 / 新环境一键接入（直接复制提示词给 AI Agent）

在任意新项目或新电脑打开 AI 客户端（如 **Antigravity / Claude Code / Codex / Cursor**），根据需要选择**全套接入**或**单选接入**提示词直接发给 Agent，即可自动完成克隆、依赖安装、全局 Skill 注册和最新缓存拉取：

### 方式一：全套一键接入（同时挂载 `文献检索` + `LaTeX 排版与一致性自查`）

```text
请帮我接入并配置密码学科研 AI Skills 套件（仓库：https://github.com/SymCNote/Cryptographic_AI_SKILLs.git）：
1. 将该仓库克隆到本机固定目录（如 D:\Tools\Cryptographic_AI_SKILLs 或 ~/tools/Cryptographic_AI_SKILLs），在 `skills/crypto-paper-search` 目录内创建 Python 虚拟环境（`.venv`）并执行 `pip install -e .` 安装依赖；
2. 在仓库根目录运行 `python scripts/install_skills.py --skills all --force`（若当前为 Claude Code / Codex / Cursor，对应加上 `--client claude` / `codex` / `cursor`），将 `crypto-paper-search` 与 `crypto-paper-writing` 分别挂载/链接到全局 Skills 目录（如 Antigravity 的 `~/.gemini/config/skills/`），确保以后在任意新项目和新对话中都能自动识别并跨目录调用；
3. 使用 `skills/crypto-paper-search/.venv` 运行 `skills/crypto-paper-search/scripts/cache_github.py config --repo "SymCNote/Cryptographic_AI_SKILLs"`（以及我指定的本地缓存路径，如不指定则用默认路径），并执行 `cache_github.py pull --replace` 从 GitHub Release (`cache-latest`) 拉取最新共享文献缓存；
4. 完成后运行 `python scripts/install_skills.py --status` 与 `sync_status.py` 验证以下功能全部可用：
   - 完整检索：说“查论文”时弹出纯净可复制的 7 字段默认表单（框外附字段说明），支持中英文自然语言解析、同义词扩展、BM25+向量混合检索及 3–5 句简要总结；
   - 读论文 / 分析 / 讨论时随时读取缓存：我在读论文、做文献分析、方案讨论或调研时，只要自然语言提问并声明需要去查论文/查缓存，不弹大表单，直接读取本地 cache 中的相关论文并结合上下文给出精简解释与文献链接；
   - 按需单篇精读（不自动下载远端 PDF）：当我明确点名某篇论文（如 `eprint:2026/3535`）时，先给出可点击的原文/PDF 链接；若我提供了本地下载好的 PDF 路径，再调用 `fetch_paper.py --local-pdf` 抽取大纲与目标页/片段；
   - 随时拉取云端缓存：任意项目里说“拉取最新论文缓存”即可从 GitHub Release (`cache-latest`) 更新本地底库；
   - LaTeX 排版与稿件一致性自查：支持模块化 LaTeX 模板生成、`booktabs` 三线表与 `standalone` TikZ 图表排版、记号/复杂度指数核对与英文表达润色校对。
```

### 方式二：按需单选接入（只装其中一个 Skill）

- **仅接入文献检索 Skill**：将上方第 2 步命令改为 `python scripts/install_skills.py --skills search --force`；
- **仅接入 LaTeX 排版与自查辅助 Skill（无需安装 Python 依赖）**：克隆仓库后仅执行 `python scripts/install_skills.py --skills writing --force`（或直接将 `skills/crypto-paper-writing` 软链接/目录联接到全局 `skills/` 目录）；
- **整包作为原生 Plugin 挂载（Antigravity / Claude Code 可选）**：执行 `python scripts/install_skills.py --mode plugin --force`，即可通过根目录 [`plugin.json`](plugin.json) 将整个仓库作为单个插件包挂载到 `plugins/cryptographic-ai-skills` 统一启停（脚本会自动清理同名独立 Skill 链接避免重复加载）。

> **日常高频口令速查**（配好后在任意对话中直接说）：
> - `查论文` → 弹出 7 字段纯净可复制表单，进行完整专题检索
> - `读论文 / 做分析 / 讨论时问某关键点 + “帮我查下论文缓存并稍微解释”` → 不弹表单，直接读取本地 cache 里的论文并结合上下文解释
> - `精读 eprint:2026/3535，查一下它的攻击轮数和复杂度表格` → 按需抓取单篇本地 PDF 关键页并带页码引用回答
> - `拉取最新论文缓存` → 一键从 GitHub Release (`cache-latest`) 同步云端最新底库到本地
> - `基于 llncs / iacrcc 模板构建分章 LaTeX 骨架，或排一张无竖线 booktabs 结果表 / standalone TikZ 状态网格图` → 触发 LaTeX & TikZ 规范排版
> - `帮我核对这几节 .tex 中的复杂度指数求和、差分记号一致性、双单位折算与拼写/表达精简` → 触发稿件自查与语法校对

---

# Part I: Crypto Paper Search Skill (`skills/crypto-paper-search`)

## 核心特点
- **全正规机器访问接口**：
  - **IACR ePrint**：官方 OAI-PMH 增量/全量同步 + 官方 RSS（自动解析 `Publication info` 匹配已录用会议/期刊及对应分级）
  - **arXiv**：官方 Atom API（本地缓存 `cs.CR` + 支持 `--live-arxiv` 跨领域实时补查）
  - **核心会议与期刊**：官方 Crossref API（按 ISSN + `cursor=*` 游标分页，支持 10 年全量同步）、OpenAlex API 与 Semantic Scholar 批量摘要/会议名补全，覆盖以下 **19 个密码学核心会议 + 16 本期刊**：
    - **19 个会议**：CRYPTO、EUROCRYPT、ASIACRYPT、ESORICS、FSE、PKC、FC、CT-RSA、Inscrypt、PQCrypto、SAC、ACNS、ACISP、ISC、CANS、Indocrypt、ICISC、Africacrypt、ICICS
    - **16 本期刊**：Journal of Cryptology、IEEE Transactions on Information Theory (TIT)、IEEE Transactions on Information Forensics and Security (TIFS)、Science China Information Sciences (SCIS)、Designs, Codes and Cryptography (DCC)、IET Information Security、Information Processing Letters (IPL)、密码学报 (JCR)、Computers & Security、Journal of Information Security and Applications (JISA)、IACR Communications in Cryptology (IACR CiC)、Cryptography and Communications (CCDS)、软件学报、计算机学报、电子学报、IACR Transactions on Symmetric Cryptology (ToSC)
- **权威分级内置**：[skills/crypto-paper-search/config/venues.yaml](skills/crypto-paper-search/config/venues.yaml) 严格录入 **CACR 2025 / CCF 2026 / ICORE 2026** 分级，支持按等级筛选，并为未来扩展周报功能预留结构。
- **既省 Token 又准确**：
  - **自然语言与查询扩展**：支持中英文自然语言随意描述需求，Agent 自动拆解并扩展为 2–3 组英文专业词，一次批量查并去重。
  - **混合检索**：本地 SQLite **FTS5 (BM25) + `sqlite-vec` 语义向量 (`BAAI/bge-small-en-v1.5`, ONNX 离线免 PyTorch)** 双路 RRF 融合，离线/无模型时自动降级为 BM25；日常检索严格走本地缓存（2–4 秒响应，零静默外网拉取）。
  - **三模式输出**：专题检索输出“带原文链接 Title + 3–5 句话简要总结”；在**读论文、做其他分析或研究讨论**时，可随时按需读取本地 cache 中的论文精简解释；**点名某篇具体论文**时，再按需通过 `fetch_paper.py` 抽取本地 PDF 大纲或指定页/关键词片段，平时 0 额外开销。

---

## 手动 3 步快速上手

### 1. 克隆仓库并安装检索依赖
需要 Python 3.10+。

**方式 A（标准 Python venv，Windows PowerShell）：**
```powershell
git clone https://github.com/SymCNote/Cryptographic_AI_SKILLs.git
cd Cryptographic_AI_SKILLs\skills\crypto-paper-search
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
```

**方式 B（如果你安装了 `uv`）：**
```bash
git clone https://github.com/SymCNote/Cryptographic_AI_SKILLs.git
cd Cryptographic_AI_SKILLs/skills/crypto-paper-search
uv sync
```

### 2. 配置本地缓存路径与初始化（支持从 GitHub 一键拉取缓存）
数据默认保存在本机 `~/.cache/crypto-paper-search/papers.db`（不会污染 Git 仓库），也可以随时自定义本地保存位置（以下在 `skills/crypto-paper-search` 目录下执行）：

```bash
# 可选：自定义本地缓存路径与 GitHub 仓库（保存到本地 config/local.yaml，不进 Git）
python scripts/cache_github.py config --cache-path "D:\Antigravity\paper_cache" --repo "SymCNote/Cryptographic_AI_SKILLs"

# 随时从 GitHub Release (cache-latest) 拉取最新共享缓存（首次建议加 --replace 直接复用云端预计算向量；日常默认自动安全合并）
python scripts/cache_github.py pull --replace

# 搜索/同步后，随时可选地将本地最新缓存推送到 GitHub Release
python scripts/cache_github.py push
```

#### 如何将本地缓存 Push 到 GitHub Release（首次认证说明）
`cache_github.py push` 通过 GitHub Release API 上传 `papers-cache.db.gz`（不会写入 Git 代码分支），支持以下 **3 种方式**（任选其一）：

- **方式 1：使用 Personal Access Token（推荐，跨平台通用）**
  1. 在 GitHub 右上角头像 → `Settings` → `Developer settings` → `Personal access tokens` 生成一个 Token（经典 Token 勾选 `repo`，Fine-grained Token 给目标仓库开 `Contents: Read and write`）。
  2. 在终端设置环境变量后推送（Windows PowerShell）：
     ```powershell
     $env:GITHUB_TOKEN="你的_github_token"
     python scripts/cache_github.py push
     ```
     *(如需长期免输，可运行一次 `setx GITHUB_TOKEN "你的_github_token"` 后重开终端。macOS/Linux 使用 `export GITHUB_TOKEN="你的_github_token"`。)*
- **方式 2：使用 GitHub CLI (`gh`)**
  1. 安装 [GitHub CLI](https://cli.github.com/) 并执行一次 `gh auth login`；
  2. 之后直接运行 `python scripts/cache_github.py push`，脚本会自动调用 `gh` 上传。
- **方式 3：免本地 Token，直接用云端 GitHub Actions 刷新缓存**
  - 打开仓库的 **Actions** → **Update Shared Paper Cache** → 点击 **Run workflow**（可自定义 `days`，如 `7`、`180` 或 `3650` 拉近 10 年），云端会自动同步并覆盖更新 `cache-latest` Release（每天北京时间 03:17 / 19:17 UTC 也会自动定时增量刷新）。

如果仓库里还没有 Release 缓存，也可以直接本地拉取官方接口：

```bash
# 同步最近 180 天 IACR ePrint（首次运行会自动下载轻量 ONNX 向量模型 ~60-130MB）
python scripts/sync_papers.py --source eprint --days 180

# 同步最近 200 篇 arXiv cs.CR
python scripts/sync_papers.py --source arxiv --arxiv-max 200

# 可选：同步核心会议与期刊近一年元数据
python scripts/sync_papers.py --source venues --days 365
```

查看本地缓存状态：
```bash
python scripts/sync_status.py
```

### 3. 注册为全局 Skill 并使用（或命令行直接搜）
- **一键跨平台全局挂载（在仓库根目录执行，免管理员权限）**：
  ```powershell
  # 同时挂载两个 Skill（或传 --skills search / --skills writing 按需单选；支持 --client antigravity|claude|codex|cursor|workspace）
  python scripts/install_skills.py --skills all --force

  # 查看挂载状态
  python scripts/install_skills.py --status
  ```
  *(也可手动挂载单个目录，如 Windows PowerShell：`cmd /c mklink /J "$env:USERPROFILE\.gemini\config\skills\crypto-paper-search" "<仓库路径>\skills\crypto-paper-search"`。)*
- **在对话中直接说“查论文”**：Agent 会自动弹出 7 字段纯净可复制的默认表单（框外附说明；本地缓存路径仅在首次未配置时询问一次）：
  ```yaml
  - Target (keywords): 
  - Span: 3 months
  - Sources: all except arXiv
  - Rank: all
  - Limit: none
  - Expand: auto
  - Live-arXiv: off
  ```
  说明（位于复制框外）：`Target` 支持中英文自然语言描述；`Span` 支持 `7d/2w/3m/2y/2024-2026/all`；`Sources` 支持 `all / all except arXiv / 排除xxx / 指定会议期刊`；`Limit` 默认 `none`（不限制，按相关度排）；`Expand` 支持 `auto/strict`；`Live-arXiv` 默认 `off`。
- **在读论文、做分析或讨论时随时读取本地 cache**：无需填表，只要在自然语言提问中声明需要查论文/查缓存，Agent 就会直接从本地 cache 检索相关论文并结合当前上下文给出简要解释与原文链接。
- **按需单篇精读（不自动下载远端 PDF，在 `skills/crypto-paper-search` 下执行）**：
  ```bash
  # 未提供本地 PDF 时：直接返回可点击的原文与 PDF 链接（不发网络下载请求）
  python scripts/fetch_paper.py "eprint:2026/3535"
  # 自行下载到本地后：解析大纲并检索关键词所在页码片段（自动缓存纯文本）
  python scripts/fetch_paper.py "eprint:2026/3535" --local-pdf "D:\Downloads\3535.pdf" --outline --query "RECTANGLE" "Table"
  # 仅读取指定页码
  python scripts/fetch_paper.py "eprint:2026/3535" --pages "1-2"
  ```
- **也可以直接在终端测试混合检索**：
  ```bash
  python scripts/search_papers.py --queries "differential-like" "differential cryptanalysis" "parallel partition" --span "3 months" --exclude-venues arxiv --limit 0 --format markdown
  ```

---

# Part II: Crypto Paper Writing & Typesetting Skill (`skills/crypto-paper-writing`)

面向对称密码分析稿件的 **LaTeX 工程模板、TikZ/三线表排版、记号与复杂度一致性核对及中英文表达校对工具**（纯 Markdown + `.tex` 模板，零第三方依赖，详见 [skills/crypto-paper-writing/README.md](skills/crypto-paper-writing/README.md)）：

- **模块化多文件 LaTeX 工程与模板**：内置 Springer `llncs` 与 IACR `iacrcc` 标准主文件模板（分章 `\input`、协作批注开关 `SetComment`、双盲公式行号补丁 `ReviewVersion`、会议版/完整版开关 `FullVersion` 与修订高亮宏 `\rev{...}`）。
- **记号分层、CP/MILP 伪代码与双层表格规范**：统一四层数学字体语义与三层密钥恢复记号；区分 **无竖线 `booktabs` 主对比表** 与 **闭合网格步骤明细表**，支持《密码学报》(JCR) 双语三线表与题注格式。
- **正交视觉语法与 `standalone` TikZ 模板**：内置单元级 $4\times 4$ 四通道正交图例模板、通用密钥恢复轮廓模板、比特级置换三遍 Z-order 连线及 DS-MITM `3+1` 拆分视图规范。
- **提交前记号与复杂度算术自查清单**：覆盖 `Table 1` 与正文/附录指数对齐、非对数空间主项求和、码本/相关调柄/弱密钥穷举基线、S-box 折算分母、连接表与统计适用条件及常见拼写/冗余句式精简校对。

---

## 目录说明
```text
Cryptographic_AI_SKILLs/
├── plugin.json                              # 原生 Plugin 清单（支持 --mode plugin 整包挂载）
├── .claude-plugin/plugin.json               # Claude Code 插件兼容清单
├── README.md                                # 套件总文档与新环境一键接入指南
├── scripts/
│   └── install_skills.py                    # 零依赖跨平台安装器（支持按需单选/全量挂载与多客户端）
├── .github/workflows/
│   └── update-cache.yml                     # GitHub Actions 每日增量更新与手动回溯构建共享缓存
└── skills/
    ├── crypto-paper-search/                 # [Skill 1] 密码学与安全文献检索 Skill
    │   ├── SKILL.md                         # Agent Skill 核心操作手册（跨项目执行、三模式检索、输出规范）
    │   ├── README.md                        # 单模块快速接入说明
    │   ├── pyproject.toml                   # Python 项目依赖声明
    │   ├── config/venues.yaml               # 权威会议/期刊清单与 CACR 2025 / CCF 2026 / ICORE 2026 分级
    │   └── scripts/
    │       ├── venues.py                    # 配置、排序与 ePrint 录用会议匹配工具
    │       ├── db.py                        # SQLite FTS5 + sqlite-vec 向量索引与本地配置层
    │       ├── sync_papers.py               # 正规接口增量/全量同步（ePrint OAI-PMH/RSS、arXiv、Crossref 游标分页）
    │       ├── search_papers.py             # 批量查询扩展 + BM25/向量混合检索 + 自动摘要补全
    │       ├── fetch_paper.py               # 按需单篇本地 PDF 文本提取与大纲/关键词/指定页精读
    │       ├── cache_github.py              # 本地缓存路径配置 & GitHub Release pull/push 工具
    │       └── sync_status.py               # 缓存覆盖范围与同步状态检查
    └── crypto-paper-writing/                # [Skill 2] 密码学 LaTeX 排版、TikZ/表格模板与一致性自查 Skill
        ├── SKILL.md                         # 排版工作流、记号规范与模块路由
        ├── README.md                        # 排版与自查辅助使用说明
        ├── references/                      # 9 个按需加载的 LaTeX/表格/TikZ/术语/一致性自查参考模块
        └── resources/                       # llncs/iacrcc 主模板与 2 套 standalone TikZ 矢量图模板
```
