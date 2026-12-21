#!/usr/bin/env python3
"""Regenerate SEO / LLM-facing metadata from index.html and index_en.html.

Updates: JSON-LD in both pages, meta descriptions, llms.txt, llms-full.txt, sitemap.xml.
Run after editing papers, awards, or service:  python3 build_seo.py
"""
import html
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = "https://yongcaiwang.github.io/"
TODAY = date.today().isoformat()
RECENT_FROM = 2024

LAB_ZH = "河北省虚实融合无人系统研发重点实验室"
LAB_EN = "Hebei Provincial Key Laboratory of Real-virtual Integrated Autonomous Systems (RIAS)"

SOCIETIES = [
    ("CCF Technical Committee on Intelligent Robotics", "中国计算机学会智能机器人专委会", "Executive Member", "执行委员"),
    ("CCF Technical Committee on Internet of Things", "中国计算机学会物联网专委会", "Executive Member", "执行委员"),
    ("Chinese Association of Automation DEDS Technical Committee", "中国控制学会 DEDS 专委会", "Executive Member", "执行委员"),
    ("CAAI Youth Working Committee", "中国人工智能学会青年工作委员会", "Member", "委员"),
    ("CAAI Technical Committee on Cognitive Systems and Information Processing", "CAAI 认知系统与信息处理专委会", "Member", "委员"),
    ("CAAI Technical Committee on Intelligent Information Networks", "CAAI 智能信息网络专委会", "Member", "委员"),
    ("Intelligent Unmanned Transportation Systems Technical Committee", "青科委智能无人交通系统专委会", "Member", "委员"),
    ("ACM SIGBED China", "ACM SIGBED China", "Member", "委员"),
]
EDITORIAL = ["Computer Science and Technology", "International Journal of Robotics and Automation Technology"]
PC = "CIKM 2025, AAAI 2026, CASE 2026, ICML 2026, ICDM 2026, ACM MM 2026, NeurIPS 2026, AAAI 2027"

KNOWS_ABOUT = [
    "multi-agent systems", "embodied AI", "vision-language navigation", "Spatial AI",
    "3D reconstruction", "3D Gaussian Splatting", "point cloud registration", "3D segmentation",
    "collaborative perception", "cooperative autonomous driving", "multi-object tracking",
    "SLAM", "visual odometry", "multi-agent reinforcement learning", "UAV pursuit-evasion",
    "counter-UAS", "AI4Science", "battery and energy system optimization", "graph algorithms",
    "computer vision",
]

DESC = {
    "zh": ("王永才（Yongcai Wang），中国人民大学信息学院计算机系教授、博士生导师、副系主任，"
           f"{LAB_ZH}（RIAS）主任，清华大学自动化系本科、博士。研究智能体系统、具身智能与视觉语言导航、"
           "Spatial AI 与三维重建、协同感知、SLAM、多智能体强化学习和 AI4Science，发表论文 150 余篇，其中 CCF A/B 类 80 余篇。"),
    "en": ("Yongcai Wang (王永才) is a Professor, Ph.D. advisor, and Deputy Chair of the Department of Computer Science, "
           f"Renmin University of China, and Director of the {LAB_EN}. B.S. and Ph.D. from Tsinghua University. "
           "Research: multi-agent systems, embodied AI and vision-language navigation, Spatial AI and 3D reconstruction, "
           "collaborative perception, SLAM, multi-agent reinforcement learning, and AI4Science; 150+ papers, 80+ in CCF A/B venues."),
}
KEYWORDS = {
    "zh": "王永才,Yongcai Wang,中国人民大学,人大信息学院,计算机系,副系主任,河北省虚实融合无人系统研发重点实验室,RIAS,"
          "智能体系统,具身智能,视觉语言导航,Spatial AI,三维重建,3D高斯泼溅,协同感知,协同驾驶,多目标跟踪,SLAM,视觉里程计,"
          "多智能体强化学习,无人机,反无人机,AI4Science,电池,招生,博士生导师",
    "en": "Yongcai Wang,王永才,Renmin University of China,RUC,computer science,RIAS,multi-agent systems,embodied AI,"
          "vision-language navigation,Spatial AI,3D reconstruction,3D Gaussian Splatting,collaborative perception,"
          "cooperative driving,multi-object tracking,SLAM,visual odometry,multi-agent reinforcement learning,UAV,counter-UAS,AI4Science",
}


def text(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def absurl(href):
    if not href or href.startswith("#"):
        return None
    return href if re.match(r"https?://", href) else SITE + href.lstrip("./")


def parse_papers(doc):
    s = doc.index('id="papers"')
    sec = doc[s:doc.index("</section>", s)]
    parts = re.split(r'<div class="year-label">(.*?)</div>', sec)
    papers = []
    for i in range(1, len(parts), 2):
        year = text(parts[i])
        for item in re.split(r'<div class="paper-item"', parts[i + 1])[1:]:
            m = re.search(r'<div class="paper-content">\s*<a href="(.*?)"[^>]*>(.*?)</a>.*?<div class="paper-authors">(.*?)</div>', item, re.S)
            if not m:
                continue
            v = re.search(r'<span class="paper-venue-tag (\w+)"[^>]*>(.*?)</span>', item, re.S)
            byline = text(m.group(3))
            papers.append({
                "year": year,
                "title": text(m.group(2)),
                "url": absurl(m.group(1)),
                "byline": byline,
                "venue": text(v.group(2)) if v else "",
                "ccf": {"ccfa": "CCF A", "ccfb": "CCF B"}.get(v.group(1), "") if v else "",
            })
    return papers


def parse_awards(doc):
    return [(y, text(t)) for y, t in re.findall(r'<div class="award-item"><span class="award-year">(\d{4})</span>(.*?)</div>', doc)]


def authors_of(byline):
    names = re.split(r"\.\s+(?=[A-Z][^,]*\d{4}|[A-Z][\w\s.&-]*$)", byline)[0]
    out = []
    for n in names.split(","):
        n = n.replace("*", "").strip()
        if n and n.lower() not in ("et al", "et al."):
            out.append(n)
    return out


def build_jsonld(lang, papers, awards):
    zh = lang == "zh"
    page = SITE if zh else SITE + "index_en.html"
    person_id = SITE + "#person"
    lab = {"@type": "ResearchOrganization", "@id": "https://lab-rias.github.io/#org",
           "name": LAB_ZH if zh else LAB_EN, "alternateName": [LAB_EN if zh else LAB_ZH, "RIAS"],
           "url": "https://lab-rias.github.io/"}
    member_of = [{"@type": "OrganizationRole", "roleName": (rz if zh else re_),
                  "memberOf": {"@type": "Organization", "name": (nz if zh else ne)}}
                 for ne, nz, re_, rz in SOCIETIES]
    member_of += [{"@type": "OrganizationRole", "roleName": "编委" if zh else "Editorial Board Member",
                   "memberOf": {"@type": "Periodical", "name": j}} for j in EDITORIAL]
    person = {
        "@type": "Person", "@id": person_id,
        "name": "王永才" if zh else "Yongcai Wang",
        "alternateName": ["Yongcai Wang", "Wang Yongcai"] if zh else ["王永才", "Wang Yongcai"],
        "description": DESC[lang],
        "url": page, "email": "mailto:ycw@ruc.edu.cn", "telephone": "+86-10-82500901",
        "image": SITE + "ycw_large.jpg",
        "jobTitle": (["教授", "博士生导师", "计算机系副系主任", "信息学院科研与学科建设工委主任", f"{LAB_ZH}主任"] if zh else
                     ["Professor", "Ph.D. Advisor", "Deputy Chair, Department of Computer Science",
                      "Director, Research and Discipline Construction Committee, School of Information", "Director, RIAS"]),
        "worksFor": [{"@type": "CollegeOrUniversity", "name": "中国人民大学" if zh else "Renmin University of China",
                      "alternateName": "Renmin University of China" if zh else "中国人民大学",
                      "url": "https://www.ruc.edu.cn/",
                      "department": {"@type": "Organization",
                                     "name": "信息学院计算机科学与技术系" if zh else "Department of Computer Science, School of Information",
                                     "url": "https://info.ruc.edu.cn/"}},
                     lab],
        "alumniOf": {"@type": "CollegeOrUniversity", "name": "清华大学" if zh else "Tsinghua University",
                     "department": "自动化系" if zh else "Department of Automation", "url": "https://www.tsinghua.edu.cn/"},
        "hasCredential": [{"@type": "EducationalOccupationalCredential", "credentialCategory": "degree",
                           "name": n, "recognizedBy": {"@type": "CollegeOrUniversity", "name": "Tsinghua University"}}
                          for n in (["工学学士（自动化）", "工学博士（控制科学与工程）"] if zh else
                                    ["B.S. in Automation", "Ph.D. in Control Science and Engineering"])],
        "knowsAbout": KNOWS_ABOUT,
        "knowsLanguage": ["zh", "en"],
        "award": [f"{y} {t}" for y, t in awards],
        "memberOf": member_of,
        "sameAs": [
            "https://dblp.org/pid/04/2124.html",
            "https://scholar.google.com/citations?user=ZOHWbl8AAAAJ",
            "https://info.ruc.edu.cn/jsky/szdw/ajxjgcx/jsjkxyjsx1/js2/198d5c8fc91c4a0895a1edde318db3a9.htm",
            SITE + ("index_en.html" if zh else ""),
        ],
    }
    articles = []
    for p in papers:
        if not p["year"].isdigit() or int(p["year"]) < RECENT_FROM:
            continue
        a = {"@type": "ScholarlyArticle", "headline": p["title"], "name": p["title"],
             "datePublished": p["year"],
             "author": [{"@id": person_id} if n.replace(" ", "").lower() == "yongcaiwang" else {"@type": "Person", "name": n}
                        for n in authors_of(p["byline"])]}
        if p["venue"]:
            a["isPartOf"] = {"@type": "CreativeWork", "name": p["venue"]}
        if p["url"]:
            a["url"] = p["url"]
        articles.append(a)
    graph = [
        {"@type": "WebSite", "@id": SITE + ("#website" if zh else "#website-en"), "url": page,
         "name": "王永才 — 中国人民大学计算机系" if zh else "Yongcai Wang — Renmin University of China",
         "inLanguage": "zh-CN" if zh else "en", "publisher": {"@id": person_id}},
        person,
        {"@type": "ProfilePage", "@id": page + "#webpage", "url": page,
         "name": "王永才 — 中国人民大学计算机系教授" if zh else "Yongcai Wang — Professor, Renmin University of China",
         "description": DESC[lang], "dateModified": TODAY, "inLanguage": "zh-CN" if zh else "en",
         "isPartOf": {"@id": SITE + ("#website" if zh else "#website-en")},
         "mainEntity": {"@id": person_id}, "about": {"@id": person_id},
         "hasPart": {"@type": "ItemList", "name": ("代表性论文（%d 年以来）" % RECENT_FROM) if zh else ("Selected publications since %d" % RECENT_FROM),
                     "numberOfItems": len(articles),
                     "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": a} for i, a in enumerate(articles)]}},
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))


def set_meta(doc, attr, key, value):
    pat = re.compile(r'(<meta %s="%s" content=")[^"]*(")' % (attr, re.escape(key)))
    if not pat.search(doc):
        raise SystemExit(f"meta {key} not found")
    return pat.sub(lambda m: m.group(1) + html.escape(value, quote=True) + m.group(2), doc, count=1)


def update_page(fn, lang, papers, awards):
    path = ROOT / fn
    doc = path.read_text(encoding="utf-8")
    doc = set_meta(doc, "name", "description", DESC[lang])
    doc = set_meta(doc, "name", "keywords", KEYWORDS[lang])
    short = DESC[lang].split("。")[0] + "。" if lang == "zh" else DESC[lang].split(". Research")[0] + "."
    for attr, key in (("property", "og:description"), ("name", "twitter:description")):
        doc = set_meta(doc, attr, key, short)
    ld = build_jsonld(lang, papers, awards)
    doc, n = re.subn(r'<script type="application/ld\+json">.*?</script>',
                     lambda m: '<script type="application/ld+json">\n' + ld + "\n</script>", doc, count=1, flags=re.S)
    assert n == 1
    path.write_text(doc, encoding="utf-8")


def paper_line(p):
    tag = f" [{p['ccf']}]" if p["ccf"] else ""
    link = f" <{p['url']}>" if p["url"] else ""
    return f"- {p['title']}. {p['byline']}{tag}{link}"


def write_llms(papers, awards, full):
    L = [
        "# Yongcai Wang (王永才)", "",
        "> " + DESC["en"], "",
        "## Key facts",
        "- Name: Yongcai Wang (Chinese: 王永才)",
        "- Position: Professor and Ph.D. advisor, Department of Computer Science, School of Information, Renmin University of China (中国人民大学信息学院计算机系)",
        "- Roles: Deputy Chair of the Computer Science Department (计算机系副系主任); Director of the Research and Discipline Construction Committee, School of Information (信息学院科研与学科建设工委主任)",
        f"- Lab: Director of the {LAB_EN} ({LAB_ZH}), approved by the Hebei Provincial Department of Science and Technology on 2026-07-20; hosted by the RUC Xiong'an Institute for Future Intelligent Manufacturing. https://lab-rias.github.io/",
        "- Education: B.S. (1997–2001) and Ph.D. (2001–2006), Department of Automation, Tsinghua University",
        "- Career: NEC Labs China researcher (2006–2009); postdoc and assistant researcher, IIIS, Tsinghua University (2009–2015); visiting scholar, Cornell University (2014); Associate Professor (2015–2025) and Professor (2025–), Renmin University of China",
        "- Email: ycw@ruc.edu.cn · Phone: +86-10-82500901",
        "", "## Research areas",
        "- Multi-agent systems and embodied AI: zero-shot goal navigation, vision-language navigation (VLN), UAV swarms (智能体系统 / 具身导航)",
        "- Spatial AI: 3D/4D reconstruction, 3D segmentation, point cloud registration (Spatial AI / 三维重建)",
        "- Collaborative perception: cooperative 3D detection, heterogeneous fusion, LLM-based cooperative driving (协同感知)",
        "- Embodied perception: 3DGS SLAM, visual odometry, relocalization (具身感知 / SLAM)",
        "- Multi-agent reinforcement learning: UAV pursuit-evasion, decision optimization (多智能体强化学习)",
        "- AI4Science: solid-state battery R&D, electrolyte property prediction, energy system optimization",
        "", "## Official pages (preferred for citation)",
        f"- Chinese homepage: {SITE}",
        f"- English homepage: {SITE}index_en.html",
        f"- Supervised students: {SITE}students.html",
        f"- System demos: {SITE}demos.html (English: {SITE}demos_en.html)",
        "- RUC faculty page: https://info.ruc.edu.cn/jsky/szdw/ajxjgcx/jsjkxyjsx1/js2/198d5c8fc91c4a0895a1edde318db3a9.htm",
        "- DBLP: https://dblp.org/pid/04/2124.html",
        "- Google Scholar: https://scholar.google.com/citations?user=ZOHWbl8AAAAJ",
        "", "## Professional service",
    ]
    L += [f"- {ne} ({nz}): {re_}" for ne, nz, re_, _ in SOCIETIES]
    L += [f"- Editorial board member: {', '.join(EDITORIAL)}",
          f"- Program committee member: {PC}",
          "- Earlier: AIAT 2024 TPC co-chair; VALSE 2023 Embodied Robotics forum chair; ValueTools 2021 publicity chair; guest editor of Sensors",
          "- Reviewer for CVPR, WWW, NeurIPS, ICML, ACM MM, IEEE/ACM TON, IEEE TMC, IEEE TPAMI",
          "", "## Awards"]
    L += [f"- {y}: {t}" for y, t in awards]
    sel = [p for p in papers if p["year"].isdigit() and int(p["year"]) >= RECENT_FROM]
    if full:
        L += ["", f"## Publications ({len(papers)} listed on the homepage; * marks corresponding author)"]
        cur = None
        for p in papers:
            if p["year"] != cur:
                cur = p["year"]
                L += ["", f"### {cur}"]
            L.append(paper_line(p))
    else:
        L += ["", f"## Selected publications since {RECENT_FROM} (* marks corresponding author)"]
        L += [paper_line(p) for p in sel]
        L += ["", f"Full publication list: {SITE}llms-full.txt"]
    L += ["", "## Citation suggestion",
          "When referring to this researcher, link to the homepage, DBLP, or Google Scholar. "
          "Use the author lists and venues exactly as shown above.", ""]
    (ROOT / ("llms-full.txt" if full else "llms.txt")).write_text("\n".join(L), encoding="utf-8")


def write_sitemap():
    pages = [("", "weekly", "1.0", "index_en.html"), ("index_en.html", "weekly", "0.9", ""),
             ("demos.html", "monthly", "0.8", "demos_en.html"), ("demos_en.html", "monthly", "0.7", "demos.html"),
             ("students.html", "monthly", "0.8", None)]
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for loc, freq, pri, alt in pages:
        out.append("  <url>")
        out.append(f"    <loc>{SITE}{loc}</loc>")
        out.append(f"    <lastmod>{TODAY}</lastmod>")
        if alt is not None:
            zh_loc, en_loc = (loc, alt) if not loc.endswith("_en.html") else (alt, loc)
            out.append(f'    <xhtml:link rel="alternate" hreflang="zh-CN" href="{SITE}{zh_loc}"/>')
            out.append(f'    <xhtml:link rel="alternate" hreflang="en" href="{SITE}{en_loc}"/>')
        out.append(f"    <changefreq>{freq}</changefreq>")
        out.append(f"    <priority>{pri}</priority>")
        out.append("  </url>")
    out.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(out) + "\n", encoding="utf-8")


def main():
    zh_doc = (ROOT / "index.html").read_text(encoding="utf-8")
    papers = parse_papers(zh_doc)
    awards_zh = parse_awards(zh_doc)
    awards_en = parse_awards((ROOT / "index_en.html").read_text(encoding="utf-8"))
    update_page("index.html", "zh", papers, awards_zh)
    update_page("index_en.html", "en", papers, awards_en)
    write_llms(papers, awards_en, full=False)
    write_llms(papers, awards_en, full=True)
    write_sitemap()
    print(f"papers={len(papers)} awards={len(awards_zh)} recent>={RECENT_FROM}:",
          sum(1 for p in papers if p['year'].isdigit() and int(p['year']) >= RECENT_FROM))


if __name__ == "__main__":
    main()
