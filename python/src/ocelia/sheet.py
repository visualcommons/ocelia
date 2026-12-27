"""A page on which a native speaker writes Traditional Chinese queries for test photos.

`python -m ocelia.sheet <photos> <output.html>`. The page works offline and sends nothing.
"""

import base64
import html
import sys
from pathlib import Path

import numpy as np

from ocelia import data

PAGE = """<!doctype html>
<html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>照片搜尋用語</title>
<style>
body {{ font: 18px/1.6 system-ui, sans-serif; max-width: 46rem; margin: 2rem auto; padding: 0 1rem }}
figure {{ margin: 3rem 0 }} img {{ max-width: 100%; max-height: 24rem }}
input {{ font: inherit; width: 100%; box-sizing: border-box; padding: .4rem }}
label {{ display: block; margin-top: .6rem }}
header {{ position: sticky; top: 0; background: Canvas; padding: .5rem 0 }}
:root {{ color-scheme: light dark }}
</style>
<h1>照片搜尋用語</h1>
<p>假設下面每張照片都在你自己的手機裡，而你想把它找出來。請寫下你真的會輸入的字。</p>
<ul>
<li><b>短的</b>：你平常會打的幾個字，例如「海邊 狗」。</li>
<li><b>長的</b>：短的找不到時，你會怎麼說得更清楚。</li>
<li>請用你平常的說法，不必寫得漂亮，也請不要使用翻譯工具或 AI。</li>
<li>不知道怎麼寫就留空。內容會自動存在這個瀏覽器裡，不會上傳。</li>
</ul>
<header><span id="done"></span> <button id="save">下載結果</button></header>
{photos}
<footer><small>照片來自 <a href="https://google.github.io/crossmodal-3600/">Crossmodal-3600</a>，
授權為 <a href="https://creativecommons.org/licenses/by/2.0/">CC BY 2.0</a>，作者列於該網站。已縮小尺寸。</small></footer>
<script>
const fields = [...document.querySelectorAll('input')];
const key = f => 'ocelia-' + f.name;
const count = () => document.getElementById('done').textContent =
  `已填 ${{fields.filter(f => f.value.trim()).length}} / ${{fields.length}}`;
for (const f of fields) {{
  f.value = localStorage.getItem(key(f)) || '';
  f.oninput = () => {{ localStorage.setItem(key(f), f.value); count(); }};
}}
document.getElementById('save').onclick = () => {{
  const out = {{}};
  for (const f of fields) if (f.value.trim()) out[f.name] = f.value.trim();
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([JSON.stringify(out, null, 1)]));
  a.download = 'queries-zh-Hant.json';
  a.click();
}};
count();
</script></html>
"""
PHOTO = """<figure><img loading="lazy" alt="" src="data:image/jpeg;base64,{jpeg}">
<label>短的 <input name="{name}/short"></label>
<label>長的 <input name="{name}/long"></label></figure>"""


def make(count: int, path: Path) -> None:
    """Writes the page with `count` random reporting photos."""
    import ocelia_native

    ids = sorted(i for i in data.open_images_ids() if not data.is_tuning(i))
    chosen = set(np.random.default_rng(1).choice(ids, count, replace=False).tolist())
    photos = [
        PHOTO.format(
            name=html.escape(name),
            jpeg=base64.b64encode(ocelia_native.shrink_jpeg(jpeg, 384, 85)).decode(),
        )
        for name, jpeg in data.xm3600_images()
        if name in chosen
    ]
    path.write_text(PAGE.format(photos="\n".join(photos)))


if __name__ == "__main__":
    make(int(sys.argv[1]), Path(sys.argv[2]))
