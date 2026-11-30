"""Find the IXL web address of every skill in Sage's lists, for the "Open in IXL" links.

Usage, from this folder (PAGES is a folder of IXL pages saved with curl -L -A "Mozilla/5.0"):
  python3 -I ixl_paths.py PAGES

Pages it reads from PAGES, named after the IXL path with / turned into _ :
  math_grade-4.html, ela_grade-4.html, science_grade-4.html, social-studies_grade-4.html,
  math_skill-plans_arizona-mathematics-standards-grade-4.html,
  ela_skill-plans_arizona-english-language-arts-standards-grade-4.html,
  science_skill-plans_arizona-science-standards-grade-4.html

Writes ../data/ixl_paths.json: {"<code or social studies slug>": "/math/grade-4/<skill>", ...}.
build2.py adds the path to each lesson row. Codes it cannot find are listed and get no link.
"""
import html, json, os, re, sys

PAGES = sys.argv[1]
DATA = '../data/'
paths = {}


def read(fn):
    return open(os.path.join(PAGES, fn), encoding='utf-8').read()


def from_plan(fn):
    s = read(fn); k = 'window.__SKILL_PLAN_REACT_CONFIG__ = '
    cfg = json.JSONDecoder().raw_decode(s[s.index(k) + len(k):])[0]
    def walk(sec):
        for x in sec.get('skills', []):
            paths.setdefault(x['permacode'], x['url'])
        for c in sec.get('childSections', []): walk(c)
    for sec in cfg['sections']: walk(sec)


def from_grade(fn, slug_key=False):
    s = read(fn)
    for a in re.finditer(r'<a\s+href="([^"]+)"\s+class="skill-tree-skill-link"(.*?)>', s, re.S):
        href, attrs = a.groups()
        path = '/' + html.unescape(href).split('ixl.com/', 1)[-1].lstrip('/').split('?')[0].rstrip('/')
        pc = re.search(r'data-permacode="([^"]*)"', attrs)
        key = path.split('/')[-1] if slug_key or not pc else pc.group(1)
        paths.setdefault(key, path)


# Grade pages first (their addresses are the grade-4 ones), then the Arizona plans fill any gaps.
for fn in ('math_grade-4.html', 'ela_grade-4.html', 'science_grade-4.html'):
    from_grade(fn)
from_grade('social-studies_grade-4.html', slug_key=True)
for fn in ('math_skill-plans_arizona-mathematics-standards-grade-4.html',
           'ela_skill-plans_arizona-english-language-arts-standards-grade-4.html',
           'science_skill-plans_arizona-science-standards-grade-4.html'):
    from_plan(fn)

# Every code the plan can use: lessons.json (math, ELA), sci_raw.txt, ss_raw.txt.
need = {r['code'] for r in json.load(open(DATA + 'lessons.json'))}
for fn in ('sci_raw.txt', 'ss_raw.txt'):
    for ln in open(DATA + fn):
        if ln.strip() and not ln.startswith('## '): need.add(ln.split('|', 1)[0])
out = {c: paths[c] for c in sorted(need) if c in paths}
missing = sorted(need - set(out))
json.dump(out, open(DATA + 'ixl_paths.json', 'w'), indent=0, sort_keys=True)
print(f'{len(out)} of {len(need)} skills have an IXL address; missing: {missing}')
