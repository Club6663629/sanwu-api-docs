#!/usr/bin/env python3
# 叁悟国学 · API 文档构建器
# 用法：把每个接口文档/说明写成 src/*.md（文件名决定排序），然后 python3 build.py
# 产物：dist/index.html（单文件，可直接丢 GitHub Pages / 任意静态托管）
import pathlib, re, json, html
import markdown

ROOT = pathlib.Path(__file__).resolve().parent
SRC, OUT = ROOT/'src', ROOT/'dist'
OUT.mkdir(exist_ok=True)
SLUG = re.compile(r"[^0-9A-Za-z\u4e00-\u9fa5]+")
def slug(s, i):
    return "h-%d-%s" % (i, SLUG.sub('-', s).strip('-')[:40])

def build_doc(path, idx):
    txt = path.read_text(encoding='utf-8')
    title = next((l[2:].strip() for l in txt.splitlines() if l.startswith('# ')), path.stem)
    # 容错：表格前缺空行时自动补空行（Markdown 硬要求）
    lines, fixed = txt.split('\n'), []
    for l in lines:
        if l.lstrip().startswith('|') and fixed and fixed[-1].strip() and not fixed[-1].lstrip().startswith('|'):
            fixed.append('')
        fixed.append(l)
    txt = '\n'.join(fixed)
    # 先转 HTML，再给 h2/h3 加 id，同时收集成目录
    body = markdown.markdown(txt, extensions=['tables','fenced_code','toc','sane_lists'])
    toc, n = [], [0]
    def addid(m):
        lvl, t = m.group(1), m.group(2)
        n[0] += 1
        plain = re.sub(r'<[^>]+>', '', t)
        hid = slug(plain, n[0])
        toc.append({'lvl': lvl, 'text': plain, 'id': hid})
        return ('<h%s id="%s"><a class="ah" href="#%s">#</a>%s</h%s>' % (lvl, hid, hid, t, lvl))
    body = re.sub(r'<h([23])[^>]*>(.*?)</h\1>', addid, body, flags=re.S)
    # 表格包一层，窄屏横向滚动
    body = re.sub(r'(<table>.*?</table>)', r'<div class="tw">\1</div>', body, flags=re.S)
    return {'idx': idx, 'title': title, 'html': body, 'toc': toc,
            'file': path.name, 'raw': txt,
            'summary': re.sub(r'\s+', ' ', txt.split('\n\n')[-1])[:80]}

files = sorted(SRC.glob('*.md'))
docs = [build_doc(p, i) for i, p in enumerate(files)]

def enc(s): return html.escape(s, quote=True)

doc_nav = ''.join('<a class="dlink" href="#doc-%d" data-i="%d">%s</a>' % (d['idx'], d['idx'], enc(d['title'])) for d in docs)
tocs = ''.join(
    '<div class="toc" data-i="%d">%s</div>' % (d['idx'],
        ''.join('<a class="t%s" href="#%s" data-i="%d">%s</a>' % (t['lvl'], t['id'], d['idx'], enc(t['text'])) for t in d['toc']))
    for d in docs)
panes = ''.join('<article class="doc" id="doc-%d" data-i="%d">%s</article>' % (d['idx'], d['idx'], d['html']) for d in docs)

CSS = """
*{box-sizing:border-box}
:root{--bd:#e6e8eb;--mut:#6b7280;--acc:#2563eb;--bg:#fbfcfd}
body{margin:0;font:15px/1.78 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;color:#1f2328;background:#fff;-webkit-font-smoothing:antialiased}
header{position:sticky;top:0;z-index:20;display:flex;align-items:center;gap:14px;padding:0 20px;height:56px;background:#0f172a;color:#fff}
header b{font-size:16px;letter-spacing:.3px;white-space:nowrap}
header .tag{font-size:12px;opacity:.6;white-space:nowrap}
header .sp{flex:1}
header input{width:240px;max-width:40vw;padding:7px 12px;border-radius:20px;border:1px solid #ffffff33;background:#ffffff14;color:#fff;font-size:13px;outline:none}
header input::placeholder{color:#ffffff80}
header a.repo{color:#c7d2fe;font-size:13px;text-decoration:none;white-space:nowrap}
header a.repo:hover{text-decoration:underline}
.burger{display:none;background:none;border:0;color:#fff;font-size:20px;padding:4px 6px;cursor:pointer}
.wrap{display:flex;align-items:flex-start}
aside{width:300px;flex:0 0 300px;border-right:1px solid var(--bd);background:var(--bg);
  position:sticky;top:56px;height:calc(100vh - 56px);overflow:auto;padding:14px 0 40px}
aside h6{margin:10px 20px 6px;font-size:11px;letter-spacing:1.2px;color:var(--mut);font-weight:600;text-transform:uppercase}
.dlink{display:block;padding:9px 20px;color:#374151;text-decoration:none;font-size:14px;border-left:3px solid transparent;line-height:1.45}
.dlink:hover{background:#eef2f7}
.dlink.on{background:#e8f0fe;border-left-color:var(--acc);color:#1d4ed8;font-weight:600}
.toc{display:none;padding:4px 0 10px;border-bottom:1px solid var(--bd);margin-bottom:8px}
.toc.on{display:block}
.toc a{display:block;padding:5px 20px 5px 30px;color:#4b5563;text-decoration:none;font-size:13px;border-left:3px solid transparent;line-height:1.5}
.toc a.t3{padding-left:44px;font-size:12.5px;color:#6b7280}
.toc a:hover{background:#eef2f7;color:#1d4ed8}
.toc a.act{color:var(--acc);border-left-color:#93c5fd;background:#f5f8ff}
main{flex:1;min-width:0;padding:6px 44px 140px}
.doc{display:none;max-width:900px}
.doc.on{display:block}
h1{font-size:25px;margin:22px 0 .8em;padding-bottom:.45em;border-bottom:2px solid var(--bd);letter-spacing:.2px}
h2{font-size:19px;margin:1.8em 0 .6em;padding-left:10px;border-left:4px solid var(--acc);scroll-margin-top:70px}
h3{font-size:16px;margin:1.4em 0 .5em;color:#111827;scroll-margin-top:70px}
h1 a.ah,h2 a.ah,h3 a.ah{opacity:0;margin-right:6px;color:#9ca3af;text-decoration:none;font-weight:400}
h1:hover a.ah,h2:hover a.ah,h3:hover a.ah{opacity:1}
p{margin:.6em 0}
.tw{overflow-x:auto;margin:1em 0;border:1px solid var(--bd);border-radius:8px}
table{border-collapse:collapse;width:100%;font-size:13.5px}
th,td{border-bottom:1px solid var(--bd);border-right:1px solid #f1f2f4;padding:8px 11px;text-align:left;vertical-align:top}
th{background:#f6f7f9;font-weight:600;white-space:nowrap}
tr:last-child td{border-bottom:0}
td:last-child,th:last-child{border-right:0}
code{background:#f3f4f6;padding:2px 5px;border-radius:4px;font-size:13px;font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;color:#b4256b}
pre{position:relative;background:#0f172a;color:#e5e7eb;padding:34px 16px 16px;border-radius:10px;overflow:auto;font-size:13px;line-height:1.6}
pre code{background:none;color:inherit;padding:0;font-size:13px}
pre .lang{position:absolute;top:0;left:0;padding:3px 10px;font-size:11px;color:#94a3b8;text-transform:uppercase;letter-spacing:1px}
pre .cp{position:absolute;top:6px;right:8px;padding:3px 9px;font-size:11px;border:1px solid #ffffff33;border-radius:5px;background:#ffffff12;color:#cbd5e1;cursor:pointer}
pre .cp:hover{background:#ffffff26}
blockquote{margin:1em 0;padding:10px 15px;border-left:4px solid #f59e0b;background:#fffbeb;color:#78350f;border-radius:0 6px 6px 0}
blockquote p{margin:.25em 0}
hr{border:0;border-top:1px solid var(--bd);margin:2em 0}
a{color:var(--acc)}
ul,ol{padding-left:22px}
.empty{color:var(--mut);padding:20px}
@media(max-width:900px){
  .burger{display:block}
  aside{position:fixed;left:0;top:56px;z-index:15;transform:translateX(-100%);transition:.22s;box-shadow:0 8px 24px #0000001f}
  aside.open{transform:none}
  main{padding:6px 18px 100px}
  header input{width:120px}
  header .tag,header a.repo{display:none}
}
"""

JS = r"""
var docs=[].slice.call(document.querySelectorAll('.doc')),
    links=[].slice.call(document.querySelectorAll('.dlink')),
    tocs=[].slice.call(document.querySelectorAll('.toc')),
    aside=document.querySelector('aside'), cur=0;

function go(i, keep){
  cur=i;
  docs.forEach(function(d){d.classList.toggle('on',+d.dataset.i===i)});
  links.forEach(function(a){a.classList.toggle('on',+a.dataset.i===i)});
  tocs.forEach(function(t){t.classList.toggle('on',+t.dataset.i===i)});
  if(!keep) window.scrollTo(0,0);
  var h1=docs[i]&&docs[i].querySelector('h1');
  document.title=(h1?h1.textContent+' · ':'')+'叁悟国学 API 文档';
  spy();
}
/* 跳到某个标题：切到所属文档 + 精确滚动（留出 68px 给吸顶头部） */
function jump(id, silent){
  var t=document.getElementById(id); if(!t) return false;
  var art=t.closest('.doc');
  if(art && +art.dataset.i!==cur) go(+art.dataset.i, true);
  var y=t.getBoundingClientRect().top+window.scrollY-64;
  window.scrollTo(0, y<0?0:y);
  if(!silent){ try{history.replaceState(null,'',location.pathname+location.search+'#'+id)}catch(e){location.hash=id} }
  spy();
  return true;
}
function spy(){
  var toc=tocs[cur]; if(!toc) return;
  var hs=[].slice.call(docs[cur].querySelectorAll('h2,h3')), best=null;
  hs.forEach(function(h){ if(h.getBoundingClientRect().top<140) best=h; });
  [].slice.call(toc.querySelectorAll('a')).forEach(function(a){
    a.classList.toggle('act', !!best && a.getAttribute('href')==='#'+best.id);
  });
}
links.forEach(function(a){a.onclick=function(e){e.preventDefault();go(+a.dataset.i)}});
window.addEventListener('scroll',spy,{passive:true});

/* 目录 / 标题锚点：全部走 jump()，不依赖浏览器默认锚点行为 */
[].slice.call(document.querySelectorAll('a[href^="#h-"], a[href^="#doc-"]')).forEach(function(a){
  if(a.classList.contains('dlink')) return;
  a.addEventListener('click',function(e){
    e.preventDefault();
    var h=a.getAttribute('href');
    if(h.indexOf('#doc-')===0){ go(+h.slice(5)); try{history.replaceState(null,'',location.pathname+location.search+'#'+h.slice(1))}catch(err){} }
    else jump(decodeURIComponent(h.slice(1)));
  });
});

/* 代码块：语言标签 + 复制 */
[].slice.call(document.querySelectorAll('pre')).forEach(function(pre){
  var code=pre.querySelector('code')||pre, cls=(code.className||'').match(/language-([\w+-]+)/);
  var lab=document.createElement('span'); lab.className='lang'; lab.textContent=cls?cls[1]:'text'; pre.appendChild(lab);
  var btn=document.createElement('button'); btn.className='cp'; btn.type='button'; btn.textContent='复制'; pre.appendChild(btn);
  btn.onclick=function(){
    var t=code.innerText;
    var done=function(){btn.textContent='已复制';setTimeout(function(){btn.textContent='复制'},1200)};
    function fallback(){var ta=document.createElement('textarea');ta.value=t;ta.style.position='fixed';ta.style.opacity='0';document.body.appendChild(ta);ta.select();try{document.execCommand('copy')}catch(e){}document.body.removeChild(ta);done()}
    if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).then(done,fallback)}else{fallback()}
  };
});

/* 搜索：按标题或正文命中过滤左侧文档列表 */
var box=document.querySelector('header input');
box.addEventListener('input',function(){
  var q=box.value.trim().toLowerCase();
  links.forEach(function(a){
    var d=docs[+a.dataset.i];
    var hit=!q||a.textContent.toLowerCase().indexOf(q)>=0||(d&&d.innerText.toLowerCase().indexOf(q)>=0);
    a.style.display=hit?'':'none';
  });
});
box.addEventListener('keydown',function(e){ if(e.key==='Escape'){box.value='';box.dispatchEvent(new Event('input'))} });

/* 移动端侧栏 */
document.querySelector('.burger').onclick=function(e){e.stopPropagation();aside.classList.toggle('open')};
document.querySelector('main').addEventListener('click',function(){aside.classList.remove('open')});

/* 首次进来按 hash 定位 */
function route(){
  var h=decodeURIComponent((location.hash||'').slice(1));
  if(!h){ go(0); return; }
  var m=h.match(/^doc-(\d+)/);
  if(m){ go(+m[1]); return; }
  if(!jump(h, true)) go(0);
}
window.addEventListener('hashchange',route); route();
"""

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
           "%3Crect width='32' height='32' rx='7' fill='%230f172a'/%3E"
           "%3Ctext x='16' y='22' font-size='15' text-anchor='middle' fill='%23fff' font-family='sans-serif'%3E%E5%8F%82%3C/text%3E%3C/svg%3E")

page = ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
 '<meta name="viewport" content="width=device-width,initial-scale=1">'
 '<title>叁悟国学 · API 文档</title>'
 '<meta name="description" content="叁悟国学 客户端 API 文档">'
 '<link rel="icon" href="' + FAVICON + '">'
 '<style>' + CSS + '</style></head><body>'
 '<header><button class="burger" aria-label="目录">☰</button>'
 '<b>叁悟国学 · API 文档</b><span class="tag">共 ' + str(len(docs)) + ' 篇 · 持续更新</span>'
 '<span class="sp"></span><input type="search" placeholder="搜索接口 / 关键词（Esc 清除）">'
 '<a class="repo" href="https://github.com/Club6663629/sanwu-api-docs" target="_blank" rel="noopener">源文件仓库 ↗</a></header>'
 '<div class="wrap"><aside><h6>文档</h6>' + doc_nav + tocs + '</aside>'
 '<main>' + (panes or '<p class="empty">src/ 下还没有 .md 文档</p>') + '</main></div>'
 '<script>' + JS + '</script></body></html>')

(OUT/'index.html').write_text(page, encoding='utf-8')
(OUT/'docs.json').write_text(json.dumps(
    [{'title': d['title'], 'file': d['file'], 'markdown': d['raw']} for d in docs], ensure_ascii=False), encoding='utf-8')
print('built %d docs, %d bytes, %d toc entries' % (len(docs), (OUT/'index.html').stat().st_size, sum(len(d['toc']) for d in docs)))
