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
    svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="376" viewBox="0 0 1024 376" role="img" aria-labelledby="activity">
<title id="activity">{total} GitHub contributions over {active} days in the year to {date}. Most in one day, {peak}.</title>
<style>
text{{font-family:Arial,Helvetica,sans-serif;fill:#d7cabc;font-size:23px}}
.n{{font-family:Georgia,serif;font-size:59px;fill:#fff0de;font-weight:700;letter-spacing:-1px}}
@keyframes wave{{0%,74%,100%{{opacity:0}}85%{{opacity:.47}}}}
@media(prefers-reduced-motion:no-preference){{.wave{{animation:wave 8s ease-in-out infinite}}}}
</style>
<rect width="1024" height="376" rx="0" fill="#100e0f"/>
<path d="M28 130H996" stroke="#673333"/>
<g>"""]
    for x, value, name in [(173, total, 'Contributions'), (512, active, 'Active days'), (851, peak, 'Best day')]:
        svg.append(f'<g text-anchor="middle"><text x="{x}" y="70" class="n">{value}</text><text x="{x}" y="107" style="font-size:28px">{name}</text></g>')
    colors = ['#2b2223','#8e292d','#c03331','#f85645','#ffad81']
    prev = -4
    for day, n in sorted(counts.items()):
        col, row = divmod((day-start).days,7)
        x,y = round(35 + col*step,1),190 + row*17.5
        if day.day == 1 and col <= weeks-2 and col-prev >= 3:
            svg.append(f'<text x="{x}" y="167">{day:%b}</text>')
            prev = col
        level = 0 if not n else 1 if n == 1 else 2 if n <= 3 else 3 if n <= 6 else 4
        box = f'x="{x}" y="{y}" width="14.7" height="14.7" rx="1.2"'
        svg.append(f'<rect {box} fill="{colors[level]}"/>')
        if n:
            svg.append(f'<rect {box} opacity="0" fill="#ffdbce" class="wave" style="animation-delay:{col*.09-7:.2f}s"/>')
    svg.append(f'<text x="35" y="351">Past year · {date} UTC</text>')
    svg.append('<text x="759" y="351">Less</text><text x="931" y="351">More</text>')
    for i, c in enumerate(colors):
        svg.append(f'<rect x="{820+i*21}" y="334" width="15" height="15" rx="3" fill="{c}"/>')
    return '\n'.join(svg+['</g></svg>',''])

def phone(calendar):
    """Stack two sets of weeks so each day is legible on a small display."""
    days = {dt.date.fromisoformat(d['date']): int(d['contributionCount'])
            for w in calendar['weeks'] for d in w['contributionDays']}
    first, last = min(days), max(days)
    start = first - dt.timedelta(days=(first.weekday()+1)%7)
    total, active, peak = sum(days.values()), sum(n > 0 for n in days.values()), max(days.values())
    colors = ['#2b2223','#8e292d','#c03331','#f85645','#ffad81']
    svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="600" height="616" viewBox="0 0 600 616" role="img" aria-labelledby="activity">
<title id="activity">{total} public contributions on {active} days through {last}. Best day, {peak}.</title>
<style>
text{{font-family:Arial,Helvetica,sans-serif;font-size:22px;fill:#d7cabc}}
.count{{font:bold 48px Georgia,serif;fill:#fff0de}}
@keyframes sweep{{0%,72%,100%{{opacity:0}}84%{{opacity:.4}}}}
@media(prefers-reduced-motion:no-preference){{.lit{{animation:sweep 8s ease-in-out infinite}}}}
</style><rect width="600" height="616" fill="#100e0f"/>
<path d="M23 113H577M23 340H577" stroke="#673333"/>"""]
    for x, value, label in [(108,total,'Contributions'),(307,active,'Active days'),(493,peak,'Best day')]:
        svg.append(f'<g text-anchor="middle"><text x="{x}" y="64" class="count">{value}</text><text x="{x}" y="95">{label}</text></g>')
    prev = [-4,-4]
    for day,n in sorted(days.items()):
        week, row = divmod((day-start).days,7)
        section, col = divmod(week,27)
        x,y=31+20*col,165+section*220
        if day.day == 1 and col <= 25 and col-prev[section] >= 3:
            svg.append(f'<text x="{x}" y="{y-13}">{day:%b}</text>')
            prev[section]=col
        level=0 if not n else 1 if n==1 else 2 if n<=3 else 3 if n<=6 else 4
        square=f'x="{x}" y="{y+row*21}" width="17" height="17" rx="1.5"'
        svg.append(f'<rect {square} fill="{colors[level]}"/>')
        if n:
            svg.append(f'<rect {square} fill="#ffdbce" class="lit" opacity="0" style="animation-delay:{week*.09-7:.2f}s"/>')
    svg.append(f'<text x="30" y="586">Year to {last:%d %b %Y}</text><text x="334" y="586">Less</text><text x="521" y="586">More</text>')
    for i, c in enumerate(colors):
        svg.append(f'<rect x="{394+24*i}" y="569" width="17" height="17" rx="1" fill="{c}"/>')
    return '\n'.join(svg+['</svg>',''])

if __name__ == '__main__':
    raw = subprocess.check_output(['gh','api','graphql','-f','query='+QUERY])
    calendar = json.loads(raw)['data']['user']['contributionsCollection']['contributionCalendar']
    Path('calendar.svg').write_text(render(calendar), encoding='utf-8')
    Path('calendar-mobile.svg').write_text(phone(calendar), encoding='utf-8')
