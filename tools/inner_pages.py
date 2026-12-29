"""Shared static layouts for the Globos directory, contact, services and guides."""
from html import escape as esc
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "https://www.globos.world"
SERVICES = {s["slug"]: s for s in json.loads((ROOT / "tools/services.json").read_text())}
HOME = (ROOT / "index.html").read_text()
HEADER = HOME[HOME.index("<header>"):HOME.index("</header>")+9]
FOOTER = HOME[HOME.index("<footer"):HOME.index("</footer>")+9]
PHOTOS = {
    "fb-market-entry": "food-club.jpg",
    "franchise-expansion": "phuc.jpg",
    "direct-store-operations": "dining.jpg",
    "vietnam-fnb-franchise-entry": "food-jingwan.jpg",
    "master-brand-acquisition": "jingwan.jpg",
    "it-systems-development": "dining.jpg",
    "vietnam-sourcing": "food-phuc.jpg",
}


def tr(ko, en):
    return f'<span lang="ko">{ko}</span><span lang="en">{en}</span>'


def layout(lang, path, title, description, body, schema=None, photo="saigon.webp"):
    # Guide and service URLs are localized. Contact and directory switch in place.
    shared = path in ("/contact", "/site-map")
    root = "" if shared else "../../"
    current = DOMAIN + path
    header = HEADER.replace('src="assets/', 'src="/assets/')
    header = header.replace('href="#', f'href="/?lang={lang}#')
    header = header.replace(f'/?lang={lang}#contact', '#form' if path == '/contact' else f'/contact.html?lang={lang}')
    meta = ""
    if not shared:
        for code in ("ko", "en", "x-default"):
            locale = "en" if code == "x-default" else code
            url = path.replace(f"/{lang}/", f"/{locale}/", 1)
            meta += f'  <link rel="alternate" hreflang="{code}" href="{DOMAIN}{url}">\n'
            if code != "x-default":
                href = url if url.endswith("/") else url + ".html"
                header = header.replace(f'href="?lang={code}"', f'href="{href}"')
    footer = FOOTER.replace('href="contact.html"', f'href="/contact.html?lang={lang}"')
    footer = footer.replace('href="site-map.html"', f'href="/site-map.html?lang={lang}"')
    if path == "/contact":
        footer = '<footer><div class="bottom">© Globos Holdings ' + footer.split('© Globos Holdings ')[1]
    if schema:
        meta += f'  <script type="application/ld+json">{schema}</script>\n'
    return f'''<!doctype html>
<html class="scroll-smooth" lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)} | Globos Holdings</title>
  <meta name="description" content="{esc(description)}">
  <link rel="canonical" href="{current}">
  <meta property="og:title" content="{esc(title)} | Globos Holdings">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:url" content="{current}">
  <meta property="og:image" content="{DOMAIN}/assets/group/{photo}">
{meta}  <link rel="icon" href="/favicon.ico">
  <link rel="stylesheet" href="{root}assets/fonts.css">
  <link rel="stylesheet" href="{root}assets/group/home.css">
  <link rel="stylesheet" href="{root}assets/group/inner.css">
  <script defer src="/assets/group/navigation.js"></script>
  <script defer src="/assets/group/inner.js"></script>
</head>
<body id="top" class="inner" data-page="{path.strip('/')}">
{header}
<main>
{body}
</main>
{footer}
</body>
</html>
'''


def hero(lang, photo, label, title, intro):
    action = "상담 문의하기" if lang == "ko" else "Discuss your project"
    return f'''  <section class="feature">
    <div>
      <div class="label">{label}</div>
      <h1>{esc(title)}</h1>
      <p>{esc(intro)}</p>
      <a class="line" href="/contact.html?lang={lang}">{action} <span>→</span></a>
    </div>
    <img src="/assets/group/{photo}" alt="" fetchpriority="high">
  </section>'''


def spread(label, title, content, intro=""):
    return f'''  <section class="spread">
    <div><div class="label">{label}</div><h2>{title}</h2>{intro}</div>
    <div>{content}</div>
  </section>'''


def rows(items):
    return '<ol class="steps">' + ''.join(f'<li>{esc(item)}</li>' for item in items) + '</ol>'


def group(items):
    return '<ul class="routes">' + ''.join(f'<li><a href="{url}">{title}</a></li>' for url, title in items) + '</ul>'


def service_page(service, lang):
    ko = lang == 'ko'
    slug = service['slug']
    t = service[lang]
    path = f'/{lang}/capabilities/{slug}'
    photo = PHOTOS.get(slug, 'saigon.webp')
    schema = json.dumps({
        "@context": "https://schema.org", "@type": "Service", "name": t["title"],
        "provider": {"@type": "Organization", "name": "Globos Holdings", "url": DOMAIN},
        "areaServed": ["Vietnam", "South Korea"], "serviceType": t["eyebrow"],
        "description": t["meta"], "url": DOMAIN + path,
    }, ensure_ascii=False)
    body = hero(lang, photo, "Business services", t['title'], t['lead'])
    body += spread('Services', '지원 범위' if ko else 'What we do', rows(t['scope']), f"<p>{esc(t['proof'])}</p>")
    body += spread('Process', '진행 절차' if ko else 'How we work', rows(t['flow']))
    audience = '이런 분께 권합니다' if ko else 'Who this is for'
    body += spread('Clients', audience, rows(t['bestFor']))
    related = [(f"/{lang}/capabilities/{s}.html", esc(SERVICES[s][lang]['title'])) for s in service['related']]
    body += spread('Explore', '관련 서비스' if ko else 'Related services', group(related))
    return layout(lang, path, t['title'], t['meta'], body, schema, photo)


def render_guide(page, lang, schema, pages):
    ko = lang == 'ko'
    slug = page["slug"]
    photo = PHOTOS.get(slug, 'saigon.webp')
    title = page[lang+'_title']
    body = hero(lang, photo, 'Vietnam guide', title.split(' | ')[0], page[lang+'_intro'])
    body += spread('Approach', '시작 전 검토 사항' if ko else 'Before you start',
                   rows(page['services_'+lang]), '<p>'+esc(page[lang+'_problem'])+'</p>')
    faq = ''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in page['faqs_'+lang])
    body += spread('FAQ', '자주 묻는 질문' if ko else 'Common questions', faq)
    proof = ('글로보스는 2025년 법인을 설립했습니다. 베트남에서 8개 매장과 대만에서 진관을 운영하며 자체 POS와 <abbr title="in-house ERP">Office ERP</abbr>로 매출과 재고를 관리합니다.'
             if ko else 'Incorporated in 2025, Globos operates eight stores in Vietnam and Jingwan in Taiwan. We manage sales and inventory with our POS and Office ERP, our in-house ERP system.')
    body += spread('Globos Holdings', '현지 운영 경험' if ko else 'Our experience',
                   '<p>'+proof+'</p>'+f'<a class="line" href="/?lang={lang}#proof">'+('성장 계획' if ko else 'Growth plans')+' →</a>')
    others = [(f"/{lang}/{p['slug']}/", esc(p[lang+'_title'].split(' | ')[0])) for p in pages if p != page]
    body += spread('Explore', '다른 진출 가이드' if ko else 'More guides', group(others))
    return layout(lang, f'/{lang}/{slug}/', title, page[lang+'_description'], body, schema, photo)


def directory(pages):
    body = f'<div class="page-title"><div class="label">Globos Holdings</div><h1>{tr("사이트맵","Site map")}</h1></div>'
    about = [('about','회사소개','About'), ('brands','브랜드','Brands'), ('local-partner','로컬 파트너십 안내','Local partnerships'),
             ('business','제공가능 비즈니스 영역','Business areas'), ('proof','운영 실적 및 성장 계획','Operations and growth'),
             ('leadership','경영진','Leadership')]
    body += spread('Group', tr("그룹 소개","Our group"), group([(f'/?lang=ko#{anchor}',tr(k,e)) for anchor,k,e in about]+[('/contact.html?lang=ko',tr('사업 문의','Contact'))]))
    services = [(f"/{lang}/capabilities/{slug}.html", esc(t[lang]['title'])) for lang in ('ko','en') for slug,t in SERVICES.items()]
    guides = [(f"/{lang}/{p['slug']}/",esc(p[lang+'_title'].split(' | ')[0])) for lang in ('ko','en') for p in pages]
    for anchor, label, heading, data in [('directory','Services',tr('서비스','Services'),services), ('entry-problems','Vietnam guides',tr('상황별 바로가기','Market guides'),guides)]:
        lists = ''.join(f'<div lang="{code}">'+group([(u,n) for u,n in data if u.startswith("/"+code+"/")])+'</div>' for code in ('ko','en'))
        body += spread(label, f'<span id="{anchor}">{heading}</span>', lists)
    return layout('ko','/site-map','사이트맵','글로보스의 사업 분야, 브랜드, 베트남 진출 가이드와 문의처를 찾아보세요.',body)


def build_inner_pages(pages):
    for lang in ("ko", "en"):
        folder = ROOT / lang / "capabilities"
        folder.mkdir(exist_ok=True, parents=True)
        for slug, service in SERVICES.items():
            (folder / (slug+".html")).write_text(service_page(service,lang),encoding='utf-8')
    (ROOT/'site-map.html').write_text(directory(pages),encoding='utf-8')
    content = (ROOT/'tools/contact.template.html').read_text(encoding='utf-8')
    (ROOT/'contact.html').write_text(layout('ko','/contact','사업 문의','글로보스 사업 제휴, 브랜드 입점, 유통 및 매장 운영 문의. Contact Globos Holdings for business partnerships.',content),encoding='utf-8')
