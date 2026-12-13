#!/usr/bin/env python3
import json, os, re, math
from datetime import datetime
import yaml
from jinja2 import Environment, FileSystemLoader

SITE_ROOT = os.path.dirname(os.path.abspath(__file__))
env = Environment(loader=FileSystemLoader(os.path.join(SITE_ROOT, "templates")), autoescape=False)
env.globals["year"] = datetime.now().year

def compute_reading_time(html):
    # Strip embedded images and HTML tags, keeping all text content (including math notation)
    text = re.sub(r'data:[^"\']+', ' ', html)
    text = re.sub(r'<[^>]+>', ' ', text)
    words = len(text.split())
    return max(1, math.ceil(words / 200))

def notebook_to_html(path):
    """Render a notebook's cells and saved outputs (it is not re-run) as an HTML fragment."""
    import nbformat
    from nbconvert import HTMLExporter
    exporter = HTMLExporter(template_name="basic")
    exporter.exclude_input_prompt = True
    exporter.exclude_output_prompt = True
    body, _ = exporter.from_notebook_node(nbformat.read(path, as_version=4))
    # Drop the pilcrow anchor links nbconvert adds to headings
    return re.sub(r'<a class="anchor-link"[^>]*>.*?</a>', '', body)

def toc_from_html(html):
    return [{"id": m.group(1), "label": re.sub(r'<[^>]+>', '', m.group(2)).strip()}
            for m in re.finditer(r'<h2 id="([^"]+)"[^>]*>(.*?)</h2>', html, re.S)]

def load_posts():
    posts = []
    posts_dir = os.path.join(SITE_ROOT, "posts")
    for slug in os.listdir(posts_dir):
        meta_path = os.path.join(posts_dir, slug, "meta.yaml")
        content_path = os.path.join(posts_dir, slug, "content.html")
        notebook_path = os.path.join(posts_dir, slug, "notebook.ipynb")
        if not os.path.exists(meta_path):
            continue
        with open(meta_path, encoding="utf-8") as f:
            meta = yaml.safe_load(f)
        if os.path.exists(content_path):
            with open(content_path, encoding="utf-8") as f:
                content = f.read()
        elif os.path.exists(notebook_path):
            content = notebook_to_html(notebook_path)
            if not meta.get("toc"):
                meta["toc"] = toc_from_html(content)
            meta["notebook"] = f"posts/{slug}/notebook.ipynb"
        else:
            continue
        meta["slug"] = slug
        meta["permalink"] = f"/posts/{slug}/"
        meta["content"] = content
        meta["reading_time"] = compute_reading_time(content)
        posts.append(meta)
    posts.sort(key=lambda p: datetime.strptime(p["date_iso"], "%Y-%m-%d"))
    for i, p in enumerate(posts):
        p["prev"] = posts[i-1] if i > 0 else None
        p["next"] = posts[i+1] if i < len(posts)-1 else None
    return posts

def build_posts(posts):
    for post in posts:
        slug = post["slug"]
        content = post["content"]
        html = env.get_template("post.html").render(post=post, content=content, depth="../../")
        out_path = os.path.join(SITE_ROOT, "posts", slug, "index.html")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"  Built: posts/{slug}/index.html")

def build_posts_list(posts):
    html = env.get_template("posts_list.html").render(posts=list(reversed(posts)), depth="")
    with open(os.path.join(SITE_ROOT, "posts.html"), "w", encoding="utf-8") as f:
        f.write(html)
    print("  Built: posts.html")

def build_index_json(posts):
    data = [{"title": p["title"], "permalink": p["permalink"], "date": p["date"],
             "summary": p["summary"], "tags": p["tags"], "content": p.get("search_content", "")}
            for p in posts]
    with open(os.path.join(SITE_ROOT, "index.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print("  Built: index.json")

def build_page(template_name, output_name, **context):
    html = env.get_template(template_name).render(depth="", **context)
    with open(os.path.join(SITE_ROOT, output_name), "w", encoding="utf-8") as f:
        f.write(html)
    print(f"  Built: {output_name}")

if __name__ == "__main__":
    print("Building site...")
    posts = load_posts()
    build_posts(posts)
    build_posts_list(posts)
    build_index_json(posts)
    build_page("index_page.html", "index.html", recent_posts=list(reversed(posts))[:3],
               post_count=len(posts))
    if os.path.exists(os.path.join(SITE_ROOT, "templates", "projects_page.html")):
        build_page("projects_page.html", "projects.html")
    print("Done.")
