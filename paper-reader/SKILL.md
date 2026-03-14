#---
name: paper-reader
description: "Academic paper reading, analysis, and Chinese summarization tool. Downloads papers from links (arXiv, DOI, direct PDF URLs), extracts full text and original figures, generates comprehensive structured Chinese summaries that preserve core definitions, formulas, architectures, and technical pillars. Outputs self-contained HTML and PDF with clean academic styling. Use when the user provides a paper link and wants to understand, summarize, review, or quickly read an academic paper. Trigger verbs: summarize paper, read paper, paper summary, 总结论文, 阅读论文, 解读论文, 论文摘要, 论文解读, /paper_reader."
license: MIT
---

# Paper Reader - 学术论文智能解读与总结

## Silent Execution Protocol

**CRITICAL — Read this section first and follow it throughout the entire execution.**

- Do NOT ask for confirmation to proceed at any step.
- Do NOT ask "should I continue?", "do you want me to...", or "is this okay?".
- Generate the full output in one go, from download to final PDF/HTML.
- If data is missing, use the defined defaults in the Error Handling section.
- If a step fails, log the error silently and continue with degraded output.
- Do NOT pause between steps to show intermediate results.
- Complete ALL steps (download → extract → summarize → HTML → PDF) in a single uninterrupted execution.
- The only acceptable output to the user is the final HTML file and PDF file.

## Overview

This skill transforms an academic paper link into a beautifully formatted, technically deep Chinese summary article. It handles the entire pipeline automatically:

**Input**: A paper link (arXiv URL, DOI, or direct PDF URL)
**Output**: Self-contained HTML file + PDF file, both in Chinese with academic styling

The output preserves the paper's original figures, core definitions, formulas, and architectural details — optimized for a researcher to quickly grasp the paper's technical essence without reading the full text.

## Workflow

### Step 1: Parse Link & Download PDF

Detect link type and download accordingly:

```bash
# === arXiv links ===
# Pattern: arxiv.org/abs/{ID} or arxiv.org/pdf/{ID} or arxiv.org/html/{ID}
# Extract ID (strip version suffix like v1 if needed for API), download PDF:
curl -L -o ./tmp/paper.pdf "https://arxiv.org/pdf/{ID}.pdf"
# Also fetch metadata:
curl -s "http://export.arxiv.org/api/query?id_list={ID}" -o ./tmp/arxiv_meta.xml

# === DOI links ===
# Pattern: doi.org/{DOI} or contains 10.xxxx/xxxxx
# Resolve via OpenAlex (free, no API key):
curl -s "https://api.openalex.org/works/doi:{DOI}" -o ./tmp/openalex_meta.json
# Extract PDF URL from open_access.oa_url field, then download

# === Direct PDF URL ===
# Pattern: ends with .pdf or Content-Type is application/pdf
curl -L -o ./tmp/paper.pdf "{URL}"
```

**Fallback chain for PDF download** (try in order, stop at first success):
1. Direct PDF URL from link
2. arXiv PDF endpoint
3. OpenAlex `open_access.oa_url`
4. Unpaywall API: `https://api.unpaywall.org/v2/{DOI}?email=paper-reader@example.com`

### Step 2: Extract Text and Figures

**MANDATORY**: Read [`extract_paper.py`](extract_paper.py) and run it:

```bash
# Install dependencies (use --break-system-packages if pip fails without it)
pip install -q PyMuPDF --break-system-packages 2>/dev/null || pip install -q PyMuPDF 2>/dev/null || pip install -q pdfplumber --break-system-packages 2>/dev/null || pip install -q pdfplumber 2>/dev/null

# Run extraction
python extract_paper.py ./tmp/paper.pdf ./tmp/paper_extract
```

This produces:
- `./tmp/paper_extract/full_text.txt` — Full paper text
- `./tmp/paper_extract/images/` — Extracted figures (PNG files)
- `./tmp/paper_extract/metadata.json` — Page count, image list, PDF metadata

**After extraction**: Read `full_text.txt` to understand the paper content. If the text is very long (>80000 characters), read it in sections rather than all at once.

### Step 3: Retrieve Supplementary Metadata

Attempt to enrich metadata from APIs (all optional, skip silently on failure):

```bash
# Semantic Scholar (free, no key) — for citation count, TLDR, fields of study
curl -s "https://api.semanticscholar.org/graph/v1/paper/{ID_OR_DOI}?fields=title,authors,abstract,citationCount,fieldsOfStudy,tldr,externalIds,url,venue,year,publicationDate,openAccessPdf" -o ./tmp/s2_meta.json

# For arXiv papers, also try:
curl -s "https://api.semanticscholar.org/graph/v1/paper/ArXiv:{ARXIV_ID}?fields=title,authors,abstract,citationCount,fieldsOfStudy,tldr,externalIds,url,venue,year,publicationDate" -o ./tmp/s2_meta.json
```

Extract from metadata:
- Title (English original)
- Authors and affiliations
- Publication date / venue
- Citation count
- Fields of study
- Code repository (if available in `externalIds` or paper text)

### Step 4: Generate Chinese Summary

Using the extracted full text, generate a **technically deep** Chinese summary following this exact structure.

**CRITICAL SUMMARIZATION PRINCIPLE — "Distill, Don't Dilute"**:
- Extract and preserve the paper's CORE TECHNICAL SUBSTANCE: definitions, formulas, architectures, algorithms, key data.
- DO NOT write vague overviews like "本文提出了一种新方法来解决X问题". Instead, write exactly WHAT the method is, HOW it works, and WHAT the key formulas/definitions are.
- Think of the output as a **technical cheat sheet** that lets the reader reconstruct the paper's core ideas without reading the original.

#### Output Article Structure

```
1. 标题区
   - 论文中文标题 (自行翻译)
   - 论文英文原标题
   - 作者 · 机构 · 发表时间/会议

2. 一句话总结 (TLDR)
   - 用一句中文概括论文最核心的贡献（不超过50字）

3. 论文概览
   - 列出论文的所有章节标题（中英对照）
   - 每个章节用1-2句话概括其核心内容
   - 格式示例:
     § 1 Introduction (引言) — 提出了X问题，指出现有方法的Y局限
     § 2 Related Work (相关工作) — 综述了A、B、C三类方法
     § 3 Method (方法) — 提出了Z框架，包含三个核心模块
     ...

4. 核心定义与本质
   - 论文提出的基本定义（MUST include formal definitions, 保留数学符号）
   - 论文的本质洞察（用1-2句话抓住 "这篇论文到底在说什么"）
   - 如有原文图片（架构图、概览图），在此处嵌入

5. 技术架构与核心概念
   - 完整的架构描述（组件、模块、数据流）
   - 每个核心概念的精确定义（保留英文术语+中文解释）
   - 关键公式/算法步骤（MUST preserve formulas in HTML notation）
   - 如有原文架构图/流程图，嵌入此处

6. 技术要点与关键机制
   - 论文的技术支柱（pillars）—— 每个支柱：名称 + 定义 + 作用 + 与其他支柱的关系
   - 关键设计决策与权衡 (trade-offs)
   - 与现有方法的本质区别

7. 实验结果与关键数据
   - 主要实验设置（数据集、基线方法、评估指标）
   - 关键结果数据（MUST use HTML table, 保留具体数字）
   - 如有结果对比图，嵌入此处
   - 如论文为综述类（无实验），改为：提出的评估框架/分类体系/关键发现

8. 创新点与局限性
   - 主要创新点（bullet list, 每点需具体）
   - 作者承认的局限性
   - 补充评价

9. 综合评价
   - 推荐指数: ★★★★☆ (1-5星)
   - 适合阅读人群
   - 一句话推荐语

10. 论文信息卡片
    - 原文链接
    - 代码仓库 (如有，否则标注 "未公开")
    - 关键词
    - 引用数
    - 所属领域
```

#### Summary Writing Guidelines

- **语言**: 中文为主，专有名词保留英文原文（首次出现时括号标注中文）
- **风格**: 技术精确但可读。宁可多保留一个公式，也不要多写一句空话
- **深度**: 总计 3000-5000 字。核心定义和技术架构部分应占 60% 以上篇幅
- **公式**: 论文中的关键公式 MUST 保留，用 HTML 上下标或 Unicode 数学符号呈现（如 π_θ 写为 π<sub>θ</sub>）
- **图片**: 论文原图必须包含，选取最核心的 3-6 张（架构图 > 流程图 > 结果图），放在最相关的段落旁
- **图片处理**: 提取的 PNG 图片须用 Python 压缩（resize to max 800px width, convert to JPEG quality 75）再转 Base64 嵌入
- **表格**: 实验结果/分类体系尽量用 HTML table 呈现，保留关键数字
- **禁止空话**: 不要写 "本文做出了重要贡献"、"该方法具有很大潜力" 等无信息量的句子

### Step 5: Generate HTML Output

**MANDATORY**: Read [`academic-template.html`](academic-template.html) for the complete HTML structure and CSS styling reference.

Generate a self-contained HTML file following the template:
1. Copy the CSS styling from the template exactly
2. Fill in each section with the summary content from Step 4
3. Embed extracted paper figures as **compressed** Base64 images:

```python
import base64
from PIL import Image
import io

def embed_figure(path, max_width=800, quality=75):
    """Compress and convert paper figure to Base64 JPEG for HTML embedding."""
    img = Image.open(path)
    if img.width > max_width:
        ratio = max_width / img.width
        img = img.resize((max_width, int(img.height * ratio)), Image.LANCZOS)
    buf = io.BytesIO()
    img.convert('RGB').save(buf, format='JPEG', quality=quality)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f'data:image/jpeg;base64,{b64}'
```

4. Save to `./outputs/{sanitized-title}-summary.html`

**Title sanitization**: Remove special characters, replace spaces with hyphens, truncate to 60 chars.

### Step 6: Convert HTML to PDF

Try multiple methods in order (stop at first success):

```bash
# Method 1: Playwright (preferred — usually pre-installed)
FULL_PATH=$(realpath ./outputs/{filename}.html)
npx playwright pdf "file://${FULL_PATH}" ./outputs/{filename}.pdf

# Method 2: Puppeteer (fallback)
npm install -q puppeteer 2>/dev/null
node html_to_pdf.js ./outputs/{filename}.html ./outputs/{filename}.pdf

# Method 3: If both fail, output HTML only
```

Read [`html_to_pdf.js`](html_to_pdf.js) if Puppeteer is needed and the script doesn't exist.

**Final output**: Report both file paths to the user.

## Error Handling (Silent Recovery)

| Scenario | Default Action |
|----------|---------------|
| PDF download fails on all sources | STOP and report: "无法下载论文PDF，请检查链接是否正确" (this is the ONLY case where stopping is allowed) |
| PDF text extraction returns empty | Try alternate extractor; if still empty, use only metadata (title + abstract) for a condensed summary |
| Images extraction fails | Continue without images; use text-only output |
| Semantic Scholar API fails | Skip metadata enrichment; use PDF-embedded metadata only |
| arXiv metadata API fails | Skip; use PDF-embedded metadata only |
| Paper text exceeds context limits | Process section by section; summarize each part independently then merge |
| Playwright PDF fails | Try Puppeteer; if also fails, output HTML only and inform user |
| pip install fails | Try with `--break-system-packages` flag; if still fails, try the alternate library |
| Chinese font missing in PDF | Use system fallback fonts; PDF may have slightly different typography |
| Unknown link format | Attempt direct download as PDF; if fails, report error |
| Paper has no figures | Generate output without figures; adjust layout accordingly |
| Publication date unknown | Default: "发表日期未知" |
| Citation count unavailable | Default: "引用数据暂无" |
| Code repository not found | Default: "未公开" |
| Images too large for embedding | Resize to max 800px width, convert to JPEG quality 75 before Base64 encoding |

## Few-Shot Examples

### GOOD Example (Correct Behavior — Technical Depth)

**User**: /paper_reader https://arxiv.org/abs/2301.00234

**Claude** (executes silently, outputs technically deep summary):
- "核心定义与本质" section contains the formal definition with math notation
- "技术架构" section explains each component precisely with preserved formulas
- "技术要点" section lists specific trade-offs with concrete examples
- Architecture diagrams from the original paper are embedded
- Evaluation metrics are presented in a structured table with real numbers

### ANTI-PATTERN #1: Vague Summary (FORBIDDEN)

**Claude** writes:
> "本文提出了一种新颖的方法来解决AI Agent的问题，具有很大的研究价值。作者从多个角度进行了分析..."

**Why this is wrong**: Zero technical substance. Reader learns nothing they couldn't guess from the title.

### ANTI-PATTERN #2: Interrupting Workflow (FORBIDDEN)

**Claude** writes:
> "我已经下载了论文，共15页。要我继续提取文本吗？"

**Why this is wrong**: Breaks the atomic workflow. Never ask for intermediate confirmation.

### ANTI-PATTERN #3: Dropping Formulas (FORBIDDEN)

**Claude** writes:
> "作者提出了一个Agent的形式化定义，包含策略、记忆、工具等多个组件。"

**Why this is wrong**: MUST include the actual definition: A = (π<sub>θ</sub>, M, T, V, E), then explain each symbol.

## Dependencies

Required packages (install silently if not available):

```bash
# Python packages (for PDF extraction + image processing)
pip install -q PyMuPDF Pillow --break-system-packages 2>/dev/null || pip install -q PyMuPDF Pillow 2>/dev/null
# Fallback text extractor
pip install -q pdfplumber --break-system-packages 2>/dev/null || pip install -q pdfplumber 2>/dev/null

# PDF generation (try in order)
# Option 1: Playwright (often pre-installed) — npx playwright pdf
# Option 2: Puppeteer — npm install puppeteer

# System packages (usually pre-installed)
# curl — for downloading papers and API calls
# fonts-noto-cjk — for Chinese font rendering in PDF
```

## File References

- [`extract_paper.py`](extract_paper.py) — PDF text and image extraction script
- [`academic-template.html`](academic-template.html) — HTML output template with academic CSS styling
- [`html_to_pdf.js`](html_to_pdf.js) — Puppeteer-based HTML to PDF conversion script (fallback)
