# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## About This Project

Personal portfolio website for Sai Kiran, hosted on GitHub Pages at `saikiran92.github.io`. Pages are generated from Jinja2 templates by a small Python build script (`build.py`). The generated HTML is **not** committed: on every push to `main`, the GitHub Actions workflow `.github/workflows/pages.yml` runs `build.py` and deploys the result to GitHub Pages (the repository's Pages source must be set to "GitHub Actions"). Pull requests run the same build as a check, without deploying.

## Development Workflow

1. Edit source files: templates in `templates/`, or a post's `content.html` / `meta.yaml` under `posts/<slug>/`.
2. To preview locally, install the dependencies once and build:

```bash
pip install -r requirements.txt
python3 build.py
```

3. Serve the result with any static file server:

```bash
python3 -m http.server 8000
```

4. Commit only the source files and push to `main` (or merge a pull request); the workflow builds and deploys the site.

Generated files (`index.html`, `posts.html`, `projects.html`, `index.json`, and every `posts/<slug>/index.html`) are git-ignored. Never edit them by hand: edit the corresponding template or source file instead.

## Architecture

### Build system (`build.py`)

- Loads Jinja2 templates from `templates/` via `Environment(loader=FileSystemLoader(...))`.
- `load_posts()` reads every `posts/<slug>/meta.yaml` + `posts/<slug>/content.html`, computes reading time, and sorts by `date_iso`.
- `build_posts()` renders `templates/post.html` for each post → `posts/<slug>/index.html`.
- `build_posts_list()` renders `templates/posts_list.html` → `posts.html`.
- `build_index_json()` writes `index.json` (used by Fuse.js search on `posts.html`).
- `build_page()` renders `templates/index_page.html` → `index.html`, and `templates/projects_page.html` → `projects.html`.

### Templates (`templates/`)

- **`base.html`** — shared HTML shell (nav, theme toggle script, footer, `main.js`)
- **`index_page.html`** — homepage: bio intro, Experience, Education, Skills
- **`post.html`** — individual blog post layout, including TOC sidebar/mobile panel driven by `meta.yaml`'s `toc` list
- **`posts_list.html`** — blog post listing (`posts.html`)
- **`projects_page.html`** — projects page

### Post source (`posts/<slug>/`)

- **`meta.yaml`** — title, dates, description/summary, tags, `toc` (list of `{id, label}` entries rendered as the Contents sidebar — only include entries for headings that should appear there), and `search_content` for Fuse.js
- **`content.html`** — the post body. `<h2>` = top-level section, add a matching `toc` entry. `<h3>` = sub-subheading (e.g. numbered steps within a section) — do **not** add these to `toc`.
  - Highlighted statements: `<div class="theorem">…</div>` (tinted box). Add `data-label="Theorem"` (or `Lemma`, `Guess`, …) to show a small label above it. `<div class="problem-statement">` is the same box for puzzle statements.
  - Margin notes: put `<span class="sidenote">…</span>` inside a paragraph, right after the word it refers to. `main.js` numbers them; on screens 1200px and wider they sit in the right margin, on narrower screens readers tap the number to open them.

### Generated output (git-ignored, built in CI)

- `index.html`, `posts.html`, `projects.html`, `index.json`, `posts/<slug>/index.html`

### Shared assets

- **`style.css`** — all shared styles; CSS custom properties including `--accent` (#c8612a amber)
- **`main.js`** — nav injection, theme toggle, share links, Contents highlighting, heading links, margin-note numbering, KaTeX render

### Shared conventions

- CSS custom properties: `--bg`, `--fg`, `--muted`, `--border`, `--tag-bg`, `--accent`, `--max` (760px)
- Responsive grid: 120px date column + content, collapses at ≤500px via `@media`
- Sticky `<nav>` at top; nav links: Home | Posts | Projects
- System font stack for UI; Source Serif 4 (Google Fonts, linked from `post.html`) for post titles and body text, 18px, column capped at 34em (about 70 characters a line)

### Adding a blog post

1. Create `posts/<slug>/meta.yaml` and `posts/<slug>/content.html`
2. Optionally run `python3 build.py` to preview it locally
3. Commit the source files; the workflow builds `posts/<slug>/index.html`, `posts.html` and `index.json` on deploy

### Updating the CV

The CV source is `cv/sai_kiran_cv.tex` (keep it free of `%` comments). After editing it, compile and copy the PDF to the site root, which is what the homepage links to:

```bash
cd cv && pdflatex sai_kiran_cv.tex && pdflatex sai_kiran_cv.tex && cp sai_kiran_cv.pdf ../sai_kiran_cv.pdf
```

Build files in `cv/` (including the PDF there) are git-ignored; commit the `.tex` and the root `sai_kiran_cv.pdf`.

## Key Decisions

- **Moved away from Hugo** (a static site generator) to a lightweight Jinja2 build script for simplicity and direct control.
- **Build in GitHub Actions** rather than committing generated HTML, so changes touch only source files.
- **Search integrated into posts page** — no separate search page; Fuse.js filters the visible post list inline.
