---
name: crypto-paper-search
description: Search, filter, and concisely summarize cryptography and security papers from official machine-readable interfaces (IACR ePrint OAI-PMH/RSS, arXiv Atom API, Crossref, DBLP) using local SQLite FTS5 + sqlite-vec hybrid search, structured input/output forms, and authoritative CACR 2025 / CCF 2026 / ICORE 2026 rankings.
---

# Cryptography & Security Paper Search Skill

Use this skill whenever the user asks to:
1. Search, discover, filter, or summarize cryptography / cybersecurity research papers (**Full Search Mode**);
2. Read the local paper cache during **paper reading, technical analysis, research discussions, or writing** whenever the user explicitly states they want to check/search papers or the cache (**Contextual Cache Lookup Mode**);
3. Deep-read a **specific named paper** on demand (e.g., extracting exact attack rounds, complexity tables, lemmas, or section details via `fetch_paper.py`, **On-Demand Single-Paper Deep Read Mode**);
4. Configure local cache path, pull the latest shared GitHub Release cache, or manually push cache when explicitly requested.

## Cross-Project Execution Rule (Important!)
This skill may be invoked from **any workspace or conversation**, where the current working directory (CWD) is NOT this skill's directory.
- Let `<SKILL_DIR>` be the directory containing this `SKILL.md` file (e.g., `D:\Tools\Cryptographic_AI_SKILLs\skills\crypto-paper-search` or `~/.gemini/config/skills/crypto-paper-search`).
- **Always** invoke the Python interpreter and scripts relative to `<SKILL_DIR>` (checking `<SKILL_DIR>/.venv` first, then the parent repository root `<SKILL_DIR>/../../.venv` if a shared venv is used):
  - Windows: `<SKILL_DIR>\.venv\Scripts\python.exe <SKILL_DIR>\scripts\<script>.py ...`
  - macOS/Linux: `<SKILL_DIR>/.venv/bin/python <SKILL_DIR>/scripts/<script>.py ...`
  - Fallback if `.venv` is absent: `uv run --project <SKILL_DIR> python <SKILL_DIR>/scripts/<script>.py ...` or system `python`.
- Never assume `scripts/` exists in the user's current project directory.

## Authoritative Scope & Rankings
- Venue list and rankings live in `<SKILL_DIR>/config/venues.yaml` (strictly derived from **CACR 2025**, **CCF 2026**, and **ICORE 2026**).
- Never guess or invent CACR/CCF/CORE grades; always report the exact values returned by `search_papers.py`.

---

## Mode Selection (Choose Based on User Intent)

### Mode 1: Contextual Cache Lookup & Explanation (读论文 / 分析 / 讨论时按需读取缓存)
**Trigger**: During paper reading, technical analysis, research discussion, or related-work brainstorming, the user asks about a concept, method, or key point in natural language **and explicitly states they want to check/search papers or the cache** (e.g., “帮我查下缓存里关于 strong key bridge 的论文并解释一下”, “讨论到这里，查一下论文库里有没有类似 parallel partition 的做法”).
- **Do NOT interrupt with the 7-field form.**
- Immediately extract 2–3 focused English cryptographic query groups from the user's natural-language question.
- Query the local cache directly via `search_papers.py` with `--span "all"` (unless user specifies a timeframe), `--exclude-venues arxiv` (unless user wants arXiv), `--mode hybrid`, `--limit 10`.
- **Output concisely for the ongoing discussion**:
  1. **关键点解释 / 分析支撑**（2–5 句话）：结合命中的缓存论文摘要，直接回答并解释用户询问的概念、技术思路或与当前讨论的关联；
  2. **相关文献参考**（Top 3–5 篇最相关，按相关度排序）：每篇给出 `[Title](exact-url)` + 来源/年份/等级 + 1–2 句与当前讨论点的直接关联说明。
  3. 严格遵守防幻觉原则：所有结论与引用均来自实际检索到的摘要，不编造细节。

### Mode 2: On-Demand Single-Paper Deep Read (点名精读单篇论文细节)
**Trigger**: ONLY when the user **explicitly names a specific paper** (e.g., “精读第 1 篇 / 查一下 `eprint:2026/3535` 的攻击轮数和复杂度表格 / 看看这篇文章第 3 节怎么建模的”).
- **NEVER** auto-download remote PDFs.
- Step A: Run `fetch_paper.py` to check if the paper is already parsed locally (or get its clickable links):
  ```bash
  <SKILL_DIR>/.venv/Scripts/python.exe <SKILL_DIR>/scripts/fetch_paper.py "eprint:2026/3535" --outline --query "Table" "RECTANGLE" "complexity"
  ```
- If `status == "link_only"`, **do NOT attempt to download the PDF**—present the clickable paper URL and PDF URL directly so the user can open/download it, and let them know they can pass the local PDF path (`--local-pdf "<path>"`) if they want section/table extraction.
- If the user provides a local PDF path (or it was already cached), pass `--local-pdf "<path>"` and inspect `--outline` / `--query` / `--pages "1-2,14"` rather than dumping the whole paper.
- Always cite exact page numbers in your explanation, and never fabricate numbers not present in the extracted text.

### Mode 3: Full Paper Search (完整格式化检索)
**Trigger**: The user initiates a dedicated literature search (e.g., “查论文”, “帮我搜论文”, or submits the search form).

## Step 0: Flexible & Interactive Input Prompting (Auto-Form + Natural Language)

All fields accept **free-form natural language** (Chinese, English, or mixed). Never reject or nitpick user phrasing—always infer intent and map it cleanly to parameters.

### Case A — User has NOT provided a search target yet
(e.g., user says “查论文” / “帮我搜论文” / “开始检索” without topic or keywords)

**Do NOT search yet.** Automatically present the following **clean, comment-free 7-field copyable form** with defaults, and place all field explanations **outside/below** the code block:

```yaml
- Target (keywords): 
- Span: 3 months
- Sources: all except arXiv
- Rank: all
- Limit: none
- Expand: auto
- Live-arXiv: off
```

Field notes (display directly below the copyable block, never inside it):
- **Target (keywords)**（必填）：支持关键词或自然语言描述，如“和 rectangle key recovery 相关的 tweakable block cipher 论文”
- **Span**：支持 `7d` / `2w` / `3m` / `2y` / `2024-2026` / `all` 或自然语言如“近半年”（默认 `3 months`）
- **Sources**：可选 `all` / `all except arXiv` / `eprint` / `conferences` / `journals` / `排除xxx` / 指定会议期刊（默认 `all except arXiv`）
- **Rank**：可选 `all` / `CACR A,B` / `CCF A`（预印本可按需保留或排除）
- **Limit**：`none`（不限制，按相关度排全量输出）或具体数字如 `10`（默认 `none`）
- **Expand**：`auto`（自动解析并扩展 2–3 组英文专业词）/ `strict`（仅按原词精确查）
- **Live-arXiv**：`off` / `auto` / `on`（默认 `off`）

> **First-time local cache setup only**: Check whether `<SKILL_DIR>/config/local.yaml` exists. Only on the very first run when `config/local.yaml` is missing, add one short line below the notes asking if the user wants to customize their local cache directory (default `~/.cache/crypto-paper-search/papers.db`). Once configured, never ask for `Cache-Path` again during searches.

### Case B — User HAS provided a target (either via the form or casual natural language)
- Fill any omitted fields with the exact defaults above (`Span: 3 months`, `Sources: all except arXiv`, `Rank: all`, `Limit: none`, `Expand: auto`, `Live-arXiv: off`).
- **Flexible Parsing Rule**:
  - For `Target`: if the user writes a natural-language sentence (e.g., “和 rectangle key recovery 相关的对 tweakable block cipher 相关的内容”), automatically decompose it into core English cryptographic concepts (e.g., `rectangle attack`, `key recovery`, `tweakable block cipher`, `related-tweakey`) before constructing query groups.
  - For `Sources`: naturally interpret expressions like `all except arXiv`, `排除arXiv`, `只要顶会和ePrint`, `只看期刊` into `--venues`, `--exclude-venues`, and `--venue-types`.
  - For `Span` & `Limit`: naturally interpret `近三个月` → `3 months`, `不限制` / `无` / `none` → `--limit 0`.
- Proceed directly to Step 1–4 and echo the resolved parameters in the output header so the user can easily tweak any field in a follow-up turn.

### Anytime GitHub Cache Commands
- Whenever the user asks to **pull all shared cache from GitHub** (e.g., “从 GitHub 拉取最新缓存” / “同步组内缓存”):
  ```bash
  python scripts/cache_github.py pull
  ```
  *(Pass `--db "<Cache-Path>"` if a custom local cache path is specified, and `--repo owner/repo` if not yet saved in `config/local.yaml` or git remote.)*
- Whenever the user asks to **push local cache to GitHub** or **configure local cache path / GitHub repo**:
  ```bash
  python scripts/cache_github.py push
  python scripts/cache_github.py config --cache-path "<path>" --repo "<owner/repo>"
  ```

---

## Step 1: Local-First Cache Check (Fast, Zero Unsolicited Network)
Before searching, quickly inspect the local cache:
```bash
<SKILL_DIR>/.venv/Scripts/python.exe <SKILL_DIR>/scripts/sync_status.py --json
```

**Strict Local-First Rule (Keep Every Search Under 2–4 Seconds):**
- If `total_papers > 0`, **ALWAYS search the local SQLite cache directly** (zero network requests).
- **NEVER** silently download the ~80 MB GitHub Release cache (`cache_github.py pull`) or run slow external Crossref/OpenAlex/ePrint network syncs during a normal search unless the user **explicitly asks** (e.g., “拉取最新缓存”, “联网补查”, or `Live-arXiv: on`).
- If `last_sync_at` is older than 3 days or the local cache does not cover the user's requested `Span`, **still return local cache results immediately**, and add one short note at the end showing the local cache date range and reminding the user they can say “拉取最新缓存” to refresh.
- Only if `total_papers == 0` (brand-new empty machine): pull from GitHub Release (`cache_github.py pull --replace`) if a repo is configured; otherwise run an initial sync (`sync_papers.py --source eprint --days 180`).
- When `Limit` is `none` / `无` / `unlimited`, pass `--limit 0` to `scripts/search_papers.py` and carefully screen all returned candidates so no genuinely relevant paper is dropped.

---

## Step 2: Query Expansion (`Expand: auto` vs `strict`)
- **`Expand: auto` (default)**:
  Expand the user's `Target (keywords)` into **2–3 focused English query groups** covering exact phrases, standard cryptographic synonyms, and abbreviations.
  - Example for `differential-like, parallel partition`:
    - Group 1: `"differential-like" OR "parallel partition"`
    - Group 2: `"differential cryptanalysis" OR "truncated differential"`
    - Group 3: `"partitioning cryptanalysis" OR "state partitioning"`
- **`Expand: strict`**:
  Do NOT expand synonyms; pass the user's exact keywords verbatim to `--queries`.

---

## Step 3: Execute Hybrid Search (BM25 + Local Semantic Vector, Ranked by Relevance)
Call `scripts/search_papers.py` in a **single batch** with `--queries`, `--span`, `--limit`, and optional filters:

```bash
python scripts/search_papers.py \
  --queries "differential-like" "differential cryptanalysis truncated differential" "parallel partition partitioning cryptanalysis" \
  --span "6 months" \
  --mode hybrid \
  --limit 20
```
*(Request `limit * 2` candidates from the script when needed so you can screen out irrelevant hits and still present the top `Limit` most relevant papers.)*

Parameter mapping:
- `Span` → `--span "<value>"` (supports `7d`, `2w`, `6 months`, `2y`, `2024-2026`, `all`)
- `Sources`:
  - `all` → omit `--venues`, `--exclude-venues`, and `--venue-types`
  - `conferences` / `journals` / `preprints` → `--venue-types conference` / `journal` / `preprint`
  - Specific IDs (e.g. `eprint,crypto,tosc`) → `--venues eprint,crypto,tosc`
  - Exclusions (e.g. `排除 arXiv` / `exclude arxiv`) → `--exclude-venues arxiv` (automatically disables `--live-arxiv` when `arxiv` is excluded)
- `Rank`:
  - `CACR A,B` → `--cacr A,B` (add `--keep-preprints` if the user wants to keep ePrint/arXiv alongside ranked venues)
  - `CCF A` → `--ccf A`
- `Live-arXiv`:
  - `on` → add `--live-arxiv --cache-live-arxiv`
  - `auto` → add `--live-arxiv --cache-live-arxiv` if local relevant hits are fewer than `Limit`
  - `off` → omit `--live-arxiv`

---

## Step 4: Formatted Output Specification (Strict)

Always sort the final selected papers **by relevance descending** (highest relevance first) and output using this exact 3-section structure:

```markdown
## 检索摘要
- **Target**: `<original keywords>`
- **Expanded Queries**: `<group 1>` | `<group 2>` | `<group 3>` (or `strict (no expansion)`)
- **Span**: `<YYYY-MM-DD ~ YYYY-MM-DD>` (`<requested span>`)
- **Sources / Rank**: `<sources>` · `<rank>` · **Mode**: `Hybrid (BM25 + Vector)` (or `BM25`)
- **Result**: 召回 `<N>` 篇，按相关度筛选展示 Top `<M>`

---

## 文献列表

1. **[Paper Title](https://exact-url-from-tool)**
   - **来源**: `<Venue Name>`（若为 ePrint 且 `published_venue` 或 `publication_info` 非空，追加标注如 `已录用/发表: SAC 2026`）· **日期**: `<YYYY-MM-DD>` · **等级**: `CACR: X | CCF: Y | CORE: Z` · **ID**: `<paper_id>`
   - **作者**: `<First 3 authors + et al.>`
   - **摘要总结**: （3–5 句话简要总结：第 1 句说明研究对象/问题；第 2–3 句说明核心方法或技术思路；第 4–5 句说明主要结果或性能/复杂度改进。）

---

## 简要归类
- （命中 ≥ 3 篇时附 2–3 句话，按技术路线快速归纳本次检索结果。）
```

### Anti-Hallucination Rules
- Every URL MUST come verbatim from the script output; never guess or fabricate URLs.
- Base the 3–5 sentence summary strictly on the retrieved title and abstract. If a record has no abstract, write “仅获取到书目元数据（无摘要），暂不展开内容总结” instead of inventing details.

*(Note: Because GitHub Actions automatically maintains the shared `cache-latest` Release, do NOT prompt to push cache after normal searches. Only run `cache_github.py push` when the user explicitly asks to push cache.)*
