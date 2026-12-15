"""Render approved Juju Radar directions and dated editorial updates, offline."""

from calendar import monthrange
from collections import defaultdict
from copy import deepcopy
from datetime import date, timedelta
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

SITE = Path(__file__).resolve().parents[1]
ROOT = "/juju-radar/trends/"
DAY = timedelta(days=1)
CITE = re.compile(r"\[(\d{4}-\d\d-\d\d-\d+)\|([^][\n|]{1,60})\]")
OTHER = "other"


def require(ok, message):
    if not ok:
        raise ValueError("Trends: " + message)


def read(name):
    return json.loads((SITE / name).read_text())


def daily(catalog):
    entries = sorted(
        (
            e
            for e in catalog["entries"]
            if e["type"] == "news" and e.get("kind") == "daily"
        ),
        key=lambda e: e["id"],
    )
    for e in entries:
        require(
            re.fullmatch(r"\d{4}-\d\d-\d\d-\d+", e["id"])
            and e["date"] == e["id"][:10]
            and e["path"] == "/juju-radar/notes/" + e["id"] + "/",
            "invalid note",
        )
    require(len({e["id"] for e in entries}) == len(entries), "duplicate note")
    return {e["id"]: e for e in entries}


def fingerprint(entries):
    rows = [
        [e["id"], e.get("source_id"), e["url"], e["title"], e["backfill"]]
        for e in entries
    ]
    return sha256(json.dumps(sorted(rows), ensure_ascii=False).encode()).hexdigest()


def canonical(e):
    u = urlsplit(e["url"] or "")
    if not u.netloc or not u.path.strip("/"):
        return e["id"]
    return u.netloc.lower() + u.path.rstrip("/") + "?" + u.query


def periods(first, last):
    while first <= last:
        d = date.fromisoformat(first)
        end = d.replace(day=15 if d.day <= 15 else monthrange(d.year, d.month)[1])
        yield first, min(end.isoformat(), last), end.isoformat() <= last
        first = (end + DAY).isoformat()


def plain(s, size=260):
    require(
        isinstance(s, str)
        and 1 <= len(s.strip()) <= size
        and not re.search(r"[<>\r\n]|https?://|file://|/Users/|/home/", s),
        "invalid editorial text",
    )
    return s


def check_stage(phase, members):
    require(set(phase) == {"heading", "analysis", "through"}, "unknown stage field")
    plain(phase["heading"], 65)
    text = plain(phase["analysis"], 460)
    ids = [i for i, _ in CITE.findall(text)]
    require(
        bool(ids) and ids == sorted(set(ids)) and set(ids) <= members,
        "check citations in " + phase["heading"],
    )
    require(not re.search(r"[\[\]]", CITE.sub("", text)), "invalid citation syntax")
    return ids


def build_model(catalog, baseline=None, updates=None, preview=False):
    baseline = read("trends.json") if baseline is None else baseline
    updates = read("trend-updates.json") if updates is None else updates
    docs = daily(catalog)
    cutoff = baseline["through"]
    frozen = [e for e in docs.values() if e["date"] <= cutoff]
    require(
        set(baseline) == {"through", "topics", "merged", "supplements", "fingerprint"}
        and fingerprint(frozen) == baseline["fingerprint"],
        "baseline note identities changed",
    )
    topics = {t["slug"]: deepcopy(t) for t in baseline["topics"]}
    require(
        len(topics) == len(baseline["topics"]) == 16,
        "expected 16 established directions",
    )
    names = set()
    excluded = set(baseline["supplements"]) | set(baseline["merged"])
    frozen_ids = {e["id"] for e in frozen}
    require(
        excluded <= frozen_ids
        and set(baseline["merged"].values()) <= frozen_ids - excluded,
        "unexpected exclusion",
    )
    assigned = {i: OTHER for i in frozen_ids - excluded}
    first = frozen[0]["date"]
    for slug, t in topics.items():
        require(
            set(t) == {"slug", "name", "title", "summary", "members", "stages"}
            and re.fullmatch(r"[a-z][a-z-]+", slug)
            and t["name"] not in names,
            "invalid direction",
        )
        names.add(plain(t["name"], 28))
        plain(t["title"], 80)
        plain(t["summary"])
        for i in t["members"]:
            require(assigned.get(i) == OTHER, "unknown or duplicate baseline note " + i)
            assigned[i] = slug
        start = first
        for phase in t["stages"]:
            end = phase["through"]
            require(start <= end <= cutoff, "nonconsecutive baseline")
            check_stage(
                phase, {i for i in t["members"] if start <= docs[i]["date"] <= end}
            )
            start = (date.fromisoformat(end) + DAY).isoformat()
        require(t["stages"][-1]["through"] == cutoff, "incomplete baseline")
    by_day = defaultdict(list)
    seen = {}
    for e in docs.values():
        if e["date"] > cutoff:
            by_day[e["date"]].append(e)
        else:
            seen.setdefault(canonical(e), e["id"])
    require(
        isinstance(updates, dict) and set(updates) <= set(by_day), "unknown update date"
    )
    pending = []
    latest = cutoff
    for day, entries in sorted(by_day.items()):
        if day not in updates:
            pending.append(day)
            continue
        require(not pending, "process earlier dates before " + day)
        item = updates[day]
        require(
            set(item) == {"assign", "changes", "fingerprint"}
            and fingerprint(entries) == item["fingerprint"],
            "check note identities on " + day,
        )
        decisions = item["assign"]
        require(
            set(decisions) == {e["id"] for e in entries},
            "incomplete daily assignments " + day,
        )
        touched = defaultdict(set)
        for e in entries:
            i = e["id"]
            target = decisions[i]
            key = canonical(e)
            if e["backfill"]:
                require(target == "supplement", "mark supplement " + i)
            elif target.startswith("same:"):
                original = target[5:]
                require(original in assigned and original < i, "invalid duplicate " + i)
            else:
                require(
                    key not in seen or seen[key] not in assigned, "duplicate URL " + i
                )
                require(target in topics or target == OTHER, "unknown topic " + target)
                assigned[i] = target
                if target != OTHER:
                    touched[target].add(i)
                    topics[target]["members"].append(i)
            if i in assigned or target.startswith("same:"):
                seen[key] = i if i in assigned else target[5:]
        changes = item["changes"]
        require(set(changes) == set(touched), "review every affected direction " + day)
        for slug, change in changes.items():
            t = topics[slug]
            if (
                change is None
            ):  # A routine addition can leave the interpretation unchanged.
                continue
            require(
                set(change) == {"mode", "heading", "analysis", "title", "summary"}
                and change["mode"] in ("continue", "turn"),
                "invalid update " + day,
            )
            phases = t["stages"]
            if change["mode"] == "continue" and phases[-1]["through"] > cutoff:
                phases.pop()  # Only the most recent, post-baseline chapter is editable.
            last = phases[-1]["through"]
            section = {k: change[k] for k in ("heading", "analysis")}
            section["through"] = day
            ids = check_stage(
                section, {i for i in t["members"] if last < docs[i]["date"] <= day}
            )
            require(touched[slug].intersection(ids), "new evidence required " + slug)
            phases.append(section)
            t["title"] = plain(change["title"], 80)
            t["summary"] = plain(change["summary"])
        latest = day
    spans = list(periods(first, latest))
    bins = [[] for _ in spans]
    for i in sorted(assigned):
        j = next(j for j, (a, b, _) in enumerate(spans) if a <= docs[i]["date"] <= b)
        bins[j].append(i)
    totals = list(map(len, bins))
    completed = len(spans) - int(not spans[-1][2])
    for slug, t in topics.items():
        cells = [[i for i in group if assigned[i] == slug] for group in bins]

        def pct(a, b):
            n = sum(totals[a:b])
            return sum(len(cell) for cell in cells[a:b]) * 100 / n if n else None

        before = pct(completed - 4, completed - 2)
        after = pct(completed - 2, completed)
        t.update(
            cells=cells,
            values=[pct(j, j + 1) for j in range(len(bins))],
            mean=pct(0, len(bins)),
            delta=None if None in (before, after) else after - before,
        )
    ordered = sorted(
        topics.values(), key=lambda t: (t["delta"] is None, -(t["delta"] or 0))
    )
    return dict(
        topics=ordered,
        spans=spans,
        totals=totals,
        assigned=assigned,
        docs=docs,
        pending=pending,
        complete=completed,
        latest=latest,
        first=first,
    )


def label(span, year=False):
    d = date.fromisoformat(span[0])
    return (
        (f"{d.year}年" if year else "")
        + f"{d.month}月"
        + ("上" if d.day <= 15 else "下")
    )


def compact(day):
    return day[5:].replace("-", "/")


def day_range(a, b):
    if a[:4] != b[:4]:
        return a.replace("-", "/") + "–" + b.replace("-", "/")
    return compact(a) if a == b else compact(a) + "–" + compact(b)


def link(e, name):
    return (
        f'<a href="{e["path"]}" class="tr-source"><time datetime="{e["date"]}">'
        f"{compact(e['date'])}</time>{escape(name)}</a>"
    )


def cited(text, docs):
    parts = []
    last = 0
    for match in CITE.finditer(text):
        parts.extend(
            (escape(text[last : match.start()]), link(docs[match[1]], match[2]))
        )
        last = match.end()
    return "".join(parts) + escape(text[last:])


def num(n):
    return "—" if n is None else f"{n:.1f}"


def delta(n):
    if n is None:
        return "—"
    if abs(n) < 0.05:
        return "0.0"
    return ("+" if n > 0 else "−") + num(abs(n))


def shade(v, mean):
    if v is None:
        return "empty"
    diff = v - mean
    return str((1 if diff >= 0 else -1) * sum(abs(diff) >= k for k in (1, 3, 6)))


def overview(m):
    spans = m["spans"]
    n = m["complete"]
    before = day_range(spans[n - 4][0], spans[n - 3][1])
    after = day_range(spans[n - 2][0], spans[n - 1][1])
    legend = "".join(f'<i data-heat="{j}"></i>' for j in range(-3, 4))
    top = (
        f'<div class="tr-head"><h1>哪些方向正在升温？</h1>'
        f'<div class="tr-key">低于均值 {legend} 高于均值</div></div>'
        f'<p class="tr-lead">16 个方向 · {m["first"].replace("-", ".")} — {m["latest"].replace("-", ".")}　'
        "数字是每半月的站内事件占比（%），颜色与各方向的全期占比比较。点格子查看对应阶段。</p>"
    )
    partial = "" if spans[-1][2] else " * 本期尚未结束，暂不计入近期变化。"
    years = spans[0][0][:4] != spans[-1][0][:4]
    months = []
    for a, b, done in spans:
        d = date.fromisoformat(a)
        year = (
            f"<small>{d.year}</small>"
            if years and (a == spans[0][0] or (d.month == 1 and d.day == 1))
            else ""
        )
        months.append(
            f'<th scope="col">{year}{d.month}月<span>{"上" if d.day <= 15 else "下"}{"" if done else "*"}</span></th>'
        )
    rows = []
    for t in m["topics"]:
        name = escape(t["name"])
        target = ROOT + t["slug"] + "/"
        cells = []
        for j, (a, b, _) in enumerate(spans):
            v = t["values"][j]
            short = "—" if v is None else f"{v:.0f}"
            text = f"{name}，{a} 至 {b}，{len(t['cells'][j])} 件，" + (
                "无样本" if v is None else f"占 {num(v)}%"
            )
            cells.append(
                f'<td><a class="tr-cell" data-heat="{shade(v, t["mean"])}" href="{target}?period={a}" aria-label="{text}">'
                f'<span class="tr-long">{num(v)}</span><span class="tr-short">{short}</span></a></td>'
            )
        change = delta(t["delta"])
        sign = (
            "up"
            if change.startswith("+")
            else "down"
            if change.startswith("−")
            else "flat"
        )
        rows.append(
            f'<tr><th scope="row"><a href="{target}">{name}</a></th>{"".join(cells)}'
            f'<td><a href="{target}" class="tr-change {sign}" aria-label="{name}近期变化 {change} 个百分点">{change}</a></td></tr>'
        )
    count = len(m["assigned"])
    other = sum(s == OTHER for s in m["assigned"].values())
    return (
        f'<main class="trends tr-map">{top}<div class="tr-scroll" data-heatmap>'
        f'<table aria-label="16 个方向的半月事件占比" style="--periods:{len(spans)}"><thead><tr><th scope="col">方向</th>'
        f'{"".join(months)}<th scope="col">近期<span>变化</span></th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
        f'<p class="tr-foot">近期变化为 {after} 相比 {before} 的占比变化，单位为百分点。{partial}</p>'
        "<details><summary>数据和方向是怎么来的？</summary>"
        f"<p>仅统计每日精选新闻，按首次收录时间去重并排除补看。{count} 件中，{count - other} 件归入 16 个方向，另外 {other} 件只计入分母。"
        "上半月截至 15 日，首期从 9 月 5 日开始。没有样本的时段显示为「—」。</p>"
        "<p>初始方向来自对 468 条新闻的 27 次语义聚类。后续由 AI 辅助编辑根据事件主题、解决的问题和历史案例归类。"
        "方向名保持稳定，新事件可以补充既有判断，也可以开启新阶段。点击带日期的文字可查阅站内原文。</p>"
        "<p>颜色从蓝到橙，对应低于到高于该方向全期占比，相差 1、3、6 个百分点时加深一档。"
        "数值经四舍五入，变化按原始比例计算。收录占比反映本站选题，不能单独说明行业规模或因果关系。</p></details></main>"
    )


def detail(m, t):
    docs = m["docs"]
    spans = m["spans"]
    start = m["first"]
    stages = []
    stats = defaultdict(int)
    for i in m["assigned"]:
        stats[docs[i]["date"]] += 1

    def stage(a, b, heading, text):
        total = sum(v for d, v in stats.items() if a <= d <= b)
        count = sum(a <= i[:10] <= b for i in t["members"])
        share = f" · {100 * count / total:.1f}%" if total else ""
        stamp = (
            f"{a[:4]}年 "
            if spans[0][0][:4] != spans[-1][0][:4] and a[:4] == b[:4]
            else ""
        )
        return (
            f'<li class="tr-stage" data-start="{a}" data-end="{b}">'
            f'<div class="tr-when"><strong>{stamp}{day_range(a, b)}</strong><small>{count} 件{share}</small></div>'
            f"<div><h2>{escape(heading)}</h2><p>{text}</p></div></li>"
        )

    for phase in t["stages"]:
        end = phase["through"]
        stages.append(
            stage(start, end, phase["heading"], cited(phase["analysis"], docs))
        )
        start = (date.fromisoformat(end) + DAY).isoformat()
    revised = t["stages"][-1]["through"]
    if start <= m["latest"] and any(i[:10] >= start for i in t["members"]):
        stages.append(
            stage(
                start,
                m["latest"],
                "延续观察",
                "有新的相关收录，现有材料尚不足以改变上一阶段的判断。",
            )
        )
    values = t["values"]
    peak = max(v for v in values if v is not None)
    selected = (
        max(j for j, v in enumerate(values) if v == peak and spans[j][2])
        if any(v == peak and spans[j][2] for j, v in enumerate(values))
        else values.index(peak)
    )
    last_coord = None
    coords = []
    picks = []
    lists = []
    for j, (a, b, done) in enumerate(spans):
        v = values[j]
        previous = values[j - 1] if j else None
        ids = t["cells"][j]
        when = label(
            spans[j],
            spans[0][0][:4] != spans[-1][0][:4] and (j == 0 or a[5:] == "01-01"),
        )
        stat = f"{day_range(a, b)}　{len(ids)} / {m['totals'][j]} 件"
        if not done:
            stat += " · 本期进行中"
        elif v is not None and previous is not None:
            stat += "　较前期 " + delta(v - previous) + " 个百分点"
        y = 52 * (1 - v / peak) if v is not None else 52
        coord = f"{50 + 100 * j},{y:.3f}"
        if j and previous is not None and v is not None:
            coords.append(
                f'<polyline points="{last_coord} {coord}" vector-effect="non-scaling-stroke"/>'
            )
        last_coord = coord
        picks.append(
            f'<a class="tr-pick" href="?period={a}" data-start="{a}" data-end="{b}" data-stat="{stat}"'
            f' style="--y:{y:.3f}px" aria-label="{stat}，占比 {num(v)}">'
            f"<strong>{num(v)}</strong>"
            + ("<i></i>" if v is not None else "")
            + f"<span>{when}{'' if done else '*'}</span></a>"
        )
        links = "".join(
            link(docs[i], re.sub(r"^\d+\s*/\s*", "", docs[i]["title"])) for i in ids
        )
        lists.append(
            f'<details data-period="{a}"><summary>{day_range(a, b)} · {len(ids)} 件收录</summary>'
            f"{links or '<p>这段时间没有相关收录。</p>'}</details>"
        )
    options = "".join(
        f'<option value="{ROOT}{x["slug"]}/"'
        + (" selected" if t is x else "")
        + f">{escape(x['name'])}</option>"
        for x in m["topics"]
    )
    return (
        f'<main class="trends tr-detail"><div class="tr-actions"><a href="{ROOT}">← 方向热力图</a>'
        f'<label hidden>切换方向<select aria-label="切换方向">{options}</select></label></div>'
        f'<p class="tr-eyebrow">{escape(t["name"])}　·　{len(t["members"])} 件收录　·　研判至 {revised.replace("-", ".")}</p>'
        f'<h1>{escape(t["title"])}</h1><p class="tr-intro">{escape(t["summary"])}</p>'
        '<div class="tr-axis"><span>每半月站内事件占比 (%)</span><span aria-live="polite" id="tr-stat"></span></div>'
        f'<div class="tr-scroll"><div class="tr-chart" data-selected="{selected}" style="--periods:{len(spans)}">'
        f'<svg viewBox="0 0 {len(spans) * 100} 52" preserveAspectRatio="none" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">{"".join(coords)}</svg>'
        f'{"".join(picks)}</div></div><ol class="tr-phases">{"".join(stages)}</ol>'
        f'<div class="tr-notes">{"".join(lists)}</div><p class="tr-foot">按本站首次收录日期排列。'
        "每个阶段按该时段的全部收录计算占比。解读由 AI 辅助整理，可点击事件名称核对原文。</p></main>"
    )


def render(catalog, preview, out, save, shell):
    m = build_model(catalog, preview=preview)
    if m["pending"]:
        print(
            "待更新趋势研判",
            ", ".join(m["pending"]),
            "请运行 python3 site/scripts/trend_editor.py",
        )
    css = (SITE / "assets/trends.css").read_bytes()
    style = f"assets/trends-{sha256(css).hexdigest()[:10]}.css"
    (out / style).write_bytes(css)
    js = (SITE / "assets/trends.js").read_bytes()
    asset = f"assets/trends-{sha256(js).hexdigest()[:10]}.js"
    (out / asset).write_bytes(js)
    script = f'<script src="/juju-radar/{asset}" defer></script>'

    def page(path, title, body, description):
        if m["pending"]:
            body = body.replace(
                ">",
                '><p class="tr-foot">趋势统计更新至 '
                + m["latest"]
                + "，新一期正在整理中。</p>",
                1,
            )
        html = shell(title, body, path, script=script, description=description)
        save(
            path + "index.html",
            html.replace(
                "</head>", f'<link rel="stylesheet" href="/juju-radar/{style}"></head>'
            ),
        )

    page(
        "trends/",
        "趋势地图",
        overview(m),
        "追踪 16 个 AI 方向的半月收录变化、关键事件与阶段解读。",
    )
    for topic in m["topics"]:
        page(
            "trends/" + topic["slug"] + "/",
            topic["name"] + "的演变",
            detail(m, topic),
            topic["summary"],
        )
