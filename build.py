#!/usr/bin/env python3
"""Builds the website into _site/ from content/ and templates/."""
import json, re, shutil
from html import escape as e
from pathlib import Path

ARROW = ' &#8599;'
OUT = Path('_site')


def path(value):
    """Uploaded files are saved as /assets/...; pages need relative links."""
    value = value or ''
    return value if value.startswith('http') else value.lstrip('/')


def link(url):
    """Only web and email links are allowed."""
    return e(url) if re.match(r'(https?://|mailto:)', url or '') else '#'


def fill(name, values):
    text = Path('templates', name).read_text(encoding='utf-8')
    return re.sub(r'\{\{(\w+)\}\}', lambda m: values.get(m[1], ""), text)


def card(slug, p, home):
    words = (home and p.get('home_text')) or p.get('text', '')
    tools = p.get('tools', '') if home else ' · '.join(p.get('categories') or [])
    if p.get('image'):
        cls = 'thumb photo-thumb' if p.get('photo_thumb') else 'thumb'
        pic = f'<img class="{cls}" src="{e(path(p["image"]))}" alt="{e(p.get("image_alt") or p["title"])}">'
    else:
        pic = f'<div class="thumb">{p.get("icon") or ""}</div>'
    tag, href = ('a', f' href="projects/{slug}.html"') if p.get('has_page') else ('article', '')
    data = '' if home else f' data-tags="{e("|".join(p.get("categories") or []))}"'
    return (f'<{tag} class="card"{href}{data}>{pic}<div><h3>{e(p["title"])}</h3>'
            f'<p>{e(words)}</p><p class="tools">{e(tools)}</p></div></{tag}>')


def image(src, alt, cls='shot'):
    return f'<img class="{cls}" src="../{e(path(src))}" alt="{e(alt or "")}">'


def page(p):
    out = [f'<h1>{e(p["title"])}</h1>',
           '<ul class="tags">' + ''.join(f'<li>{e(t)}</li>' for t in p.get('page_tags') or []) + '</ul>']
    if p.get('main_image'):
        cls = 'shot real' if p.get('small_image') else 'shot'
        out.append(image(p['main_image'], p.get('main_image_alt') or p['title'], cls))
    for s in p.get('sections') or []:
        out.append(f'<h2>{e(s.get("heading") or "")}</h2>')
        if s.get('text'):
            out.append(f'<p class="lead">{e(s["text"])}</p>')
        bullets = [b for b in s.get('bullets') or [] if b]
        if bullets:
            out.append('<ul class="list">' + ''.join(f'<li>{e(b)}</li>' for b in bullets) + '</ul>')
        if s.get('image'):
            out.append(image(s['image'], s.get('image_alt') or s.get('heading')))
    youtube = re.match(r'https://(?:www\.|m\.)?(?:youtube\.com/(?:watch\?v=|shorts/)|youtu\.be/)([\w-]{11})',
                       p.get('video_link') or '')
    if p.get('video') or youtube:
        out.append('<h2>Demo video</h2>')
    if p.get('video'):
        out.append(f'<video class="shot" src="../{e(path(p["video"]))}" controls playsinline preload="metadata"></video>')
    if youtube:
        out.append(f'<iframe class="shot yt" src="https://www.youtube-nocookie.com/embed/{youtube[1]}" '
                   f'title="{e(p["title"])} demo video" allowfullscreen></iframe>')
    files = [f for f in p.get('files') or [] if f.get('file')]
    if files:
        out.append('<h2>Documents and files</h2><ul class="list">' + ''.join(
            f'<li><a href="../{e(path(f["file"]))}" download>{e(f.get("label") or "Download")} &#8595;</a></li>'
            for f in files) + '</ul>')
    for item in p.get('links') or []:
        out.append(f'<a class="btn dark" href="{link(item.get("url"))}" target="_blank" rel="noopener">'
                   f'{e(item.get("label") or "Open")}{ARROW}</a>')
    return '\n'.join(out)


def main():
    profile = json.loads(Path('content/profile.json').read_text(encoding='utf-8'))
    icons = json.loads(Path('templates/icons.json').read_text(encoding='utf-8'))
    projects = [(f.stem, json.loads(f.read_text(encoding='utf-8')))
                for f in Path('content/projects').glob('*.json')]
    projects.sort(key=lambda x: (x[1].get('order') or 999, x[0]))

    interests = ''
    for item in profile.get('interests') or []:
        icon = icons.get(item.get('label'), {})
        interests += (f'<li style="--c:{icon.get("color", "#777")}"><a href="{link(item.get("url"))}" '
                      f'target="_blank" rel="noopener">{icon.get("svg", "")}{e(item.get("label") or "")}{ARROW}</a></li>')

    values = {k: e(v) for k, v in profile.items() if isinstance(v, str)}
    values.update(photo=e(path(profile['photo'])), cv=e(path(profile['cv'])), interests=interests)

    shutil.rmtree(OUT, ignore_errors=True)
    (OUT / 'projects').mkdir(parents=True)
    shutil.copytree('assets/img', OUT / 'assets/img')
    shutil.copytree('assets/cv', OUT / 'assets/cv')
    if Path('assets/video').is_dir():
        shutil.copytree('assets/video', OUT / 'assets/video')
    if Path('assets/files').is_dir():
        shutil.copytree('assets/files', OUT / 'assets/files')
    for name in ('site.css', 'site.js'):
        shutil.copy(Path('assets', name), OUT / 'assets' / name)

    featured = '\n    '.join(card(s, p, True) for s, p in projects if p.get('featured'))
    listed = ''.join(card(s, p, False) + '\n' for s, p in projects if p.get('categories'))
    (OUT / 'index.html').write_text(fill('index.html', {**values, 'featured': '\n    ' + featured}), encoding='utf-8')
    (OUT / 'projects.html').write_text(fill('projects.html', {**values, 'cards': listed}), encoding='utf-8')
    for slug, p in projects:
        if p.get('has_page'):
            html = fill('project.html', {**values, 'title': e(p['title']),
                                         'description': e(p.get('text', '')), 'main': page(p)})
            (OUT / 'projects' / f'{slug}.html').write_text(html, encoding='utf-8')


if __name__ == '__main__':
    main()
