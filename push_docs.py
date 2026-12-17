#!/usr/bin/env python3
# 把 docs/api 的源文档 + 构建产物推到 Club6663629/sanwu-api-docs（供 GitHub Pages 在线查看）
import os,json,base64,urllib.request,urllib.error,pathlib
T=open('/data/workspace/creds/github_sanwu_classic.txt').read().strip()
REPO="Club6663629/sanwu-api-docs"
ROOT=pathlib.Path('/data/workspace/sanwu-backend/docs/api')
MSG=os.environ.get('MSG','docs: 初始化在线 API 文档站')
def api(p,m="GET",d=None):
    r=urllib.request.Request("https://api.github.com"+p,method=m,
        data=json.dumps(d).encode() if d is not None else None,
        headers={"Authorization":"Bearer "+T,"User-Agent":"sanwu-docs","Accept":"application/vnd.github+json","Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(r,timeout=60) as x: return json.loads(x.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise SystemExit("API %s %s: %s"%(e.code,p,e.read().decode()[:300]))
# 仓库不存在则创建
try: api("/repos/"+REPO)
except SystemExit: api("/orgs/Club6663629/repos","POST",{"name":"sanwu-api-docs","private":False,"description":"叁悟国学 · API 文档（在线版，源文件在 src/）","auto_init":False})
# 组装文件：README/build.py/src/*.md/dist/index.html -> docs/index.html
files={}
files['README.md']=(ROOT/'README.md').read_bytes()
files['build.py']=(ROOT/'build.py').read_bytes()
files['push_docs.py']=(ROOT/'push_docs.py').read_bytes()
for p in sorted((ROOT/'src').glob('*.md')):
    files['src/'+p.name]=p.read_bytes()
files['docs/index.html']=(ROOT/'dist/index.html').read_bytes()
files['docs/docs.json']=(ROOT/'dist/docs.json').read_bytes()
files['docs/.nojekyll']=b''
files['.nojekyll']=b''
print("files",len(files))
entries=[]
for rel,b in files.items():
    blob=api("/repos/%s/git/blobs"%REPO,"POST",{"content":base64.b64encode(b).decode(),"encoding":"base64"})
    entries.append({"path":rel,"mode":"100644","type":"blob","sha":blob["sha"]})
tree=api("/repos/%s/git/trees"%REPO,"POST",{"tree":entries})
cm=api("/repos/%s/git/commits"%REPO,"POST",{"message":MSG,"tree":tree["sha"]})
try:
    api("/repos/%s/git/refs/heads/main"%REPO,"PATCH",{"sha":cm["sha"],"force":True})
except SystemExit:
    api("/repos/%s/git/refs"%REPO,"POST",{"ref":"refs/heads/main","sha":cm["sha"]})
print("done",cm["sha"])
