import json, os, urllib.request
from collections import Counter
from html import escape
U = os.environ.get("USERNAME", "Ryadlagdim")
H = {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "Accept": "application/vnd.github+json"}
def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H)))
def gql(q):
    r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q}).encode(), H)
    return json.load(urllib.request.urlopen(r))["data"]
user = get(f"https://api.github.com/users/{U}")
repos, page = [], 1
while True:
    chunk = get(f"https://api.github.com/users/{U}/repos?per_page=100&page={page}&type=owner")
    repos += chunk
    if len(chunk) < 100: break
    page += 1
own = [r for r in repos if not r["fork"]]
stars = sum(r["stargazers_count"] for r in own)
c = gql('{user(login:"%s"){contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions contributionCalendar{totalContributions}}}}' % U)["user"]["contributionsCollection"]
langs = Counter()
for r in own:
    try:
        for k, v in get(r["languages_url"]).items(): langs[k] += v
    except Exception: pass
BG, FG, MUTED, ACC = "#0d1117", "#e6edf3", "#8b949e", "#58a6ff"
def card(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Segoe UI,Ubuntu,Helvetica,Arial,sans-serif">'
            f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="8" fill="{BG}" stroke="#30363d"/>'
            f'<text x="24" y="36" font-size="18" font-weight="600" fill="{ACC}">{escape(title)}</text>{body}</svg>')
rows = [("Public repositories", len(own)), ("Stars earned", stars), ("Followers", user["followers"]),
        ("Contributions (last year)", c["contributionCalendar"]["totalContributions"]),
        ("Commits (last year)", c["totalCommitContributions"]), ("Pull requests (last year)", c["totalPullRequestContributions"])]
b = "".join(f'<text x="24" y="{66+i*26}" font-size="14" fill="{MUTED}">{escape(k)}</text><text x="330" y="{66+i*26}" font-size="14" font-weight="600" fill="{FG}" text-anchor="end">{v}</text>' for i, (k, v) in enumerate(rows))
open("cards/stats.svg", "w").write(card(360, 66+len(rows)*26+8, f"{user['name'] or U}'s GitHub Stats", b))
tot = sum(langs.values()) or 1
top = langs.most_common(6)
cols = ["#58a6ff", "#3fb950", "#d29922", "#f85149", "#a371f7", "#db61a2"]
x, bar, leg = 24, "", ""
for i, (k, v) in enumerate(top):
    wd = max(2, 312 * v / tot)
    bar += f'<rect x="{x:.1f}" y="52" width="{wd:.1f}" height="10" fill="{cols[i]}"/>'
    x += wd
    leg += f'<circle cx="{32+(i%2)*160}" cy="{92+(i//2)*24}" r="5" fill="{cols[i]}"/><text x="{44+(i%2)*160}" y="{96+(i//2)*24}" font-size="13" fill="{FG}">{escape(k)} {100*v/tot:.1f}%</text>'
open("cards/languages.svg", "w").write(card(360, 92+((len(top)+1)//2)*24+16, "Top Languages", f'<clipPath id="c"><rect x="24" y="52" width="312" height="10" rx="5"/></clipPath><g clip-path="url(#c)">{bar}</g>{leg}'))
