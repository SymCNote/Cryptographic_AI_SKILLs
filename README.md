# Crypto Paper Search Skill (密码学与安全文献检索 Skill)

一套面向密码学与网络空间安全研究小组、可通过 Git 直接分享的 **Agent Skill + 本地混合检索工具**。

## 核心特点
- **全正规机器访问接口**：
  - **IACR ePrint**：官方 OAI-PMH 增量同步 + 官方 RSS
  - **arXiv**：官方 Atom API（本地缓存 `cs.CR` + 支持 `--live-arxiv` 跨领域实时补查）
  - **核心会议与期刊**：官方 Crossref API（按 ISSN）+ 官方 DBLP API（覆盖 19 个密码学核心会议 + 16 本期刊）
- **权威分级内置**：[config/venues.yaml](config/venues.yaml) 严格录入 **CACR 2025 / CCF 2026 / ICORE 2026** 分级，支持按等级筛选，并为未来扩展周报功能预留结构。
- **既省 Token 又准确**：
  - **查询扩展**：Agent 自动将检索词扩展为 2–3 组英文同义词/专业术语，一次批量查并去重。
  - **混合检索**：本地 SQLite **FTS5 (BM25) + `sqlite-vec` 语义向量 (`BAAI/bge-small-en-v1.5`, ONNX 离线免 PyTorch)** 双路 RRF 融合，离线/无模型时自动降级为 BM25。
  - **精简输出**：带原文链接的 Title + **3–5 句话简要内容总结**（基于标题与摘要，不下载整篇 PDF）。

---

## 组员 3 步快速上手

### 1. 克隆仓库并安装依赖
需要 Python 3.10+。

**方式 A（标准 Python venv，Windows PowerShell）：**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
```

**方式 B（如果你安装了 `uv`）：**
```bash
uv sync
```

### 2. 配置本地缓存路径与初始化（支持从 GitHub 一键拉取全组缓存）
数据默认保存在本机 `~/.cache/crypto-paper-search/papers.db`（不会污染 Git 仓库），你也可以随时自定义本地保存位置：

```bash
# 可选：自定义本地缓存路径与 GitHub 仓库（保存到本地 config/local.yaml，不进 Git）
python scripts/cache_github.py config --cache-path "D:\research\crypto_cache.db" --repo "owner/repo"

# 随时从 GitHub Release (cache-latest) 拉取全组共享缓存（自动安全合并，不丢本地已有记录）
python scripts/cache_github.py pull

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
  - 打开仓库的 **Actions** → **Update Shared Paper Cache** → 点击 **Run workflow**，云端会自动同步并覆盖更新 `cache-latest` Release（每天 02:00 UTC 也会自动定时执行）。

如果仓库里还没有 Release 缓存，也可以直接本地拉取官方接口：

```bash
# 同步最近 180 天 IACR ePrint（首次运行会自动下载轻量 ONNX 向量模型 ~60-130MB）
python scripts/sync_papers.py --source eprint --days 180

# 同步最近 200 篇 arXiv cs.CR
python scripts/sync_papers.py --source arxiv --arxiv-max 200

# 可选：同步核心会议与期刊近一年元数据（Crossref + DBLP）
python scripts/sync_papers.py --source venues --days 365
```

> **云端自动更新**：仓库内置 [.github/workflows/update-cache.yml](.github/workflows/update-cache.yml)，推到 GitHub 后每天自动定时同步并刷新 `cache-latest` Release，也支持在 GitHub Actions 页面一键手动触发。

查看本地缓存状态：
```bash
python scripts/sync_status.py
```

### 3. 在 AI 客户端里作为 Skill 使用（或命令行直接搜）
- 将本仓库目录添加到你的 AI 客户端（Antigravity / Claude Code / Cursor 等）的 Skills 目录，或在当前工作区直接对话：
  - **直接说“帮我搜论文”**：Agent 会自动弹出带默认值的格式化填写表单：
    ```yaml
    - Target (keywords): 
    - Span: 3 months
    - Sources: all except arXiv
    - Rank: all
    - Limit: none
    - Expand: auto
    - Live-arXiv: off
    - Cache-Path: default
    - Push-Cache: ask
    ```
    说明（位于复制框外）：`Target` 支持中英文自然语言描述；`Span` 支持 `7d/2w/3m/2y/2024-2026/all`；`Sources` 支持 `all / all except arXiv / 排除xxx / 指定会议期刊`；`Limit` 默认 `none`（不限制，按相关度排）；`Expand` 支持 `auto/strict`；`Live-arXiv` 默认 `off`；`Cache-Path` 可自定义本地缓存路径；`Push-Cache` 支持 `ask/yes/no`。
  - **也可以直接带关键词提问**：未填项自动套用默认值，并在结果顶部回显。
- 也可以直接在终端测试混合检索（支持 `--span` 精确时间跨度过滤）：
  ```bash
  python scripts/search_papers.py --queries "differential-like" "differential cryptanalysis" "parallel partition" --span "6 months" --limit 10 --format markdown
  ```

---

## 目录说明
```text
├── SKILL.md                  # Agent Skill 核心操作手册（查询扩展、混合检索、输出规范）
├── config/venues.yaml        # 权威会议/期刊清单与 CACR 2025 / CCF 2026 / ICORE 2026 分级
├── scripts/
│   ├── venues.py             # 配置与排序工具
│   ├── db.py                 # SQLite FTS5 + sqlite-vec 向量索引与缓存层
│   ├── sync_papers.py        # 正规接口增量同步（ePrint / arXiv / Crossref / DBLP）
│   ├── search_papers.py      # 批量查询扩展 + BM25/向量混合检索 + 跨领域实时 arXiv 补查
│   └── sync_status.py        # 缓存与同步状态检查
└── pyproject.toml            # 项目依赖声明
```
