"""Render a year of contribution counts. No repository names or events are requested."""
import datetime as dt
import json
import subprocess
from pathlib import Path

QUERY = """query {
  user(login: "priyansh985") {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}"""

def render(calendar):
    counts = {dt.date.fromisoformat(d['date']): int(d['contributionCount'])
              for w in calendar['weeks'] for d in w['contributionDays']}
    total = sum(counts.values())
    first, last = min(counts), max(counts)
    if (total != calendar['totalContributions'] or min(counts.values()) < 0
            or len(counts) != (last - first).days + 1 or not 360 <= len(counts) <= 372):
        raise ValueError("Incomplete public calendar")
    active = sum(n > 0 for n in counts.values())
    peak = max(counts.values())
    start = first - dt.timedelta(days=(first.weekday()+1)%7)
    weeks = (last-start).days//7 + 1
    step = 954 / weeks
    date = last.strftime('%d %b %Y')
    svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="313" viewBox="0 0 1024 313" role="img" aria-labelledby="activity">
<title id="activity">{total} GitHub contributions over {active} days in the year to {date}. Most in one day, {peak}.</title>
<style>
text{{font-family:Arial,Helvetica,sans-serif;fill:#a4b7d2;font-size:17px}}
.n{{font-size:42px;fill:#f3f7ff;font-weight:700;letter-spacing:-1px}}
@keyframes wave{{0%,74%,100%{{opacity:0}}85%{{opacity:.47}}}}
@media(prefers-reduced-motion:no-preference){{.wave{{animation:wave 8s ease-in-out infinite}}}}
</style>
<rect width="1024" height="313" rx="19" fill="#0e1727"/>
<path d="M28 94H996" stroke="#21304a"/>
<g>"""]
    for x, value, name in [(30, total, 'Contributions'), (387, active, 'Active days'), (730, peak, 'Best day')]:
        dx = len(str(value))*24 + 14
        svg.append(f'<text x="{x}" y="64" class="n">{value}</text><text x="{x+dx}" y="62" style="font-size:21px">{name}</text>')
    colors = ['#1f2e43','#156247','#15955e','#36ce7d','#95f8aa']
    prev = -4
    for day, n in sorted(counts.items()):
        col, row = divmod((day-start).days,7)
        x,y = round(35 + col*step,1),148 + row*17.5
        if day.day == 1 and col <= weeks-2 and col-prev >= 3:
            svg.append(f'<text x="{x}" y="128">{day:%b}</text>')
            prev = col
        level = 0 if not n else 1 if n == 1 else 2 if n <= 3 else 3 if n <= 6 else 4
        box = f'x="{x}" y="{y}" width="14.7" height="14.7" rx="3.5"'
        svg.append(f'<rect {box} fill="{colors[level]}"/>')
        if n:
            svg.append(f'<rect {box} opacity="0" fill="#c1ffdc" class="wave" style="animation-delay:{col*.09-7:.2f}s"/>')
    svg.append(f'<text x="35" y="294">Past year · {date} UTC</text>')
    svg.append('<text x="786" y="294">Less</text><text x="944" y="294">More</text>')
    for i, c in enumerate(colors):
        svg.append(f'<rect x="{833+i*21}" y="281" width="15" height="15" rx="3" fill="{c}"/>')
    return '\n'.join(svg+['</g></svg>',''])

if __name__ == '__main__':
    raw = subprocess.check_output(['gh','api','graphql','-f','query='+QUERY])
    calendar = json.loads(raw)['data']['user']['contributionsCollection']['contributionCalendar']
    Path('calendar.svg').write_text(render(calendar), encoding='utf-8')
