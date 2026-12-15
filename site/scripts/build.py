#!/usr/bin/env python3
"""Build a dependency-free public archive. Only explicitly approved content can deploy."""
import argparse, hashlib, html, json, re, shutil
from pathlib import Path
from datetime import datetime, timezone, timedelta
from email.utils import format_datetime
from xml.etree import ElementTree as ET
import trends
from markdown_blocks import render_markdown, mask_fences, split_sections, before_sources
ROOT=Path(__file__).resolve().parents[2]; SITE=ROOT/'site'; BASE='https://www.asteronline.cn/juju-radar/'; PREFIX='/juju-radar/'
E=lambda x:html.escape(str(x),quote=True)
FILES=['article.md','issue.json','sources.json','zotero-papers.json']
def website_article(folder):
 # Optional web edition keeps the saved WeChat source and its receipt intact.
 override=folder/'article-web.md'
 return (override if override.is_file() else folder/'article.md').read_text()
def digest(folder):
 # Delivery metadata can change without editorial changes. Hash only public editorial fields.
 parts=[]
 for name in FILES+(['article-web.md'] if (folder/'article-web.md').is_file() else []):
  p=folder/name
  if p.exists():
   d=p.read_text()
   if name=='issue.json':
    info=json.loads(d)
    public=info.get('sources',[])
    if info.get('kind')=='special':public={k:info.get(k) for k in ['sources','date','issue_id','kind','section','published_at']}
    d=json.dumps(public,ensure_ascii=False,sort_keys=True)
   if name=='sources.json':d=json.dumps(json.loads(d).get('sources',[]),ensure_ascii=False,sort_keys=True)
   parts.append(name+'\n'+d)
 return hashlib.sha256('\n'.join(parts).encode()).hexdigest()
def plain(s):
 s=re.sub(r'\[([^\]]+)\]\([^\)]+\)',r'\1',s)
 s=re.sub(r'<!--.*?-->','',s,flags=re.S)
 return re.sub(r'[*#>`]','',s).strip()
def display_title(title):
 # Keep catch-up status in source metadata and prose, rather than prefixing website titles.
 match=re.match(r'^([^\w\u4e00-\u9fff]*)(?:近期(?:论文|安全)?补看|补看)(.*)$',title.strip())
 remainder=match[2].lstrip(' \t：:｜|') if match else ''
 return match[1]+remainder if remainder else title
def inline(s):
 tokens=[];prefix='RADARINLINE'
 while prefix in s:prefix+='X'
 def stash(value):
  tokens.append(value);return prefix+str(len(tokens)-1)+'END'
 def code(m):return stash('<code>'+E(m[2].replace('\n',' '))+'</code>')
 s=re.sub(r'(`+)(.+?)(?<!`)\1(?!`)',code,s,flags=re.S)
 s=re.sub(r'<!--.*?-->','',s,flags=re.S)
 def image(m):
  u=html.unescape(m[2]);alt=E(m[1])
  if not u.startswith(('https://','http://',PREFIX)):return E(m[0])
  return stash(f'<img src="{E(u)}" alt="{alt}" loading="lazy">')
 def link(m):
  u=html.unescape(m[2]);label=E(m[1])
  return stash(f'<a href="{E(u)}" target="_blank" rel="noopener noreferrer">{label}</a>' if u.startswith(('https://','http://')) else label)
 s=re.sub(r'!\[([^\]]*)\]\(([^\s)]+)\)',image,s)
 s=re.sub(r'\[([^\]]+)\]\((https?://[^\s)]+)\)',link,s)
 s=E(s);s=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s)
 for i,t in reversed(list(enumerate(tokens))):s=s.replace(prefix+str(i)+'END',t)
 return s

def md(s,enhanced=True):
 return render_markdown(s,inline,display_title,enhanced)
def paragraphs(text):
 return [plain(x) for x in text.split('\n\n') if len(plain(x))>45 and not x.lstrip().startswith(('#','>','['))]
def uniq(values):
 return list(dict.fromkeys(v for v in values if v))
def source_for_item(issue_id,sources,item_index,heading,body):
 """Bind one scored article section to its editorial source, never to a Markdown heading offset."""
 prose=mask_fences(body)
 inline_urls=re.findall(r'\]\((https?://[^)]+)\)',prose)
 marker=re.search(r'<!--\s*source-id:\s*([^\s>]+)\s*-->',prose)
 if issue_id[:10]>='2026-09-22' and not marker:
  raise ValueError(f'{issue_id}: missing source-id for {heading}')
 source=None
 if marker:
  matches=[s for s in sources if str(s.get('id',''))==marker[1]]
  if len(matches)!=1:raise ValueError(f'{issue_id}: unknown or duplicate source-id {marker[1]} for {heading}')
  source=matches[0]
 if source is None and inline_urls:
  matches=[]
  for s in sources:
   known={s.get('url'),*s.get('related_urls',[])}
   if any(u in known for u in inline_urls):matches.append(s)
  if len(matches)==1:source=matches[0]
 if source is None:
  if item_index>=len(sources):raise ValueError(f'{issue_id}: more scored article sections than sources')
  source=sources[item_index]
 meta=next((plain(x) for x in prose.split('\n\n') if re.search(r'\d(?:\.\d)?/10',plain(x))), '')
 declared=re.split(r'\s+·\s+\d(?:\.\d)?/10',meta,maxsplit=1)[0].strip()
 actual=str(source.get('category','')).strip()
 catnorm=lambda x:re.sub(r'[^0-9a-z\u4e00-\u9fff]+|[与和]','',re.sub(r'^(?:近期)?补看\s*[·｜|:]?\s*','',x).lower())
 if source.get('id') and declared and actual and catnorm(declared)!=catnorm(actual):
  raise ValueError(f'{issue_id}: source mapping mismatch for {heading}: article category {declared!r}, source category {actual!r}')
 known_urls={source.get('url'),*source.get('related_urls',[])}
 public_url=(inline_urls[0] if inline_urls and not source.get('id') else next((u for u in inline_urls if u in known_urls),source.get('url')))
 return source,public_url,uniq([source.get('url'),*source.get('related_urls',[]),*inline_urls])
def topics(text):
 patterns={'Agent':['agent','astra','终端','客服'],'机器人':['机器人','具身'],'视觉与多模态':['视频','视觉','图像','worldsculpt','3d'],'AI 科研':['science','生物','衰老','数学','科研','navier','费马'],'算力与推理':['推理','缓存','kv','芯片','算力','diffusion'],'开源与训练':['训练','开源','distillation','compile'],'产业与安全':['战略','收购','事故','安全','越界','司法','监控']}
 result=[k for k,vs in patterns.items() if any(v.lower() in text.lower() for v in vs)]
 return result or ['其他']
def slug(x):return hashlib.sha256(x.encode()).hexdigest()[:16]
def jsonwrite(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2).replace('https://happy.asteronline.cn','https://www.asteronline.cn')+'\n')
def ris(p):
 def f(k,v):return k+'  - '+' '.join(str(v).splitlines())+'\n' if v else ''
 s=f('TY',{'report':'RPRT','journalArticle':'JOUR'}.get(p.get('item_type'),'UNPB'))+f('TI',p['title'])+f('UR',p['url'])+f('DO',p.get('doi'))+f('DA',p.get('published_date'))+f('JO',p.get('publicationTitle'))
 for a in p.get('authors',[]):s+=f('AU',a)
 for t in p.get('tags',[]):s+=f('KW',t)
 return s+f('N1',p['note'])+'ER  -\n'
ARROW='<svg class="arrow" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 10h13m-5-5 5 5-5 5"/></svg>'
def build(preview=False):
 registration=json.loads((SITE/'registration.json').read_text())
 paper_summaries=json.loads((SITE/'paper-summaries.json').read_text())
 registration_html='<div class="registration">'+''.join('<a href="'+E(registration[k+'_url'])+'" target="_blank" rel="noopener noreferrer">'+E(registration[k+'_number'])+'</a>' for k in ['icp','police'])+'</div>'
 approvals=json.loads((SITE/'publications.json').read_text())
 folders=[ROOT/'issues'/d for d in sorted(approvals['issues'])]
 if preview:
  folders=sorted(
   p for p in (ROOT/'issues').iterdir()
   if re.fullmatch(r'\d{4}-\d{2}-\d{2}(?:-[a-z0-9]+)*',p.name)
   and all((p/name).exists() for name in FILES)
  )
 for p in folders:
  if not preview and approvals['issues'][p.name]['sha256']!=digest(p):raise ValueError('Content changed since approval: '+p.name)
 out=SITE/('preview' if preview else 'dist');out.mkdir(exist_ok=True)
 for old in out.iterdir():
  if old.is_dir():shutil.rmtree(old)
  else:old.unlink()
 css=(SITE/'assets/site.css').read_bytes();js=(SITE/'assets/site.js').read_bytes();cv=hashlib.sha256(css).hexdigest()[:10];jv=hashlib.sha256(js).hexdigest()[:10]
 (out/'assets').mkdir();(out/f'assets/site-{cv}.css').write_bytes(css);(out/f'assets/site-{jv}.js').write_bytes(js)
 article_js=(SITE/'assets/article.js').read_bytes();article_version=hashlib.sha256(article_js).hexdigest()[:10]
 (out/f'assets/article-{article_version}.js').write_bytes(article_js)
 vendor=json.loads((SITE/'assets/vendor/licenses.json').read_text())['packages']
 (out/'assets/vendor').mkdir()
 for package in vendor:
  name=package['file'];source=SITE/'assets/vendor'/name
  if Path(name).name!=name or not re.fullmatch(r'[a-z0-9.-]+\.min\.js',name):raise ValueError('Invalid rendering asset')
  if hashlib.sha256(source.read_bytes()).hexdigest()!=package['sha256']:raise ValueError('Rendering asset checksum mismatch')
  shutil.copy2(source,out/'assets/vendor'/name)
 shutil.copy2(SITE/'assets/vendor/licenses.json',out/'assets/vendor/licenses.json')
 mermaid_asset=next(p['file'] for p in vendor if p['name']=='mermaid')
 highlight_asset=next(p['file'] for p in vendor if p['name']=='@highlightjs/cdn-assets')
 music_source=SITE/'assets/music'
 music_names=['bootstrap.js','player.js','liquid-glass.js','music.css','shell.html']
 music_version=hashlib.sha256(b''.join((music_source/n).read_bytes() for n in music_names)).hexdigest()[:10]
 music_dest=out/'assets'/('music-'+music_version);music_dest.mkdir()
 for name in music_names:shutil.copyfile(music_source/name,music_dest/name)
 archive_js=(SITE/'assets/archive.js').read_bytes();av=hashlib.sha256(archive_js).hexdigest()[:10]
 (out/f'assets/archive-{av}.js').write_bytes(archive_js)
 share_js=(SITE/'assets/share.js').read_bytes();sv=hashlib.sha256(share_js).hexdigest()[:10]
 (out/f'assets/share-{sv}.js').write_bytes(share_js)
 shutil.copyfile(SITE/'assets/share-cover.png',out/'assets/share-cover.png')
 shutil.copyfile(SITE/'assets/wechat-cover.png',out/'assets/wechat-cover.png')
 wxjs=(SITE/'assets/wechat-share.js').read_bytes();wv=hashlib.sha256(wxjs).hexdigest()[:10]
 (out/f'assets/wechat-share-{wv}.js').write_bytes(wxjs)
 def share_button(title,path,label='分享'):
  return f'<button type="button" class="share-button" data-share-title="{E(title)}" data-share-url="{E(BASE+path.removeprefix(PREFIX))}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M12 15V3m-4 4 4-4 4 4M5 12v8h14v-8"/></svg>{label}</button>'
 def shell(title,body,canonical='',script='',description=''):
  if any(marker in body for marker in ['class="code-block"','class="mermaid-block"','class="table-block"']):
   script+=f'<script src="{PREFIX}assets/article-{article_version}.js" data-mermaid-src="{PREFIX}assets/vendor/{mermaid_asset}" data-highlight-src="{PREFIX}assets/vendor/{highlight_asset}" defer></script>'
  description=' '.join((description or '每日 AI 动态、论文和开源项目，附中文解读与原始链接。').split())[:180]
  article=canonical.startswith(('notes/','read/','projects/')) or (canonical.startswith('papers/') and canonical!='papers/')
  website={'@type':'WebSite','@id':BASE+'#website','url':BASE,'name':'Juju Radar','alternateName':'JuJu雷达','inLanguage':'zh-CN'}
  publisher={'@type':'Organization','@id':BASE+'about/#publisher','name':'Juju Radar','url':BASE+'about/'}
  page={'@type':'Article' if article else 'WebPage','@id':BASE+canonical+'#page','url':BASE+canonical,'name':title,'description':description,'inLanguage':'zh-CN','isPartOf':{'@id':BASE+'#website'}}
  if article:
   page.update({'headline':title,'mainEntityOfPage':BASE+canonical,'publisher':{'@id':BASE+'about/#publisher'},'image':BASE+'assets/share-cover.png'})
   citations=list(dict.fromkeys(html.unescape(u) for u in re.findall(r'href="(https?://[^"]+)"',body) if not u.startswith(BASE)))
   if citations:page['citation']=citations
  crumbs=[{'@type':'ListItem','position':1,'name':'Juju Radar','item':BASE}]
  if canonical:
   crumbs.append({'@type':'ListItem','position':2,'name':title,'item':BASE+canonical})
   body=re.sub(r'(<main[^>]*>)',lambda m:m[0]+f'<nav class="breadcrumbs" aria-label="面包屑"><a href="{PREFIX}">Juju Radar</a><span aria-hidden="true"> / </span><span aria-current="page">{E(title)}</span></nav>',body,count=1)
  schema=json.dumps({'@context':'https://schema.org','@graph':[website,publisher,page,{'@type':'BreadcrumbList','itemListElement':crumbs}]},ensure_ascii=False).replace('<','\\u003c')
  if canonical.startswith(('notes/','read/','projects/')) or (canonical.startswith('papers/') and canonical!='papers/'):
   body=re.sub(r'(</h1>(?:<div class="meta">.*?</div>)?)',lambda m:m[0]+'<div class="share-actions">'+share_button(title,canonical)+'</div>',body,count=1)
  trends_active=' class="active" aria-current="page"' if canonical.startswith('trends/') else ''
  return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)} · Juju Radar</title><meta name="description" content="{E(description)}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(description)}"><meta property="og:url" content="{BASE+canonical}"><meta property="og:type" content="{'article' if canonical.startswith(('notes/','read/','projects/')) or (canonical.startswith('papers/') and canonical!='papers/') else 'website'}"><meta property="og:site_name" content="Juju Radar"><meta property="og:image" content="{BASE}assets/share-cover.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Juju Radar · AI 精选与研究笔记"><meta name="robots" content="index,follow,max-image-preview:large"><meta property="og:locale" content="zh_CN"><script type="application/ld+json">{schema}</script><link rel="icon" href="{BASE}assets/wechat-cover.png"><link rel="canonical" href="{BASE+canonical}"><link rel="stylesheet" href="{PREFIX}assets/site-{cv}.css"><link rel="alternate" type="application/rss+xml" title="Juju Radar 每日精选" href="{BASE}feed.xml"><link rel="alternate" type="application/rss+xml" title="Juju Radar 论文" href="{BASE}papers.xml"></head><body><div class="wrap"><header><a class="brand" href="{PREFIX}">Juju Radar</a><nav class="primary-nav" aria-label="主导航"><a data-view="daily" href="{PREFIX}">精选</a><a data-view="library" href="{PREFIX}papers/">论文库</a><a href="{PREFIX}specials/">深度解读</a><a href="{PREFIX}trends/"{trends_active}>趋势</a><a href="{PREFIX}archive/">往期</a><a href="{PREFIX}subscribe/">订阅</a></nav></header>{body}<footer><div class="footer-main"><span>内容由 AI 辅助整理 · 原始来源见各条链接</span><span><a href="{PREFIX}about/">关于与引用</a> · <a href="{PREFIX}subscribe/">RSS 与文献导出</a></span></div>{registration_html}</footer></div>{script}<script src="{PREFIX}assets/wechat-share-{wv}.js" defer></script><script src="{PREFIX}assets/share-{sv}.js" defer></script><script src="{PREFIX}assets/music-{music_version}/bootstrap.js" defer></script></body></html>'''
 def save(path,text):
  p=out/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text.replace('https://happy.asteronline.cn','https://www.asteronline.cn'))
 issues=[];entries=[];papers={};projects={}
 for folder in folders:
  issue_id=folder.name;article=website_article(folder);info=json.loads((folder/'issue.json').read_text());sources=json.loads((folder/'sources.json').read_text())['sources']
  date=info.get('date',issue_id[:10]);kind=info.get('kind','daily');special=kind=='special'
  datetime.strptime(date,'%Y-%m-%d')
  if not re.fullmatch(r'\d{4}-\d{2}-\d{2}(?:-[a-z0-9]+)*',issue_id) or not issue_id.startswith(date):raise ValueError('Invalid issue identifier')
  front=dict(re.findall(r'^(title|summary):\s*(.+)$',article,re.M));title=display_title(front['title']);desc=front.get('summary','')
  issues.append({'id':issue_id,'date':date,'kind':kind,'section':info.get('section','每日精选'),'published_at':info.get('published_at',date+'T09:00:00+08:00'),'title':title,'summary':desc,'path':PREFIX+'read/'+issue_id+'/','sources_url':BASE+issue_id+'/'})
  if special:
   entries.append({'id':issue_id,'type':'news','kind':'special','date':date,'dates':[date],'issue_ids':[issue_id],'title':title,'category':'特别版 · 深度解读','topics':topics(title+' '+desc),'summary':desc,'note':plain(article),'url':info['sources'][0]['url'],'path':PREFIX+'read/'+issue_id+'/','related_urls':[s['url'] for s in sources]})
  sections=split_sections(article)
  item_index=0
  for section_no,section in enumerate(sections,1):
   heading,_,body=section.partition('\n'); heading=heading.strip()
   if special or not re.search(r'\d(?:\.\d)?/10',mask_fences(body)[:180]):continue
   heading=re.sub(r'^[^\w\u4e00-\u9fff]+','',heading)
   source,public_url,related_urls=source_for_item(issue_id,info['sources'],item_index,heading,body)
   heading=display_title(heading)
   item_index+=1
   ps=paragraphs(body);summary=plain(next((b for b in mask_fences(body).split('\n\n') if len(plain(b))>45 and not b.lstrip().startswith(('#','>','['))), source.get('reason','')))
   category=source.get('category','AI 进展');path='notes/'+date+'-'+str(section_no)+'/'
   e={'id':date+'-'+str(section_no),'type':'news','kind':'daily','date':date,'dates':[date],'issue_ids':[issue_id],'source_id':source.get('id'),'title':heading,'category':category,'topics':topics(category+' '+heading),'summary':summary,'note':plain(body),'url':public_url,'path':PREFIX+path,'backfill':any(marker in str(source.get('window_status','')) for marker in ('补看','supplement')), 'related_urls':related_urls}
   entries.append(e)
   save(path+'index.html',shell(heading,f'<main class="reading"><a class="back" href="{PREFIX}read/{date}/">返回 {date} 完整精选</a><h1>{E(heading)}</h1><div class="meta">{date} 收录 · {E(category)}</div>{md(body)}<div class="actions"><a href="{E(public_url)}" target="_blank" rel="noopener noreferrer">查看原始资料 {ARROW}</a><a href="{BASE+date}/">本期全部原始资料</a></div></main>',path,description=summary))
  if not special and item_index!=len(info['sources']):raise ValueError(f'{issue_id}: {item_index} scored article sections but {len(info["sources"])} sources')
  text=before_sources(article)
  for image_rel in dict.fromkeys(re.findall(r'!\[[^\]]*\]\((images/[A-Za-z0-9._-]+\.png)\)',text)):
   source_image=folder/image_rel
   if not source_image.is_file():raise ValueError(f'{issue_id}: missing article image {image_rel}')
   target_image=out/'read'/issue_id/image_rel;target_image.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source_image,target_image)
   text=text.replace(']('+image_rel+')',']('+PREFIX+'read/'+issue_id+'/'+image_rel+')')
  text=re.sub(r'^---\n.*?\n---\n','',text,flags=re.S)
  edition='<span class="edition">特别版</span>' if special else ''
  back='specials/' if special else 'archive/'
  back_label='全部深度解读' if special else '全部往期'
  save('read/'+issue_id+'/index.html',shell(title,f'<main class="reading"><div class="reading-context"><a class="back" href="{PREFIX}{back}">{ARROW}{back_label}</a>{edition}</div>{md(text)}<div class="actions"><a href="{BASE+issue_id}/">本期全部原始资料 {ARROW}</a><a href="{PREFIX}?date={date}">当天精选列表</a></div></main>','read/'+issue_id+'/',description=desc))
  if (folder/'zotero-papers.json').exists():
   for p in json.loads((folder/'zotero-papers.json').read_text())['papers']:
    if p.get('evidence_status')!='primary_verified':continue
    ident=(p.get('doi') or p['id']).lower()
    if ident in papers:
     if date not in papers[ident]['dates']:papers[ident]['dates'].append(date)
     papers[ident]['issue_ids'].append(issue_id);continue
    papers[ident]={**p,'dates':[date],'issue_ids':[issue_id],'date':date}
  for s in sources:
   u=s['url'];m=re.match(r'https://github.com/([^/]+/[^/#?]+)',u)
   if not m:continue
   u='https://github.com/'+m[1].removesuffix('.git');ident=u.lower()
   if ident in projects:projects[ident]['dates'].append(date);continue
   parent=next((e for e in entries if e['date']==date and any(u in v for v in e.get('related_urls',[]))),None)
   projects[ident]={'id':ident,'type':'project','title':m[1],'url':u,'date':date,'dates':[date],'category':'开源项目','topics':topics(s.get('section','')+' '+(parent or {}).get('category','')),'summary':(parent or {}).get('summary','本期资料：'+s.get('section',s['label'])),'note':(parent or {}).get('note',s.get('section',s['label'])),'path':PREFIX+'projects/'+slug(ident)+'/'}
 allris=[]
 for ident,p in papers.items():
  path='papers/'+slug(ident)+'/'
  presentation=paper_summaries.get(ident)
  if not presentation:raise ValueError('Missing Chinese paper title and summary: '+ident)
  summary=presentation['summary']
  e={'id':ident,'type':'paper','item_type':p.get('item_type','preprint'),'title':p['title'],'title_zh':presentation['title_zh'],'date':p['date'],'dates':p['dates'],'issue_ids':p['issue_ids'],'url':p['url'],'category':('报告 / ' if p.get('item_type')=='report' else '论文 / ')+next((t for t in p.get('tags',[]) if t not in ['待阅读','补看','Juju Radar']),'研究'),'topics':topics(' '.join(p.get('tags',[]))+' '+p['title']),'summary':summary,'note':p['note'],'path':PREFIX+path,'authors':p.get('authors',[]),'backfill':'补看' in p.get('tags',[])}
  entries.append(e);pr=ris(p);allris.append(pr);save(path+'citation.ris',pr)
  note='\n\n'.join(re.sub(r'(https?://\S+)',lambda m:'['+m[1]+']('+m[1]+')',b) for b in p['note'].split('\n\n'))
  author='；'.join(p.get('authors',[]))
  date_label={'submitted':'提交日期','published':'发表日期'}.get(p.get('date_kind'),'首次公开')
  body=f'<main class="reading"><a class="back" href="{PREFIX}papers/">论文库</a><h1>{E(presentation["title_zh"])}</h1><p class="paper-original">{E(p["title"])}</p><p class="lead">{E(summary)}</p><p class="meta">{date_label}：{E(p.get("published_date","日期待补"))} · 收录：{E("、".join(p["dates"]))}</p>'+(f'<details><summary>作者</summary><p class="meta">{E(author)}</p></details>' if author else '')+f'<div class="actions"><a href="{E(p["url"])}" target="_blank" rel="noopener noreferrer">论文原文 {ARROW}</a>'+(f'<a href="{E(p["pdf_url"])}" target="_blank" rel="noopener noreferrer">PDF {ARROW}</a>' if p.get('pdf_url') else '')+f'<a href="{PREFIX+path}citation.ris" download>导入 Zotero（RIS）</a></div><h2>阅读笔记</h2>{md(note)}<p class="notice">笔记记录收录当期的判断。阅读一手材料不等于独立复现；后续进展请以原始来源为准。</p></main>'
  related=' · '.join(f'<a href="{PREFIX}read/{d}/">{E(d[:10])}{" 特别版" if d!=d[:10] else " 精选"}</a>' for d in p['issue_ids'])
  body=body.replace('<h2>阅读笔记</h2>','<p class="paper-issues">相关期次：'+related+'</p><h2>阅读笔记</h2>')
  save(path+'index.html',shell(presentation['title_zh'],body,path,description=summary))
 for e in projects.values():
  path=e['path'].removeprefix(PREFIX)
  save(path+'index.html',shell(e['title'],f'<main class="reading"><a class="back" href="{PREFIX}read/{e["date"]}/">对应文章</a><h1>{E(e["title"])}</h1><p class="meta">收录：{E("、".join(e["dates"]))}</p><p class="lead">{E(e["summary"])}</p><div class="actions"><a href="{E(e["url"])}" target="_blank" rel="noopener noreferrer">GitHub 仓库 {ARROW}</a><a href="{PREFIX}read/{e["date"]}/">查看本期文章</a></div><p class="notice">仓库状态可能随时间变化，开放范围与使用条件请查看项目自身的许可证和说明。</p></main>',path,description=e['summary']))
 issues.sort(key=lambda x:(x['date'],x['published_at']),reverse=True);entries.sort(key=lambda x:(x['date'],x.get('kind')=='special'),reverse=True);latest=issues[0]['date'];catalog={'latest':latest,'issues':issues,'entries':entries}
 issue_dates=list(dict.fromkeys(i['date'] for i in issues))
 specials=[i for i in issues if i['kind']=='special']
 daily_count=len(issues)-len(specials)
 trends.render(catalog,preview,out,save,shell)
 jsonwrite(out/'catalog.json',catalog);save('papers.ris','\n'.join(allris))
 dates=''.join(f'<li><a data-date="{d}" href="{PREFIX}?date={d}">{d.replace("-",".")}{"（本期）" if d==latest else ""}</a></li>' for d in issue_dates)
 sidebar=f'<aside class="sidebar"><section><h2>往期内容</h2><ul class="dates">{dates}</ul><a href="{PREFIX}archive/">查看全部 {ARROW}</a></section><section><h2>订阅与下载</h2><a class="sub-link" href="{PREFIX}subscribe/#daily">每日精选 RSS<small>每日精选与不定期特别版</small></a><a class="sub-link" href="{PREFIX}subscribe/#papers">论文 RSS<small>论文、报告与中文阅读笔记</small></a><a class="sub-link" href="{PREFIX}papers.ris" download>导出 Zotero 文献<small>全库 {len(papers)} 篇 · RIS 格式</small></a></section></aside>'
 cards=''.join(f'<article class="entry"><div class="meta">{E(e["category"])} · {e["date"]} 收录</div><h2><a href="{e["path"]}">{E(e["title"])}</a></h2><p>{E(e["summary"])}</p><div class="links">{share_button(e.get("title_zh",e["title"]),e["path"])}<a href="{e["path"]}">阅读笔记 {ARROW}</a><a href="{E(e["url"])}" target="_blank" rel="noopener noreferrer">原始资料 {ARROW}</a></div></article>' for e in entries if e['type']=='news' and e['date']==latest)
 topicopts=''.join(f'<option>{E(t)}</option>' for t in sorted(set(t for e in entries for t in e['topics'])))
 body=f'<main><h1>AI 精选</h1><p class="intro">每日 AI 动态、论文和开源项目，附中文解读与原始链接。</p><div class="meta">{latest.replace("-",".")} 更新 · {daily_count} 期精选 · {len(specials)} 篇深度解读 · {len(papers)} 篇论文与报告</div><div class="filters" role="search"><div class="search"><label class="sr-only" for="query">搜索资料</label><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/></svg><input id="query" type="search" placeholder="搜索精选内容、关键词…" autocomplete="off"></div><label class="sr-only" for="type">类型</label><select id="type"><option value="">精选</option></select><label class="sr-only" for="topic">主题</label><select id="topic"><option value="">全部主题</option>{topicopts}</select></div><div class="layout"><section aria-label="精选资料"><div class="section-head"><h2 class="section-title" id="results-title">最新精选</h2><p class="meta" id="result-count" role="status" aria-live="polite">{latest}</p></div><div id="results">{cards}</div></section>{sidebar}</div></main>'
 script='<script id="catalog-data" type="application/json">'+json.dumps(catalog,ensure_ascii=False).replace('<','\\u003c')+'</script>'+f'<script src="{PREFIX}assets/site-{jv}.js" defer></script>'
 save('index.html',shell('AI 精选与论文资料库',body,script=script))
 paper_cards=''.join(f'<article class="entry"><div class="meta">{E(e["category"])} · {e["date"]} 收录</div><h2><a href="{e["path"]}">{E(e["title_zh"])}</a></h2><p class="paper-original">{E(e["title"])}</p><p>{E(e["summary"])}</p><div class="links">{share_button(e.get("title_zh",e["title"]),e["path"])}<a href="{e["path"]}">阅读笔记 {ARROW}</a><a href="{E(e["url"])}" target="_blank" rel="noopener noreferrer">论文原文 {ARROW}</a></div><div class="paper-issues meta">相关期次：'+ ' · '.join(f'<a href="{PREFIX}read/{d}/">{E(d[:10])}{" 特别版" if d!=d[:10] else ""}</a>' for d in e.get('issue_ids',e['dates']))+'</div></article>' for e in entries if e['type']=='paper')
 library_body=body.replace('<h1>AI 精选</h1>','<h1>论文库</h1>').replace('每日 AI 动态、论文和开源项目，附中文解读与原始链接。','按研究主题查找论文，阅读方法与局限，查看原文或导入 Zotero。').replace('搜索精选内容、关键词…','搜索论文题目、作者、关键词…').replace('id="results-title">最新精选','id="results-title">全部论文').replace(cards,paper_cards).replace('<option value="">精选</option>','<option value="">论文</option>')
 save('papers/index.html',shell('论文库',library_body,'papers/',script=script))
 special_cards=''.join(f'<article class="entry"><div class="meta">特别版 · {i["date"]}</div><h2><a href="{i["path"]}">{E(i["title"])}</a></h2><p>{E(i["summary"])}</p><div class="links"><a href="{i["path"]}">阅读全文 {ARROW}</a>{share_button(i["title"],i["path"])}</div></article>' for i in specials)
 save('specials/index.html',shell('深度解读','<main class="reading"><h1>深度解读</h1><p class="lead">围绕一份报告或一个重要事件展开分析，说明关键发现、证据与争议。</p>'+special_cards+'</main>','specials/'))
 archive_groups=[]
 for date in issue_dates:
  editions=[i for i in issues if i['date']==date]
  issue=next((i for i in editions if i['kind']=='daily'),editions[0])
  daily=[e for e in entries if e['type']=='news' and date in e['dates']]
  special_count=sum(e.get('kind')=='special' for e in daily)
  count=f'{len(daily)-special_count} 条精选'+(f' · {special_count} 篇特别版' if special_count else '')
  rows=''.join(f'<li class="archive-item"><a class="archive-item-title" href="{e["path"]}">{E(e["title"])}</a><div class="meta">{E(e["category"])}{" · 补看" if e.get("backfill") else ""}</div></li>' for e in daily)
  archive_groups.append(f'<section class="archive-group" id="date-{date}" data-date="{date}"><div class="archive-heading"><h2>{date}</h2><span class="meta">{count}</span><a href="{issue["path"]}">阅读整期 {ARROW}</a>{share_button(issue["title"],issue["path"],"分享整期")}</div><p class="archive-issue-title">{E(issue["title"])}</p><ol class="archive-items">{rows}</ol></section>')
 save('archive/index.html',shell('往期归档','<main class="reading archive-page"><h1>往期归档</h1><p class="lead">按日期查看每条精选与特别版，也可以阅读整期文章。</p>'+''.join(archive_groups)+'</main>','archive/',script=f'<script src="{PREFIX}assets/archive-{av}.js" defer></script>'))
 save('subscribe/index.html',shell('订阅与导出',f'<main class="reading"><h1>订阅与下载</h1><p class="lead">支持 RSS 订阅和 Zotero 文献导入。</p><h2 id="daily">每日精选 RSS</h2><p>每日精选与特别版各一条，包含完整正文。复制下面的地址，在 RSS 阅读器中添加订阅。</p><a class="feed-url" href="{BASE}feed.xml">{BASE}feed.xml</a><h2 id="papers">论文 RSS</h2><p>每篇论文一条，附中文笔记和原始链接。同一论文重复收录时保留同一条订阅标识。</p><a class="feed-url" href="{BASE}papers.xml">{BASE}papers.xml</a><h2>导入 Zotero</h2><p><a href="{PREFIX}papers.ris" download>下载全部 {len(papers)} 篇论文（RIS）</a></p><p>在 Zotero 中选择“文件 → 导入”，打开下载的 RIS 文件。单篇论文页面也提供独立下载；PDF 为原始链接，未打包全文。</p><h2>内容如何更新</h2><p>每天整理一手材料，保留入选理由和证据边界；核验后每天更新。更正沿用原链接。所有日期均区分收录日与原始发布日期。</p></main>','subscribe/'))
 def feed(filename,title,items):
  ET.register_namespace('atom','http://www.w3.org/2005/Atom');root=ET.Element('rss',version='2.0');ch=ET.SubElement(root,'channel')
  for k,v in [('title',title),('link',BASE),('description','Juju Radar 中文精选与原始资料'),('language','zh-CN')]:ET.SubElement(ch,k).text=v
  ET.SubElement(ch,'{http://www.w3.org/2005/Atom}link',href=BASE+filename,rel='self',type='application/rss+xml')
  for item in items:
   node=ET.SubElement(ch,'item')
   for k in ['title','link','description','pubDate']:ET.SubElement(node,k).text=item[k].replace('https://happy.asteronline.cn','https://www.asteronline.cn')
   ET.SubElement(node,'guid',isPermaLink='true').text=item.get('guid',item['link'].replace('https://www.asteronline.cn','https://happy.asteronline.cn'))
  ET.ElementTree(root).write(out/filename,encoding='utf-8',xml_declaration=True)
 def pub(date):return format_datetime(datetime.fromisoformat(date).replace(hour=9,tzinfo=timezone(timedelta(hours=8))))
 feed('feed.xml','Juju Radar 精选与深度解读',[{'title':('【特别版】' if i['kind']=='special' else '')+i['title'],'link':BASE+'read/'+i['id']+'/','guid':(BASE if i['kind']=='special' else BASE.replace('https://www.asteronline.cn','https://happy.asteronline.cn'))+'read/'+i['id']+'/','description':md(before_sources(website_article(ROOT/'issues'/i['id'])),enhanced=False),'pubDate':format_datetime(datetime.fromisoformat(i['published_at'])) if i['kind']=='special' else pub(i['date'])} for i in issues])
 feed('papers.xml','Juju Radar 论文',[{'title':p['title'],'link':BASE+'papers/'+slug(ident)+'/','description':md(p['note'],enhanced=False)+'<p><a href="'+E(p['url'])+'">论文原文</a></p>','pubDate':pub(p['date'])} for ident,p in sorted(papers.items(),key=lambda kv:kv[1]['date'],reverse=True)])
 save('about/formatting/index.html',shell('文章排版示例','<main class="reading"><a class="back" href="'+PREFIX+'about/">返回关于页面</a>'+md((SITE/'formatting-example.md').read_text())+'</main>','about/formatting/',description='查看表格、代码高亮与复制、Mermaid流程图和时序图的实际阅读效果。'))
 save('about/index.html',shell('关于 JuJu雷达与引用说明',f'<main class="reading"><h1>关于 JuJu雷达</h1><p class="lead">Juju Radar（JuJu雷达）整理 AI 动态、论文与开源项目，提供中文解读和原始资料链接。</p><h2>内容与来源</h2><p>内容由 AI 辅助整理。文章保留原始来源，论文笔记区分方法与局限；收录不代表独立复现或对结论作出保证。阅读具体判断时，请同时核对原始材料。</p><h2>日期与更正</h2><p>收录日期表示本站整理该资料的日期，不等于事件发生或论文首次公开的日期。后续修订沿用原文章链接。</p><h2>如何引用</h2><p>引用本站中文解读时，请注明文章标题、Juju Radar、文章永久链接及访问日期。引用论文或项目自身的结论时，请优先标注原论文、作者或项目，并保留原始链接。</p><h2>阅读功能</h2><p><a href="{PREFIX}about/formatting/">查看表格、代码和图示的排版示例</a></p><h2>查找与订阅</h2><p><a href="{PREFIX}archive/">往期精选</a> · <a href="{PREFIX}papers/">论文库</a> · <a href="{PREFIX}specials/">深度解读</a> · <a href="{PREFIX}trends/">趋势</a> · <a href="{PREFIX}subscribe/">RSS 与文献导出</a></p></main>','about/',description='了解 Juju Radar 的 AI 中文精选、原始资料、收录日期和引用方式。'))
 save('robots.txt','User-agent: *\nAllow: /juju-radar/\nDisallow: /juju-radar/api/\nDisallow: /juju-radar/music-v1/\n\nSitemap: '+BASE+'sitemap.xml\n')
 urls=sorted({str(p.relative_to(out)).removesuffix('index.html') for p in out.rglob('index.html') if 'assets' not in p.relative_to(out).parts})
 sm=ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
 for path in urls:ET.SubElement(ET.SubElement(sm,'url'),'loc').text=BASE+path
 ET.ElementTree(sm).write(out/'sitemap.xml',encoding='utf-8',xml_declaration=True)
 # The withdrawn guide's existing share link leads to the full analysis.
 retired_target=BASE+'read/2026-09-11-anthropic/'
 save('guides/anthropic-2026-09/index.html',f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,follow"><meta http-equiv="refresh" content="0;url={retired_target}"><link rel="canonical" href="{retired_target}"><title>前往深度解读 · Juju Radar</title></head><body><p><a href="{retired_target}">阅读 Anthropic 报告深度解读</a></p>{registration_html}</body></html>')
 manifest={'mode':'preview' if preview else 'public','issues':{p.name:digest(p) for p in folders},'counts':{'issues':len(issues),'papers':len(papers),'projects':len(projects),'entries':len(entries)},'files':{str(p.relative_to(out)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.rglob('*')) if p.is_file()}}
 jsonwrite(SITE/('preview-build.json' if preview else 'build-receipt.json'),manifest)
 print(json.dumps({'output':str(out),**manifest['counts']},ensure_ascii=False))
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--preview',action='store_true');args=parser.parse_args();build(args.preview)
