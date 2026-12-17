#!/usr/bin/env python3
"""Build public HTML exclusively from src/*.md and this directory's CSS."""
import argparse
import hashlib
import html
from pathlib import Path
import re
import shutil
import sys
from urllib.parse import unquote, urlsplit

ROOT=Path(__file__).resolve().parents[1]

def inline(text, source, links):
    def link(match):
        label,target=match.groups()
        parsed=urlsplit(target)
        if parsed.scheme:
            if parsed.scheme not in ('https','http','mailto'): raise ValueError('Unsafe link scheme')
        elif parsed.netloc: raise ValueError('Protocol-relative links are unsupported')
        elif parsed.path:
            resolved=(source.parent/unquote(parsed.path)).resolve()
            if resolved not in links: raise ValueError(f'Link is not a manuscript chapter: {target}')
            target=links[resolved]
            if parsed.fragment: target+='#'+parsed.fragment
        return f'<a href="{html.escape(target,quote=True)}">{html.escape(label)}</a>'
    def emphasis(fragment):
        escaped=html.escape(fragment)
        escaped=re.sub(r'\*\*([^*<>]+)\*\*',r'<strong>\1</strong>',escaped)
        return re.sub(r'(?<!\*)\*([^*<>]+)\*(?!\*)',r'<em>\1</em>',escaped)
    parts=[]; start=0
    for match in re.finditer(r'\[([^\]]+)\]\(([^\s)]+)\)',text):
        parts.append(emphasis(text[start:match.start()])); parts.append(link(match)); start=match.end()
    parts.append(emphasis(text[start:]))
    return ''.join(parts)

def markdown(text, source, links):
    out=[]; paragraph=[]; items=[]; ids={}
    def flush():
        if paragraph:
            out.append('<p>'+inline(' '.join(paragraph),source,links)+'</p>'); paragraph.clear()
        if items:
            out.append('<ul>'+''.join('<li>'+inline(x,source,links)+'</li>' for x in items)+'</ul>'); items.clear()
    for line in text.splitlines():
        if not line.strip(): flush(); continue
        heading=re.match(r'^(#{1,6})\s+(.+)$',line)
        if heading:
            flush(); level=len(heading[1]); title=heading[2]
            slug=re.sub(r'[^\w\s-]','',title.lower()).strip().replace(' ','-') or 'section'
            count=ids.get(slug,0); ids[slug]=count+1
            if count: slug+=f'-{count}'
            out.append(f'<h{level} id="{html.escape(slug)}">{inline(title,source,links)}</h{level}>')
        elif line.strip()=='---': flush(); out.append('<hr>')
        elif line.startswith('- '):
            if paragraph: flush()
            items.append(line[2:])
        elif line.startswith('> '):
            flush(); out.append('<blockquote><p>'+inline(line[2:],source,links)+'</p></blockquote>')
        else:
            if items: flush()
            paragraph.append(line.strip())
    flush(); return '\n'.join(out)

def page(title, body, nav=''):
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · Hard Negotiations</title><link rel="stylesheet" href="style.css"></head>
<body><a class="skip" href="#reading">Skip to text</a><header><a href="index.html">Hard Negotiations</a></header>
<main id="reading">{body}</main>{nav}<footer>Hard Negotiations · A manuscript in progress</footer></body></html>'''

def build(src, dest):
    if dest.is_symlink() or dest.parent.is_symlink():
        raise ValueError('Symlink output paths are forbidden')
    src=src.resolve(); dest=dest.resolve()
    # Only the dedicated generated output may be replaced. Never delete an arbitrary user path.
    if dest != (ROOT/'web/dist').resolve() and dest.exists() and any(dest.iterdir()):
        raise ValueError('Custom output must be empty')
    if src==dest or dest in src.parents or src in dest.parents: raise ValueError('Source/output overlap')
    if not src.is_dir(): raise ValueError(f'Manuscript source directory does not exist: {src}')
    chapters=sorted(src.rglob('*.md'))
    if any(p.is_symlink() or not p.resolve().is_relative_to(src) for p in chapters): raise ValueError('Symlink manuscript files are forbidden')
    texts=[p.read_text(encoding='utf-8') for p in chapters]
    if any(not t.strip() for t in texts): raise ValueError('Empty chapter file; remove it until text exists')
    links={p.resolve(): 'chapter-'+hashlib.sha256(p.relative_to(src).as_posix().encode()).hexdigest()[:16]+'.html' for p in chapters}
    titles=[next((line[2:].strip() for line in text.splitlines() if line.startswith('# ')),p.stem.replace('-',' ')) for p,text in zip(chapters,texts)]
    output={}
    for i,(p,text,title) in enumerate(zip(chapters,texts,titles)):
        nav='<nav aria-label="Chapter navigation">'
        if i: nav+=f'<a rel="prev" href="{links[chapters[i-1].resolve()]}">← Previous</a>'
        nav+='<a href="index.html">Contents</a>'
        if i+1<len(chapters): nav+=f'<a rel="next" href="{links[chapters[i+1].resolve()]}">Next →</a>'
        nav+='</nav>'
        output[links[p.resolve()]]=page(title,markdown(text,p,links),nav)
    body='<h1>Hard Negotiations</h1><p class="subtitle">A manuscript in progress</p>'
    if chapters:
        body+='<h2>Contents</h2><ol class="contents">'+''.join(f'<li><a href="{links[p.resolve()]}">{html.escape(t)}</a></li>' for p,t in zip(chapters,titles))+'</ol>'
    else: body+='<p class="empty">The manuscript has not yet been added.</p>'
    output['index.html']=page('Contents',body)
    if dest.exists(): shutil.rmtree(dest)
    dest.mkdir(parents=True)
    for filename,content in output.items(): (dest/filename).write_text(content,encoding='utf-8')
    shutil.copyfile(ROOT/'web/style.css',dest/'style.css')
    (dest/'.nojekyll').touch()
    return len(chapters)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--src',type=Path,default=ROOT/'src')
    parser.add_argument('--output',type=Path,default=ROOT/'web/dist')
    args=parser.parse_args()
    try: print(f'Built {build(args.src,args.output)} chapters in {args.output}')
    except (ValueError,OSError) as e: print(str(e),file=sys.stderr); sys.exit(1)
