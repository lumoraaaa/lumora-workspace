#!/usr/bin/env python3
"""Write a self-contained HTML contact sheet with filters and rejection export."""

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
items = json.loads((ROOT / "data" / "manifest.json").read_text())["images"]
cards = []
for item in items:
    thumb = item["variants"]["thumbnail"].removeprefix("data/")
    large = item["variants"]["large"].removeprefix("data/")
    cards.append(f'''<article class="card" data-category="{html.escape(item['category'])}" data-album="{html.escape(item['album_id'])}">
      <a href="{html.escape(large)}" target="_blank" rel="noopener"><img src="{html.escape(thumb)}" loading="lazy" alt="{html.escape(item['alt'])}"></a>
      <div class="meta"><strong>{html.escape(item['album_title'])}</strong><span>{html.escape(item['id'])}</span></div>
      <div class="meta"><span>{item['width']}×{item['height']} · Điểm {item['quality_score']}</span><label><input type="checkbox" class="reject" value="{html.escape(item['id'])}"> Loại</label></div>
      <a class="source" href="{html.escape(item['source_page_url'])}" target="_blank" rel="noopener">Nguồn · {html.escape(item['author'])} · {html.escape(item['license'])}</a>
    </article>''')
categories = sorted({item["category"] for item in items})
albums = sorted({item["album_id"] for item in items})
options = lambda values: "".join(f'<option value="{html.escape(value)}">{html.escape(value)}</option>' for value in values)
page = f'''<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Lumora · Duyệt ảnh</title><style>
body{{font:14px system-ui;background:#f6f1e9;color:#2f2117;margin:0}}header{{position:sticky;top:0;background:#fffdf8;padding:16px 24px;display:flex;gap:12px;align-items:center;flex-wrap:wrap;box-shadow:0 2px 14px #0001;z-index:2}}h1{{font:600 25px Georgia;margin:0 24px 0 0}}select,button{{font:inherit;padding:9px 12px;border:1px solid #cbb893;border-radius:9px;background:#fff}}button{{cursor:pointer;background:#8e6126;color:#fff}}main{{padding:22px;display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:16px}}.card{{background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 3px 16px #0001}}.card img{{display:block;width:100%;height:260px;object-fit:cover}}.meta{{display:flex;justify-content:space-between;gap:6px;padding:8px 10px;font-size:12px}}.meta span{{color:#766b5f}}.source{{display:block;padding:0 10px 12px;color:#76511f;font-size:12px}}.card:has(.reject:checked){{opacity:.35}}.hidden{{display:none}}
</style></head><body><header><h1>Duyệt ảnh Lumora</h1><select id="category"><option value="">Tất cả danh mục</option>{options(categories)}</select><select id="album"><option value="">Tất cả album</option>{options(albums)}</select><span id="count"></span><button id="export">Xuất ID cần loại</button></header><main>{''.join(cards)}</main><script>
const category=document.querySelector('#category'),album=document.querySelector('#album'),cards=[...document.querySelectorAll('.card')];
function update(){{let n=0;for(const card of cards){{const visible=(!category.value||card.dataset.category===category.value)&&(!album.value||card.dataset.album===album.value);card.classList.toggle('hidden',!visible);if(visible)n++}}document.querySelector('#count').textContent=`${{n}} / ${{cards.length}} ảnh`;}}
category.onchange=album.onchange=update;update();
document.querySelector('#export').onclick=()=>{{
  const checked=[...document.querySelectorAll('.reject:checked')];
  const ids=checked.map(x=>x.value);
  const needs={{}};
  for(const input of checked){{const category=input.closest('.card').dataset.category;needs[category]=(needs[category]||0)+1;}}
  for(const [name,value] of [['exclusions.json',ids],['replenish.json',needs]]){{
    const blob=new Blob([JSON.stringify(value,null,2)],{{type:'application/json'}});
    const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;a.click();URL.revokeObjectURL(a.href);
  }}
}};
</script></body></html>'''
output = ROOT / "data" / "preview.html"
output.write_text(page)
print(output)
