#!/usr/bin/env python3
"""Validate the explicit public file boundary and generated static site. No matched secrets in logs."""
import argparse,hashlib,json,re,subprocess,sys
from pathlib import Path
from html.parser import HTMLParser
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[2]
STATIC={'.gitleaks.toml','.gitignore','.public-export-marker','README.md','SECURITY.md','.github/workflows/publish.yml','site/paper-summaries.json','site/publications.json','site/registration.json','site/scripts/markdown_blocks.py','site/scripts/test_markdown.py','site/formatting-example.md','site/assets/article.js','site/assets/vendor/mermaid-12.2.0.min.js','site/assets/vendor/highlight-11.12.0.min.js','site/assets/vendor/licenses.json','site/assets/site.css','site/assets/site.js','site/assets/archive.js','site/assets/share.js','site/assets/wechat-share.js','site/assets/wechat-cover.png','ops/wechat-sign.py','ops/test-wechat-sign.py','site/assets/share-cover.png','site/scripts/build.py','site/scripts/build-source-page.py','site/scripts/check.py','site/scripts/package.py','ops/pull-release.py','site/assets/music/bootstrap.js','site/assets/music/player.js','site/assets/music/liquid-glass.js','site/assets/music/music.css','site/assets/music/shell.html'}
STATIC.update({'site/scripts/trends.py', 'site/trends.json', 'site/assets/trends.js', 'site/trend-updates.json', 'site/assets/trends.css'})
PATTERNS=[('private key',r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),('GitHub credential',r'(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})'),('cloud access key',r'(?:AKIA|ASIA)[A-Z0-9]{16}|AKID[A-Za-z0-9]{28,}'),('credential URL',r'https?://[^\s/@:]+:[^\s/@]+@'),('credential assignment',r'(?i)(?:api[_-]?key|app[_-]?secret|access[_-]?token|password|secret[_-]?key)\s*[=:]\s*[\"\x27][A-Za-z0-9/+_=-]{12,}'),('local metadata',r'/Users/[A-Za-z0-9_-]+/|/home/[A-Za-z0-9_-]+/')]
# This exact public newsroom URL contains /home/company/, not a host filesystem path.
# It is exempt only from the local-path detector; all credential rules still inspect it.
PUBLIC_NEWSROOM_URL='https://www.cadence.com/en_US/home/company/newsroom/press-releases/pr/2026/cadence-introduces-maestro-a-domain-specialized-ai-model.html'
def scan(paths):
 bad=[]
 for path in paths:
  rel=path.relative_to(ROOT).as_posix()
  if path.is_symlink():bad.append((rel,'symlink'));continue
  issue_text=re.fullmatch(r'issues/\d{4}-\d{2}-\d{2}(?:-[a-z0-9]+)*/(?:article\.md|issue\.json|sources\.json|zotero-papers\.json)',rel)
  issue_image=re.fullmatch(r'issues/\d{4}-\d{2}-\d{2}(?:-[a-z0-9]+)*/images/[A-Za-z0-9._-]+\.png',rel)
  if rel not in STATIC and not issue_text and not issue_image:bad.append((rel,'not in public allowlist'))
  if rel in ['site/assets/share-cover.png','site/assets/wechat-cover.png'] or issue_image:
   data=path.read_bytes();width,height=(1200,630) if rel.endswith('/share-cover.png') else (512,512)
   if issue_image:
    assert data[:8]==b'\x89PNG\r\n\x1a\n' and len(data)<=5_000_000,'Invalid article image'
   else:
    assert data[:8]==b'\x89PNG\r\n\x1a\n' and data[16:24]==width.to_bytes(4,'big')+height.to_bytes(4,'big'),'Invalid share cover'
   continue
  text=path.read_text()
  for label,pattern in PATTERNS:
   # Scanner code contains detector literals, not actual deployment information.
   if rel=='site/scripts/check.py' and label=='local metadata':continue
   inspected=text.replace(PUBLIC_NEWSROOM_URL,'') if label=='local metadata' else text
   if re.search(pattern,inspected):bad.append((rel,label))
 if bad:
  for rel,label in bad:print(rel+': '+label,file=sys.stderr)
  raise SystemExit('Public boundary scan failed (values redacted)')
def sources():
 result=[]
 for p in ROOT.rglob('*'):
  if not p.is_file():continue
  rel=p.relative_to(ROOT)
  if '.git' in rel.parts or '__pycache__' in rel.parts or rel.parts[0] in ['public','release'] or str(rel).startswith(('site/dist/','site/preview/')) or p.suffix=='.pyc' or p.name.startswith('.scan-') or p.name in ['build-receipt.json','preview-build.json']:continue
  result.append(p)
 return result
class Links(HTMLParser):
 def __init__(self,root):super().__init__();self.root=root
 def handle_starttag(self,t,attrs):
  for k,v in attrs:
   if k in ['href','src'] and v.startswith('/juju-radar/'):
    path=v.removeprefix('/juju-radar/').split('?')[0].split('#')[0]
    if not path or path.endswith('/'):path+='index.html'
    assert (self.root/path).is_file(),'Missing link '+path

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--source-only',action='store_true');a=ap.parse_args()
 scan(sources())
 if not a.source_only:
  subprocess.run([sys.executable,str(ROOT/'site/scripts/test_markdown.py')],check=True)
  dist=ROOT/'site/dist';data=json.loads((dist/'catalog.json').read_text());paper_count=sum(e['type']=='paper' for e in data['entries'])
  for p in dist.rglob('*.html'):
   Links(dist).feed(p.read_text())
   if not p.relative_to(dist).parts[0]=='assets':assert '粤ICP备2025379346号-1' in p.read_text()
  for name,count in [('feed.xml',len(data['issues'])),('papers.xml',paper_count)]:
   items=ET.parse(dist/name).findall('./channel/item');assert len(items)==count;assert len({i.findtext('guid') for i in items})==count
  assert (dist/'papers.ris').read_text().count('ER  -')==paper_count
  sitemap={n.text for n in ET.parse(dist/'sitemap.xml').iter() if n.tag.endswith('loc')}
  import trends
  model=trends.build_model(data)
  overview=(dist/'trends/index.html').read_text()
  assert 'href="/juju-radar/trends/"' in (dist/'index.html').read_text()
  assert 'https://www.asteronline.cn/juju-radar/trends/' in sitemap
  assert overview.count('class="tr-cell"')==16*len(model['spans'])
  assert overview.count('<th scope="row">')==16
  for t in model['topics']:
   path=trends.ROOT+t['slug']+'/'
   assert 'https://www.asteronline.cn'+path in sitemap and 'href="'+path+'"' in overview
   page=(dist/'trends'/t['slug']/'index.html').read_text()
   assert page.count('class="tr-pick"')==len(model['spans'])
   assert page.count('class="tr-stage"')>=len(t['stages'])
   assert all('href="'+model['docs'][i]['path']+'"' in page for i in t['members'])
  for section in ['read','notes','papers','projects']:
   for page in (dist/section).glob('*/index.html'):
    source=page.read_text();markup=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',source,re.S)[1])
    article=next(n for n in markup['@graph'] if n['@type']=='Article')
    assert article['url'] in sitemap and article['headline'] and article['description']
  assert 'Sitemap: https://www.asteronline.cn/juju-radar/sitemap.xml' in (dist/'robots.txt').read_text()

  assert not any(e['type']=='project' for e in data['entries'])
  library=(dist/'papers/index.html').read_text()
  for e in data['entries']:
   if e['type']=='paper':
    assert e['title_zh'] and e['summary']
    assert 'href="'+e['path']+'"' in library
  assert len({i['id'] for i in data['issues']})==len(data['issues'])
  archive=(dist/'archive/index.html').read_text()
  assert archive.count('class="archive-group"')==len({i['date'] for i in data['issues']})
  for i in data['issues']:
   assert re.fullmatch(r'\d{4}-\d{2}-\d{2}',i['date'])
   if i['kind']=='special':
    selected=[e for e in data['entries'] if e['type']=='news' and i['id'] in e['issue_ids']]
    assert len(selected)==1 and selected[0]['path']==i['path']
    assert 'href="'+i['path']+'"' in (dist/'specials/index.html').read_text()
  for e in data['entries']:
   if e['type']=='news':assert 'href="'+e['path']+'"' in archive,'Archive omits selected item '+e['id']
 print('Public file allowlist and '+('source' if a.source_only else 'site')+' checks passed')
if __name__=='__main__':main()
