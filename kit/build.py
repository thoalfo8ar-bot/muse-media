# Builds the static, SEO-ready site for مجموعة كربلاء العالمية.
# Edit CONFIG and PROJECTS, then run:  python3 build.py
import json, os, datetime

CONFIG = {
    "site_url": "https://www.example.com",      # ← دومين الشركة
    "name": "مجموعة كربلاء العالمية",
    "name_en": "Karbala International Group",
    "tagline": "للتطوير العقاري",
    "city": "كربلاء",
    "street": "[العنوان التفصيلي]",
    "phone": "[رقم الهاتف]",                    # مثال: +964 7xx xxx xxxx
    "whatsapp": "",                             # رقم دولي بدون + أو أصفار، مثال: 9647xxxxxxxxx
    "hours": "[ساعات الدوام]",
    "facebook": "",
    "instagram": "",
    "founded": "",                              # سنة التأسيس
}

PROJECTS = [
    {
        "slug": "durrat-karbala",
        "name": "مجمع درة كربلاء السكني",
        "status": "منجز",
        "district": "[الحي]",
        "summary": "مجمع سكني متكامل في كربلاء المقدسة من تطوير مجموعة كربلاء العالمية. [وصف قصير: نوع الوحدات وأهم الخدمات]",
        "facts": [("الموقع", "[الحي]، كربلاء"), ("نوع الوحدات", "[شقق / بيوت]"), ("عدد الوحدات", "[العدد]"), ("سنة التسليم", "[السنة]")],
        "body": ["[فقرة عن فكرة المشروع وتصميمه]", "[فقرة عن الخدمات: حدائق، مواقف، أمن، مدارس قريبة...]"],
        "image": "images/durrat.jpg",
        "gallery": ["images/durrat.jpg", "images/durrat.jpg", "images/durrat.jpg"],
    },
    {
        "slug": "jawharat-karbala",
        "name": "مجمع جوهرة كربلاء السكني",
        "status": "منجز",
        "district": "[الحي]",
        "summary": "مجمع سكني في كربلاء المقدسة من تطوير مجموعة كربلاء العالمية. [وصف قصير: نوع الوحدات وأهم الخدمات]",
        "facts": [("الموقع", "[الحي]، كربلاء"), ("نوع الوحدات", "[شقق / بيوت]"), ("عدد الوحدات", "[العدد]"), ("سنة التسليم", "[السنة]")],
        "body": ["[فقرة عن فكرة المشروع وتصميمه]", "[فقرة عن الخدمات]"],
        "image": "images/jawharat.jpg",
        "gallery": ["images/jawharat.jpg", "images/jawharat.jpg", "images/jawharat.jpg"],
    },
]

C = CONFIG
U = C["site_url"].rstrip("/")
TODAY = datetime.date.today().isoformat()
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Readex+Pro:wght@500;600;700&family=IBM+Plex+Sans+Arabic:wght@400;500;600&display=swap" rel="stylesheet">'

def org_ld():
    d = {"@context": "https://schema.org", "@type": "Organization", "@id": U + "/#org",
         "name": C["name"], "alternateName": C["name_en"], "url": U + "/",
         "logo": U + "/images/logo.jpg", "description": f'{C["name"]} شركة تطوير عقاري في {C["city"]}.',
         "address": {"@type": "PostalAddress", "addressLocality": C["city"], "addressCountry": "IQ", "streetAddress": C["street"]},
         "areaServed": C["city"]}
    if C["phone"] and not C["phone"].startswith("["): d["telephone"] = C["phone"]
    if C["founded"]: d["foundingDate"] = C["founded"]
    same = [x for x in (C["facebook"], C["instagram"]) if x]
    if same: d["sameAs"] = same
    return d

def head(title, desc, path, root, image="images/og.jpg", extra_ld=()):
    url = U + path
    lds = [org_ld()] + list(extra_ld)
    ld = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds)
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow">
<meta property="og:type" content="website">
<meta property="og:locale" content="ar_IQ">
<meta property="og:site_name" content="{C["name"]}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{U}/{image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1E3A36">
<link rel="icon" href="{root}images/logo.jpg">
{FONTS}
<link rel="stylesheet" href="{root}css/style.css">
{ld}
</head>
<body>
<a class="skip" href="#main">تخطَّ إلى المحتوى</a>'''

def header(root, current):
    items = [("", "الرئيسية"), ("about.html", "من نحن"), ("projects/", "المشاريع"), ("contact.html", "تواصل معنا")]
    lis = "".join(f'<li><a href="{root}{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a></li>' for h, t in items)
    return f'''<header class="site-header"><div class="wrap">
<a class="brand" href="{root}"><img src="{root}images/logo.jpg" alt="شعار {C["name"]}" width="44" height="44"><span><b>{C["name"]}</b><small>{C["tagline"]}</small></span></a>
<nav aria-label="القائمة الرئيسية"><ul class="nav">{lis}</ul></nav>
<a class="btn" href="{root}contact.html">تواصل معنا</a>
</div></header>
<main id="main">'''

def footer(root):
    wa = ""
    if C["whatsapp"]:
        wa = f'<a class="wa" href="https://wa.me/{C["whatsapp"]}" aria-label="راسلنا على واتساب" rel="noopener"><svg aria-hidden="true" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#F4EFE6" stroke-width="1.8"><path d="M21 11.5a8.4 8.4 0 0 1-12.5 7.4L3 21l2.1-5.3A8.4 8.4 0 1 1 21 11.5z"/></svg></a>'
    links = " · ".join(f'<a href="{u}" rel="noopener">{n}</a>' for n, u in (("فيسبوك", C["facebook"]), ("انستغرام", C["instagram"])) if u)
    return f'''</main>
<footer><div class="wrap"><span>© {datetime.date.today().year} {C["name"]} {C["tagline"]} — {C["city"]}</span><span>{links}</span></div></footer>
{wa}
</body>
</html>'''

def card(p, root):
    return f'''<article class="card">
<div class="img"><img src="{root}{p["image"]}" alt="{p["name"]} في {C["city"]}" loading="lazy" width="1600" height="1000"><span class="status">{p["status"]}</span></div>
<div class="body"><h3><a href="{root}projects/{p["slug"]}.html">{p["name"]}</a></h3>
<span class="meta">{p["district"]}، {C["city"]}</span>
<a class="more" href="{root}projects/{p["slug"]}.html">تفاصيل المشروع ←</a></div>
</article>'''

def write(path, html):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "w", encoding="utf-8").write(html)

# ---------- index ----------
cards = "\n".join(card(p, "") for p in PROJECTS)
write("index.html", head(f'{C["name"]} | تطوير عقاري ومجمعات سكنية في {C["city"]}',
      f'{C["name"]} شركة تطوير عقاري في {C["city"]}، من مشاريعها ' + " و".join(p["name"] for p in PROJECTS) + '. تعرّف على مشاريعنا وتواصل معنا.', "/", "")
+ header("", "") + f'''
<section class="hero"><div class="wrap">
<div class="hero-text">
<span class="tag">تطوير عقاري في {C["city"]} المقدسة</span>
<h1>نبني مستقبل {C["city"]}، مشروعاً بعد مشروع</h1>
<p>{C["name"]} شركة تطوير عقاري تصمم وتنفّذ مجمعات سكنية وتجارية بمعايير حديثة في {C["city"]}.</p>
<div class="actions"><a class="btn" href="projects/">تعرّف على مشاريعنا</a><a class="btn btn-ghost" href="contact.html">تواصل معنا</a></div>
</div>
<div class="hero-img"><img src="images/hero.jpg" alt="{PROJECTS[0]["name"]} في {C["city"]}" width="1600" height="1000" fetchpriority="high"></div>
</div></section>

<section class="band about"><div class="wrap">
<h2>ما نبيع جدران فقط، نبني مكان تعيش بيه العوائل لسنين</h2>
<div><p>{C["name"]} شركة تطوير عقاري مقرها {C["city"]}. [نبذة: سنة التأسيس، نوع المشاريع، الرؤية].</p><a href="about.html">اقرأ المزيد عن الشركة ←</a></div>
</div></section>

<section class="section"><div class="wrap">
<div class="section-head"><span class="eyebrow">مشاريعنا</span><h2>مجمعات سكنية في {C["city"]}</h2></div>
<div class="grid">{cards}</div>
</div></section>

<section class="section" style="padding-top:0"><div class="wrap">
<div class="section-head"><span class="eyebrow">قيمنا</span><h2>شنو يميّز طريقة شغلنا</h2></div>
<div class="grid values">
<div class="item"><h3>عقود واضحة</h3><p>[شرح: نوع العقد وسند الملكية وكيف يتم التسجيل]</p></div>
<div class="item"><h3>جودة التنفيذ</h3><p>[المواد والمعايير والمقاولين اللي نعتمد عليهم]</p></div>
<div class="item"><h3>متابعة البناء</h3><p>صور وتحديثات دورية عن مراحل الإنشاء لحد التسليم.</p></div>
<div class="item"><h3>شراكة طويلة</h3><p>[خدمات ما بعد التسليم والصيانة وإدارة المجمعات]</p></div>
</div>
<div class="vision" style="margin-top:48px"><div><h2>رؤيتنا</h2><p>[رؤية الشركة: شنو تريد تضيف لكربلاء خلال السنين الجاية]</p></div><a class="btn" href="contact.html">تواصل معنا</a></div>
</div></section>
''' + footer(""))

# ---------- about ----------
write("about.html", head(f'من نحن | {C["name"]}', f'تعرّف على {C["name"]} {C["tagline"]} في {C["city"]}: قصتنا ورؤيتنا وقيمنا.', "/about.html", "")
+ header("", "about.html") + f'''
<section class="section"><div class="wrap">
<div class="section-head"><span class="eyebrow">من نحن</span><h1>{C["name"]} {C["tagline"]}</h1></div>
<div class="prose">
<p>[قصة الشركة: متى تأسست، ومنو المؤسسين، وشنو أول مشروع]</p>
<p>[شنو تخصص الشركة: سكني، تجاري، بنى تحتية]</p>
<h2>رؤيتنا</h2><p>[الرؤية]</p>
<h2>رسالتنا</h2><p>[الرسالة]</p>
</div>
</div></section>
''' + footer(""))

# ---------- projects list ----------
cards2 = "\n".join(card(p, "../") for p in PROJECTS)
write("projects/index.html", head(f'مشاريعنا | مجمعات سكنية في {C["city"]} | {C["name"]}',
      f'مشاريع {C["name"]} في {C["city"]}: ' + "، ".join(p["name"] for p in PROJECTS) + '.', "/projects/", "../")
+ header("../", "projects/") + f'''
<section class="section"><div class="wrap">
<div class="section-head"><span class="eyebrow">المشاريع</span><h1>مشاريع {C["name"]} في {C["city"]}</h1></div>
<div class="grid">{cards2}</div>
</div></section>
''' + footer("../"))

# ---------- project pages ----------
for p in PROJECTS:
    path = f'/projects/{p["slug"]}.html'
    crumbs_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": U + "/"},
        {"@type": "ListItem", "position": 2, "name": "المشاريع", "item": U + "/projects/"},
        {"@type": "ListItem", "position": 3, "name": p["name"], "item": U + path}]}
    place_ld = {"@context": "https://schema.org", "@type": "ApartmentComplex", "name": p["name"], "url": U + path,
                "image": U + "/" + p["image"], "description": p["summary"],
                "address": {"@type": "PostalAddress", "addressLocality": C["city"], "addressCountry": "IQ"},
                "containedInPlace": {"@type": "City", "name": C["city"]}}
    facts = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in p["facts"])
    body = "".join(f"<p>{x}</p>" for x in p["body"])
    gal = "".join(f'<img src="../{g}" alt="صورة من {p["name"]}" loading="lazy" width="1600" height="1000">' for g in p["gallery"])
    write(f'projects/{p["slug"]}.html', head(f'{p["name"]} | {C["city"]} | {C["name"]}', p["summary"][:155], path, "../", p["image"], (crumbs_ld, place_ld))
    + header("../", "projects/") + f'''
<div class="wrap crumbs"><nav aria-label="مسار التصفح"><ol><li><a href="../">الرئيسية</a></li><li><a href="./">المشاريع</a></li><li aria-current="page">{p["name"]}</li></ol></nav></div>
<section class="project-hero"><div class="wrap">
<span class="tag">{p["status"]}</span>
<h1>{p["name"]}</h1>
<p class="prose">{p["summary"]}</p>
<div class="cover"><img src="../{p["image"]}" alt="{p["name"]} في {C["city"]}" width="1600" height="1000" fetchpriority="high"></div>
</div></section>
<section class="section" style="padding-top:0"><div class="wrap" style="display:flex;flex-direction:column;gap:40px">
<dl class="facts">{facts}</dl>
<div class="prose"><h2>عن المشروع</h2>{body}</div>
<div><h2 style="margin-bottom:18px">صور المشروع</h2><div class="gallery">{gal}</div></div>
<div class="vision"><div><h2>تريد تعرف أكثر عن {p["name"]}؟</h2><p>تواصل ويانا ونرد على كل استفساراتك.</p></div><a class="btn" href="../contact.html">تواصل معنا</a></div>
</div></section>
''' + footer("../"))

# ---------- contact ----------
tel = "" if C["phone"].startswith("[") else f'<a href="tel:{C["phone"].replace(" ", "")}" dir="ltr">{C["phone"]}</a>'
write("contact.html", head(f'تواصل معنا | {C["name"]}', f'تواصل مع {C["name"]} في {C["city"]}: العنوان ورقم الهاتف وساعات الدوام.', "/contact.html", "")
+ header("", "contact.html") + f'''
<section class="band contact"><div class="wrap">
<div class="info"><h1 style="color:var(--sand)">تواصل معنا</h1>
<p>للاستفسارات والشراكات والاستثمار، اترك رسالتك أو زورنا بالمكتب.</p>
<address><span>{C["city"]} المقدسة — {C["street"]}</span><span>{tel or C["phone"]}</span><span>{C["hours"]}</span></address></div>
<form action="#" method="post">
<label>الاسم الكامل<input type="text" name="name" autocomplete="name" required></label>
<label>رقم الهاتف<input type="tel" name="phone" dir="ltr" autocomplete="tel" required></label>
<label>موضوع الرسالة<select name="topic"><option>استفسار عام</option><option>شراكة أو استثمار</option><option>توظيف</option></select></label>
<label>الرسالة<textarea name="message" rows="4"></textarea></label>
<button type="submit">أرسل الرسالة</button>
</form>
</div></section>
''' + footer(""))

# ---------- robots + sitemap ----------
urls = ["/", "/about.html", "/projects/", "/contact.html"] + [f'/projects/{p["slug"]}.html' for p in PROJECTS]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + "\n".join(f"<url><loc>{U}{u}</loc><lastmod>{TODAY}</lastmod></url>" for u in urls) + "\n</urlset>\n")
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {U}/sitemap.xml\n")
print("built", len(urls), "pages")
