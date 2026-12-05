from pathlib import Path
import mistune,re,html
ROOT=Path(__file__).resolve().parent
files=sorted((ROOT/'docs').glob('*.md'))
markdown=mistune.create_markdown(plugins=['table','strikethrough'])
sections=[];toc=[]
for i,path in enumerate(files,1):
    content=path.read_text(encoding='utf8')
    title=content.split('\n',1)[0].lstrip('# ').strip()
    section_id=f'chapter{i}'
    body=markdown(content)
    sections.append(f'<section id="{section_id}" class="chapter" aria-label="{html.escape(title)}">{body}</section>')
    toc.append(f'<a href="#{section_id}"><span>{i:02d}</span>{html.escape(title)}</a>')
css="""
:root{--bg:#0b1220;--panel:#121f30;--text:#eaf0f8;--muted:#9fb0c5;--line:#314359;--accent:#62dbcf;--good:#a8e5ab}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--bg);color:var(--text);font-family:system-ui,-apple-system,'Noto Sans TC','Microsoft JhengHei',sans-serif;font-size:16px;line-height:1.85}
a{color:#76d8ff;text-decoration:none}a:hover{text-decoration:underline}a:focus-visible,button:focus-visible,input:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
header{padding:24px max(20px,calc((100% - 1190px)/2));border-bottom:1px solid var(--line);background:#101b2b}
header .top{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:14px} .brand{font-size:24px;font-weight:750;letter-spacing:.05em}.version{font-size:13px;background:#24453f;color:#bdf6ea;padding:6px 12px;border-radius:99px}.lede{margin-top:14px;color:var(--muted);max-width:820px}
header .actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:16px}.btn{display:inline-flex;border-radius:9px;border:1px solid #37617b;padding:10px 14px;font-size:14px;background:#102b3c;color:#d8f4ff}
.layout{display:grid;grid-template-columns:265px minmax(0,1fr);gap:28px;max-width:1210px;margin:auto;padding:26px 20px 80px}aside{min-width:0;align-self:start;position:sticky;top:20px;padding:16px 12px;background:var(--panel);border:1px solid var(--line);border-radius:12px}aside .caption{color:var(--muted);font-size:12px;padding:4px 12px 9px}aside a{display:flex;gap:9px;align-items:flex-start;font-size:13px;line-height:1.4;padding:10px 10px;color:#cad9e9;border-radius:8px}aside a:hover{background:#203047;text-decoration:none}aside a span{font-weight:800;color:var(--accent);font-variant-numeric:tabular-nums}input.search{width:100%;font:inherit;border:1px solid #4a5d76;background:#0c1929;border-radius:9px;color:var(--text);padding:10px 12px;margin-bottom:10px}
main{min-width:0}.hero{padding:23px;border:1px solid #3e615c;background:#122a2b;border-radius:13px;margin-bottom:24px}.hero strong{color:#9af6cf}.hero p{margin:8px 0 0}.topology{width:100%;border:1px solid #2a4861;border-radius:12px;margin-bottom:20px}
.chapter{margin-bottom:29px;background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:26px;overflow-wrap:break-word;scroll-margin-top:12px}.chapter h1{font-size:24px;margin:0 0 20px;color:#ffffff;line-height:1.35}.chapter h2{font-size:21px;line-height:1.4;margin:32px 0 12px;padding-bottom:8px;border-bottom:1px solid #344b64;color:#9fece7}.chapter h3{font-size:17px;color:#c7d9ef;margin-top:23px}.chapter p{margin:11px 0}.chapter blockquote{border-left:4px solid #ffd38a;background:#382d1e;padding:7px 15px;margin:16px 0}.chapter blockquote p{margin:5px 0}.chapter code{font-family:'Cascadia Code',Consolas,monospace;color:#d0eed7;word-break:break-word;background:#173027;padding:2px 4px;border-radius:4px;font-size:.88em}.chapter pre{white-space:pre;overflow:auto;border:1px solid #34465c;border-radius:9px;background:#081521;padding:15px;line-height:1.5;tab-size:2}.chapter pre code{background:transparent;color:#dfebf3;padding:0;font-size:13px}.chapter ul,.chapter ol{padding-left:26px}.chapter li{margin:7px 0}.chapter table{border-collapse:collapse;min-width:540px;width:100%;font-size:13px}.chapter table th,.chapter table td{border:1px solid #354c61;padding:8px 10px;text-align:left;vertical-align:top}.chapter table th{background:#21384b;color:#e8fbff}.chapter table tr:nth-child(even){background:#16293a}.chapter table{display:block;overflow-x:auto}.chapter strong{color:#ffdc9d}.hide{display:none!important}.chapter a{word-break:break-all}
@media(max-width:850px){.layout{grid-template-columns:1fr;padding:14px 10px}aside{position:static;max-height:none}.chapter{padding:18px 14px}.chapter h1{font-size:21px}.brand{font-size:21px}header{padding:20px 16px}.topology{display:none}}
@media print{body{background:white;color:black}.layout{display:block;padding:0}header,aside,.topology,.hero{display:none!important}.chapter{background:white;border:0;padding:0;margin:0;page-break-before:always}.chapter h1,.chapter h2,.chapter strong{color:black}.chapter pre{background:#f6f8fa;color:#000;white-space:pre-wrap}.chapter pre code,.chapter code{background:#eff2f3;color:#222}.chapter table{display:table;min-width:0;width:100%;font-size:10px}.chapter table td,.chapter table th{border-color:#aaa}.chapter blockquote{background:#eee;border-color:#aaa}}
"""
script="""
(function(){
const input=document.getElementById('search');
const chapters=[...document.querySelectorAll('.chapter')];
const status=document.getElementById('searchStatus');
input.addEventListener('input',()=>{
 const q=input.value.trim().toLocaleLowerCase();let shown=0;
 chapters.forEach(el=>{const match=(!q || el.textContent.toLocaleLowerCase().includes(q));el.classList.toggle('hide',!match);if(match)shown++;});
 status.textContent=q ? `顯示 ${shown} / ${chapters.length} 章；清除搜尋即可全部顯示。` : '完整顯示所有章節';
});
})();
"""
site=f'''<!doctype html><html lang="zh-Hant"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>SPIN / AR V3｜完整工程設計書</title><meta name="description" content="桌球AR雙攝影機三維旋轉測量工程設計：晶片、攝影機、立體視覺、旋轉推導、PCB接線、Python與Unity原型。">
<style>{css}</style></head><body>
<header><div class="top"><span class="brand">◉ SPIN / AR　|　Engineering Dossier</span><span class="version">V3 · 2026-12-05</span></div>
<div class="lede">兩台外部高速相機 A/B 分析桌球三維位置、速度與球面旋轉；眼鏡 C + IMU 專注 6DoF 對位。研究級設計規格、數學推導、線路和可執行原型。</div>
<div class="actions"><a class="btn" href="index.html">↗ 返回 3D 互動模型</a><a class="btn" href="README.md">專案 README</a><a class="btn" href="docs/03_數學推導與演算法.md">數學推導原始檔</a></div></header>
<div class="layout"><aside><div class="caption">快速搜尋工程內容</div><input class="search" id="search" type="search" aria-label="搜尋所有章節" placeholder="例如：Kabsch、GPIO、校正"><div class="caption" id="searchStatus" aria-live="polite">完整顯示所有章節</div><div class="caption">文件目錄</div>{''.join(toc)}</aside>
<main><div class="hero"><strong>研究狀態宣告：</strong>完整原型程式已提供可執行合成測試，但真實高速相機／自動球面標記辨識／AR空間顯示尚未實體整合。普通白球的轉速辨識不保證可行。<p>先用測量門＋標記球建立可靠 ground truth，達標後再購買眼鏡與擴大場域。</p></div>
<img class="topology" src="assets/architecture.svg" alt="A、B 高速相機與同步器、中央電腦、6DoF AR眼鏡架構圖">
{''.join(sections)}</main></div><script>{script}</script></body></html>'''
(ROOT/'engineering.html').write_text(site,encoding='utf8')
print('Built engineering.html',len(site),'characters')
index=(ROOT/'index.html').read_text(encoding='utf8')
needle='<div class="badge">● V2 概念模型 · A/B 測球 · C 對位</div>'
if needle not in index:raise ValueError('Site V2 header was not found')
replacement='<div style="display:flex;align-items:center;gap:11px;flex-wrap:wrap"><a href="engineering.html" style="font-weight:750;color:#d3fff1;background:#214239;border:1px solid #397a6f;border-radius:9px;padding:7px 13px;text-decoration:none">📘 V3 完整工程設計書</a>'+needle+'</div>'
index=index.replace(needle,replacement,1).replace('.header{display:flex;','.header{flex-wrap:wrap;display:flex;',1)
(ROOT/'index.html').write_text(index,encoding='utf8')
print('Updated index.html research link')
