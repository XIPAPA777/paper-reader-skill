# Paper Reader - Claude Skill

A Claude Skill that transforms academic paper links into beautifully formatted, technically deep Chinese summaries.

## What It Does

Give it a paper link, get back a structured Chinese summary (HTML + PDF) that preserves:

- Core definitions and formal notations
- Key formulas and algorithms
- Architecture diagrams (original figures from the paper)
- Technical trade-offs and design decisions
- Evaluation metrics and experimental results

## Input / Output

| | Format |
|---|---|
| **Input** | Paper link (arXiv URL / DOI / direct PDF URL) |
| **Output** | Self-contained HTML + PDF, in Chinese with academic styling |

## Usage

### Claude Code

Place the `paper-reader/` folder in your project's `skills/` directory:

```
your-project/
├── skills/
│   └── paper-reader/
│       ├── SKILL.md
│       ├── extract_paper.py
│       ├── academic-template.html
│       └── html_to_pdf.js
```

Then use natural language to trigger:

```
帮我总结这篇论文 https://arxiv.org/abs/2601.01743
```

### Claude.ai

Go to **Settings > Features > Skills**, upload the `paper-reader/` folder.

### API

```bash
curl -X POST "https://api.anthropic.com/v1/skills" \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "anthropic-beta: skills-2025-10-02" \
  -F "display_title=Paper Reader" \
  -F "files[]=@paper-reader/SKILL.md;filename=paper-reader/SKILL.md" \
  -F "files[]=@paper-reader/extract_paper.py;filename=paper-reader/extract_paper.py" \
  -F "files[]=@paper-reader/academic-template.html;filename=paper-reader/academic-template.html" \
  -F "files[]=@paper-reader/html_to_pdf.js;filename=paper-reader/html_to_pdf.js"
```

## Trigger Keywords

The skill activates when you say things like:

- `帮我总结这篇论文 {link}`
- `解读一下这篇论文 {link}`
- `summarize this paper {link}`
- `read paper {link}`

## Workflow

```
Paper Link
    │
    ▼
┌─────────────────────┐
│  1. Download PDF     │  arXiv / DOI / Direct URL (with fallback chain)
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│  2. Extract Text +   │  PyMuPDF (primary) / pdfplumber (fallback)
│     Figures          │  → full_text.txt + images/
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│  3. Fetch Metadata   │  Semantic Scholar API + arXiv API
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│  4. Generate Summary │  Chinese, technically deep:
│                      │  definitions, formulas, architectures,
│                      │  trade-offs, evaluation metrics
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│  5. Generate HTML    │  Academic template + embedded figures (Base64)
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│  6. Convert to PDF   │  Playwright (primary) / Puppeteer (fallback)
└─────────┬───────────┘
          ▼
    HTML + PDF Output
```

## Output Structure

The generated summary follows this structure:

1. **Title** (Chinese + English)
2. **TL;DR** (one sentence)
3. **Paper Overview** (chapter-by-chapter with core points)
4. **Core Definitions** (formal definitions, math notation preserved)
5. **Technical Architecture** (components, data flow, key formulas)
6. **Technical Pillars** (design trade-offs, key mechanisms)
7. **Experimental Results** (tables with actual numbers)
8. **Innovations & Limitations**
9. **Rating & Recommendation**
10. **Paper Info Card** (link, code repo, keywords, citations)

## Dependencies

Installed automatically during execution:

- **Python**: PyMuPDF, Pillow (PDF extraction + image processing)
- **Node.js**: Playwright or Puppeteer (HTML to PDF)
- **System**: curl (downloading)

## License

MIT
