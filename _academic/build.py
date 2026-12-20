#!/usr/bin/env python3
"""Build the two academic pages from one curated publications data file."""
import json
from pathlib import Path
from html import escape
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "_data" / "academic_publications.json"
def esc(s): return escape(str(s), quote=True)
def render(p):
    pieces=[]
    for a in p["authors"]:
        name=esc(a["name"])
        if a["self"]:
            name=f"<strong>{name}</strong>"
            if a["corresponding"]:
                name += '<sup class="corr" aria-label="corresponding author">#</sup>'
        pieces.append(name)
    links=""
    for label,k in [("Paper","paper"),("Code","code")]:
        if p.get(k):
            assert p[k].startswith(("https://","http://")), p[k]
            links += f'<a href="{esc(p[k])}">{label}</a>'
    return f'<div class="paper"><span class="year">{p["year"]}</span><div><p class="pt">{esc(p["title"])}</p><p class="authors">{", ".join(pieces)}</p><p class="venue">{esc(p["venue"])}</p>{links}</div></div>'
def main():
    data=json.loads(DATA.read_text(encoding="utf-8"))
    assert len({p["key"] for p in data}) == len(data), "Duplicate publication keys"
    assert all(p["authors"][0]["self"] or any(a["self"] and a["corresponding"] for a in p["authors"]) for p in data), "Publication outside first/corresponding-author scope"
    groups=defaultdict(list)
    for p in sorted(data,key=lambda p:-p["year"]):
        groups[p["year"]].append(render(p))
    all_papers="\n".join(f'<section class="section pub-year"><h2>{y}</h2>{"".join(rows)}</section>' for y,rows in groups.items())
    selected="\n".join(render(p) for p in data if p.get("selected"))
    for template,dest,token,content in [
        ("home.template.html","index.html","@@SELECTED_PAPERS@@",selected),
        ("publications.template.html","publications/index.html","@@ALL_PAPERS@@",all_papers),
    ]:
        text=(ROOT/"_academic"/template).read_text(encoding="utf-8")
        assert token in text
        path=ROOT/dest
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(text.replace(token,content),encoding="utf-8")
if __name__=="__main__": main()
