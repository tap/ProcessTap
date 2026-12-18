#!/usr/bin/env python3
# Copyright 2026 Timothy Place
"""The book's figures, each drawn from the work product it shows.

    tools/check_drawings.py [--root DIR] [--write]

A figure drawn by hand is a second copy of what it shows, and nothing tells its reader when
the first copy changed. So no figure here is drawn by hand. Each is computed from a file the
checks already hold, and written as SVG text under FIGURES:

  chain       one requirement from its need to its tests       the trace (check_trace.py)
  gates       which check reads which work products            the paths at each tool's head
  budgets     the pages the maintainer reads, against budget   check_budgets.py's output
  needs       each need and the requirements that answer it    the needs page, the requirements
  parts       the parts, their files and what each may use     the model
  threads     what passes between the threads, in order        the model's messages
  units       each design's units, their cells and tests       the designs, the trace
  coverage    which test source names which requirement        the trace
  decisions   what each decision changed and accepted          the decisions
  packages    the plan's work packages, in minutes             the plan
  review      a review, from its questions to its page         the briefs, a review's page
  words       what catenae's pilot wrote, and what is read here   OUTSIDE, check_budgets.py
  shares      what three of catenae's totals were made of      OUTSIDE

With `--write` it draws them. Without, it writes nothing and fails when a committed
figure is not what would be drawn today, a drawing is not well-formed XML, a file under
FIGURES is none of these, or no page under PAGES shows one: the requirement gained a test, the model a part, and the picture did
not follow.

The last two show another repository's figures, which no check here can measure. They are
drawn from one small file, OUTSIDE, whose head names the command that prints them, and this
tool fails when a figure in that file is not written, as the file writes it, in the page that
shows the drawing: the file, the drawing and the prose say one thing.

It imports check_trace.py and runs check_budgets.py, so it needs them beside it. The layout is
plain arithmetic: boxes in columns, with no library. A figure shows what its source says and
no more; it does not show that the source is right, which is its own check's work.
"""
import argparse
import html
import importlib
import pathlib
import re
import subprocess
import sys
import tomllib
import xml.dom.minidom

REPO = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check_trace  # noqa: E402

# Yours to change: where the figures go, what they are drawn from, and what the first one follows.
FIGURES = "book/figures"
PAGES = "book/*.md"
MODEL = "example/model/monitor.sysml"
DECISIONS = "example/decisions.md"
PLAN = "example/plan.md"
BRIEFS = "tools/review_briefs.md"
REVIEW = "example/reviews/2026-12-17.md"  # the review the briefs were cut from
OUTSIDE = "book/sources/catenae.toml"  # figures from another repository: see the file's head
CHAIN_OF = "MON-011"
READ = [  # the pages the maintainer reads, as check_budgets.py names them
    ("Requirements", "example/requirements/monitor.sdoc"),
    ("Architecture model", "example/model/monitor.sysml"),
    ("Design of the arithmetic", "example/design/level.md"),
    ("Design of the threads", "example/design/threads.md"),
]
PRODUCTS = {  # a path's name at a tool's head, and the work product it is
    "NEEDS": "Needs", "REQUIREMENTS": "Requirements", "DOCUMENTS": "Requirements", "MODEL": "Model",
    "DESIGNS": "Designs", "OWNED_ROOTS": "Code", "TESTS": "Tests", "BUILD": "Tests",
    "DECISIONS": "Decisions", "PLAN": "Plan", "WORKFLOW": "Workflow", "BASELINES": "Baselines",
}
BANNER = "Copyright 2026 Timothy Place"

INK, SOFT, RULE, SURFACE, WASH = "#191919", "#666666", "#b5b5b5", "#ffffff", "#f1f1f1"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"  # the first categorical slots; a Promise, a Limit


def wide(text: str, size: float = 11) -> float:
    """About how wide a string is drawn, in a sans-serif face."""
    return len(text) * size * 0.56


def wrap(text: str, width: float, size: float = 11) -> list:
    lines, line = [], ""
    for word in text.split():
        if line and wide(line + " " + word, size) > width:
            lines.append(line)
            line = word
        else:
            line = (line + " " + word).strip()
    return lines + [line] if line else lines


class Drawing:
    """SVG text, built a shape at a time. Nothing in it depends on when or where it is run."""

    def __init__(self, width: float, height: float, title: str):
        self.size = (round(width), round(height))
        self.body = [f"<title>{html.escape(title)}</title>",
                     f'<rect width="{self.size[0]}" height="{self.size[1]}" rx="6" fill="{SURFACE}"/>']

    def box(self, x, y, w, h, fill=SURFACE, stroke=RULE, dash=False, thick=1.0):
        extra = ' stroke-dasharray="4 3"' if dash else ""
        self.body.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="4" '
                         f'fill="{fill}" stroke="{stroke}" stroke-width="{thick}"{extra}/>')

    def text(self, x, y, text, size=11, anchor="start", fill=INK, bold=False, mono=False):
        face = ' font-family="ui-monospace, Menlo, Consolas, monospace"' if mono else ""
        weight = ' font-weight="600"' if bold else ""
        self.body.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" '
                         f'fill="{fill}"{weight}{face}>{html.escape(text)}</text>')

    def line(self, x1, y1, x2, y2, arrow=False, dash=False, stroke=SOFT, thick=1.0):
        extra = (' marker-end="url(#head)"' if arrow else "") + (' stroke-dasharray="4 3"' if dash else "")
        self.body.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                         f'stroke="{stroke}" stroke-width="{thick}"{extra}/>')

    def curve(self, x1, y1, x2, y2, arrow=True):
        middle = (x1 + x2) / 2
        self.body.append(f'<path d="M{x1:.1f} {y1:.1f} C{middle:.1f} {y1:.1f} {middle:.1f} {y2:.1f} {x2:.1f} {y2:.1f}" '
                         f'fill="none" stroke="{SOFT}"' + (' marker-end="url(#head)"' if arrow else "") + "/>")

    def dot(self, x, y, r, fill=BLUE, stroke=None):
        ring = f' stroke="{stroke}" stroke-width="1.5"' if stroke else ""
        self.body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}"{ring}/>')

    def card(self, x, y, w, lines, stroke=RULE, fill=SURFACE, size=11, dash=False):
        """A box about lines of text, the first in bold; returns its height."""
        h = 10 + len(lines) * (size + 4)
        self.box(x, y, w, h, fill=fill, stroke=stroke, dash=dash)
        for number, line in enumerate(lines):
            self.text(x + 8, y + size + 5 + number * (size + 4), line, size, bold=number == 0,
                      fill=INK if number == 0 else SOFT)
        return h

    def done(self) -> str:
        w, h = self.size
        return "\n".join([
            f"<!-- {BANNER} -->",
            "<!-- Drawn by tools/check_drawings.py from the work product it shows. Do not edit: draw it again with that tool. -->",
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            'font-family="system-ui, -apple-system, Segoe UI, Helvetica, Arial, sans-serif">',
            f'<defs><marker id="head" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" '
            f'orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{SOFT}"/></marker></defs>',
            *self.body, "</svg>", ""])


def kind_colour(kind: str) -> str:
    return ORANGE if kind == "Limit" else BLUE


def legend(d: Drawing, x: float, y: float):
    for kind in ("Promise", "Limit"):
        d.box(x, y - 9, 12, 12, stroke=kind_colour(kind), thick=2)
        d.text(x + 18, y + 1, kind, fill=SOFT)
        x += 90


# ---- the trace: chain, needs, coverage ----

def chain(root: pathlib.Path) -> str:
    _, wanted, designed, tested = check_trace.check(root)
    uid, given = CHAIN_OF, check_trace.parts(root)
    needs = [(need, said["title"]) for need, said in check_trace.needs(root).items() if uid in said["answers"]]
    units = [unit for unit, said in designed.items() if uid in said["answers"]]
    tests = tested.get(uid, [])
    columns = [
        ("Need", check_trace.NEEDS, [[need] + wrap(title, 112, 10) for need, title in needs]),
        ("Requirement", check_trace.REQUIREMENTS,
         [[uid] + wrap(wanted[uid].get("TITLE", ""), 112, 10) + [wanted[uid].get("KIND", "")]]),
        ("Part", check_trace.MODEL, [[part] for part in sorted(set(given.get(uid, [])))]),
        ("Unit", check_trace.DESIGNS, [[unit, designed[unit]["part"]] for unit in units]),
        ("Test", check_trace.TESTS, [[t.split(": ")[-1], t.split(": ")[0]] if ": " in t else [t] for t in tests]),
    ]
    widths, gap, top = [128, 128, 118, 118, 200], 34, 62
    height = top + max(sum(10 + len(c) * 14 + 12 for c in cards) for _, _, cards in columns) + 8
    d = Drawing(sum(widths) + gap * 4 + 32, height, f"{uid} from its need to its tests")
    x, placed = 16, []
    for (head, source, cards), w in zip(columns, widths):
        d.text(x, 24, head, 12, bold=True)
        d.text(x, 40, pathlib.PurePosixPath(source).name or source, 10, fill=SOFT, mono=True)
        y, here = top, {}
        for lines in cards:
            stroke = kind_colour(wanted[uid].get("KIND", "")) if head == "Requirement" else RULE
            h = d.card(x, y, w, lines, stroke=stroke, size=10)
            here[lines[0] if head != "Test" else ": ".join(reversed(lines))] = (x, y + h / 2, w)
            y += h + 12
        placed.append(here)
        x += w + gap
    joins = [(a, uid) for a in placed[0]] + [(uid, part) for part in placed[2]]
    joins += [(designed[unit]["part"], unit) for unit in units if designed[unit]["part"] in placed[2]]
    for test in placed[4]:
        owners = [unit for unit in units if test in tested.get(unit, [])] or units
        joins += [(unit, test) for unit in owners]
    where = {name: spot for here in placed for name, spot in here.items()}
    for a, b in joins:
        (ax, ay, aw), (bx, by, _) = where[a], where[b]
        d.curve(ax + aw, ay, bx - 2, by)
    return d.done()


def needs(root: pathlib.Path) -> str:
    wanted, said = check_trace.requirements(root), check_trace.needs(root)
    row, left, right, lw, rw = 24, 16, 372, 250, 300
    d = Drawing(right + rw + 16, 44 + len(wanted) * row + 50, "Each need and the requirements that answer it")
    d.text(left, 24, "Need", 12, bold=True)
    d.text(right, 24, "Requirement", 12, bold=True)
    spot = {uid: 44 + number * row for number, uid in enumerate(wanted)}
    for uid, fields in wanted.items():
        d.box(right, spot[uid], rw, row - 6, stroke=kind_colour(fields.get("KIND", "")), thick=1.5)
        d.text(right + 8, spot[uid] + 13, uid, 10, bold=True)
        d.text(right + 62, spot[uid] + 13, fields.get("TITLE", ""), 10, fill=SOFT)
    floor = 0
    for need, fields in sorted(said.items(), key=lambda one: min([spot.get(u, 0) for u in one[1]["answers"]] or [0])):
        mine = [spot[uid] for uid in fields["answers"] if uid in spot]
        if not mine:
            continue
        lines = [need] + wrap(fields["title"], lw - 16, 10)
        h = 10 + len(lines) * 14
        y = max((min(mine) + max(mine) + row - 6) / 2 - h / 2, floor)
        floor = y + h + 8
        d.card(left, y, lw, lines, size=10)
        for target in mine:
            d.curve(left + lw, y + h / 2, right - 2, target + (row - 6) / 2)
    legend(d, right, 44 + len(wanted) * row + 16)
    return d.done()


def coverage(root: pathlib.Path) -> str:
    _, wanted, _, tested = check_trace.check(root)
    files = sorted({test.split(": ")[0] for uid in wanted for test in tested.get(uid, [])})
    left, top, cw, row = 232, 50, 112, 24
    d = Drawing(left + cw * len(files) + 16, top + row * len(wanted) + 40, "Which test source names which requirement")
    for number, name in enumerate(files):
        d.text(left + cw * number + cw / 2, 24, name.removesuffix(".cpp"), 10, anchor="middle", mono=True)
        d.text(left + cw * number + cw / 2, 38, ".cpp", 10, anchor="middle", fill=SOFT, mono=True)
    for number, (uid, fields) in enumerate(wanted.items()):
        y = top + row * number
        d.line(left - 8, y + row / 2, left + cw * len(files) - 8, y + row / 2, stroke=WASH)
        d.box(16, y + 3, 12, row - 9, stroke=kind_colour(fields.get("KIND", "")), thick=2)
        d.text(36, y + 16, uid, 10, bold=True)
        d.text(90, y + 16, fields.get("TITLE", ""), 10, fill=SOFT)
        for column, name in enumerate(files):
            count = sum(1 for test in tested.get(uid, []) if test.split(": ")[0] == name)
            if count:
                d.dot(left + cw * column + cw / 2, y + row / 2, 9)
                d.text(left + cw * column + cw / 2, y + row / 2 + 3.5, str(count), 10, anchor="middle", fill=SURFACE, bold=True)
    legend(d, 16, top + row * len(wanted) + 22)
    d.text(left, top + row * len(wanted) + 23, "A number is how many tests in that source name the requirement.", 10, fill=SOFT)
    return d.done()


def units(root: pathlib.Path) -> str:
    _, _, designed, tested = check_trace.check(root)
    pages = list(dict.fromkeys(said["design"] for said in designed.values()))
    w, gap = 236, 16
    cards = {}
    for unit, said in designed.items():
        text = (root / check_trace.DESIGNS / said["design"]).read_text(encoding="utf-8")
        title = re.search(rf"^#+ (.*?) \({unit}\)", text, re.M)
        cells = sum(1 for names in re.findall(r"^# @design\(([^)]*)\)", text, re.M) if unit in re.split(r",\s*", names))
        named = tested.get(unit, [])
        cards[unit] = ([unit + (" " + title.group(1) if title else ""), "part " + said["part"]]
                       + wrap("answers " + short(said["answers"]), w - 16, 10)
                       + [f"{cells} cell{'s' if cells != 1 else ''} of the model, {len(named)} test{'s' if len(named) != 1 else ''}"])
    most = max(len([u for u in designed.values() if u["design"] == page]) for page in pages)
    tall = max(10 + len(lines) * 14 for lines in cards.values())
    d = Drawing(16 + most * (w + gap) + 16 + 16, 12 + len(pages) * (54 + tall + 26), "Each design's units")
    for number, page in enumerate(pages):
        y = 12 + number * (54 + tall + 26)
        mine = [unit for unit, said in designed.items() if said["design"] == page]
        d.box(16, y, most * (w + gap) + 16, 54 + tall + 14, fill=WASH)
        d.text(30, y + 24, page, 12, bold=True, mono=True)
        d.text(30, y + 42, f"{len(mine)} units", 10, fill=SOFT)
        for column, unit in enumerate(mine):
            d.card(32 + column * (w + gap), y + 54, w, cards[unit], size=10)
    return d.done()


# ---- the tools' own paths: gates ----

def gates(root: pathlib.Path) -> str:
    order = list(dict.fromkeys(PRODUCTS.values()))
    reads, home = {}, {}
    for path in sorted((root / "tools").glob("check_*.py")):
        module = importlib.import_module(path.stem)
        mine = set()
        for name, product in PRODUCTS.items():
            value = getattr(module, name, None)
            if value:
                mine.add(product)
                for one in ([value] if isinstance(value, str) else value):
                    home[one.rstrip("/")] = product
        reads[path.name] = (module, mine)
    for name, (module, mine) in reads.items():  # a list of items names work products by their paths
        for item in getattr(module, "ITEMS", []):
            mine |= {product for prefix, product in home.items()
                     if isinstance(item, str) and (item == prefix or item.startswith(prefix + "/") or prefix.startswith(item + "/"))}
    rows = [(name, mine) for name, (_, mine) in reads.items() if len(mine) > 1]
    left, top, cw, row = 150, 44, 62, 30
    d = Drawing(left + cw * len(order) + 8, top + row * len(rows) + 14, "Which check reads which work products")
    for column, product in enumerate(order):
        x = left + cw * column + cw / 2
        d.text(x, 24, product, 10, anchor="middle", bold=True)
        d.line(x, 34, x, top + row * len(rows), stroke=WASH)
    for number, (name, mine) in enumerate(rows):
        y = top + row * number + row / 2
        d.text(16, y + 4, name, 10, mono=True)
        at = [left + cw * column + cw / 2 for column, product in enumerate(order) if product in mine]
        d.line(min(at), y, max(at), y, stroke=BLUE, thick=2)
        for x in at:
            d.dot(x, y, 6, stroke=SURFACE)
    return d.done()


# ---- the budgets ----

def counted(root: pathlib.Path) -> dict:
    """Each file's words and budget, as check_budgets.py prints them."""
    ran = subprocess.run([sys.executable, str(root / "tools" / "check_budgets.py"), "--root", str(root)],
                         capture_output=True, text=True, check=False).stdout
    return dict((path, (int(now), int(limit))) for path, now, limit in re.findall(r"^(\S+): (\d+) of (\d+) words", ran, re.M))


def budgets(root: pathlib.Path) -> str:
    found = counted(root)
    rows = [(label, path, *found[path]) for label, path in READ if path in found]
    most = max((limit for *_, limit in rows), default=1)
    left, span, row = 190, 420, 40
    d = Drawing(left + span + 150, 20 + row * len(rows) + 30, "The pages the maintainer reads, against their budgets")
    for number, (label, path, now, limit) in enumerate(rows):
        y = 20 + row * number
        d.text(16, y + 13, label, 11, bold=True)
        d.text(16, y + 27, pathlib.PurePosixPath(path).name, 10, fill=SOFT, mono=True)
        d.box(left, y + 6, span * limit / most, 16, fill=WASH, stroke=WASH)
        d.box(left, y + 6, span * now / most, 16, fill=BLUE, stroke=BLUE)
        d.line(left + span * limit / most, y + 1, left + span * limit / most, y + 27, stroke=INK, thick=1.5)
        d.text(left + span * limit / most + 8, y + 18, f"{now:,} of {limit:,} words", 10)
    total = sum(now for _, _, now, _ in rows)
    d.text(left, 20 + row * len(rows) + 16, f"{total:,} words in all. The dark line is the budget.", 10, fill=SOFT)
    return d.done()


# ---- the model: parts, threads ----

def model(root: pathlib.Path) -> dict:
    text = re.sub(r"/\*.*?\*/", "", (root / MODEL).read_text(encoding="utf-8"), flags=re.S)
    defs = {}
    for name, body in re.findall(r"part def (\w+)\s*\{(.*?)\n    \}", text, re.S):
        owned = re.search(r"@Owns\s*\{\s*paths\s*=\s*([^;]*);", body)
        defs[name] = {
            "files": re.findall(r'"([^"]+)"', owned.group(1)) if owned else [],
            "parts": re.findall(r"^\s*part (\w+) : (\w+)", body, re.M),
            "messages": re.findall(r"message (\w+) of (\w+) from (\w+) to (\w+)", body),
            "connects": re.findall(r"connect (\w+)\.(\w+) to (\w+)\.(\w+)", body),
        }
    return {"defs": defs, "uses": re.findall(r"dependency from (\w+) to (\w+);", text),
            "satisfy": re.findall(r"satisfy '([^']+)' by (\w+);", text),
            "top": re.findall(r"^    part (\w+) : (\w+);", text, re.M)}


def short(uids: list) -> str:
    return ", ".join(sorted(uids)) if uids else "no requirement of its own"


def parts(root: pathlib.Path) -> str:
    m = model(root)
    if not m["top"]:
        return Drawing(200, 40, "The model names no top part").done()
    top_name, top = m["top"][0]
    inner = [(name, kind) for name, kind in m["defs"][top]["parts"] if m["defs"].get(kind, {}).get("files")]
    answers = {}
    for uid, by in m["satisfy"]:
        answers.setdefault(by, []).append(uid)
    w, gap = 172, 22
    cards = {}
    for name, kind in inner:
        files = [pathlib.PurePosixPath(f).name for f in m["defs"][kind]["files"]]
        cards[name] = [kind] + files + wrap("answers " + short(answers.get(name, [])), w - 16, 10)
    tall = max(10 + len(lines) * 14 for lines in cards.values())
    width = 32 + len(inner) * w + (len(inner) - 1) * gap + 32
    d = Drawing(width, 150 + tall + 38, "The parts, the files each owns, and what each may use")
    d.box(16, 16, width - 32, 118 + tall, stroke=RULE, fill=WASH)
    files = ", ".join(pathlib.PurePosixPath(f).name for f in m["defs"][top]["files"])
    d.text(30, 38, top, 12, bold=True)
    d.text(30, 54, files, 10, fill=SOFT, mono=True)
    d.text(30, 70, "answers " + short(answers.get(top_name, [])), 10, fill=SOFT)
    y, spot = 118, {}
    for number, (name, kind) in enumerate(inner):
        x = 32 + number * (w + gap)
        spot[name] = x
        d.card(x, y, w, cards[name], size=10)
        if (top, kind) in m["uses"]:
            d.line(x + w / 2, 80, x + w / 2, y - 2, arrow=True)
    d.text(width - 30, 96, "may use", 10, anchor="end", fill=SOFT)
    for a, _, b, _ in m["defs"][top]["connects"]:
        if a in spot and b in spot:
            d.line(spot[a] + w, y + tall / 2, spot[b] - 2, y + tall / 2, arrow=True, stroke=INK, thick=1.5)
    between = {(a, b) for a, b in m["uses"] if a != top}
    note = ("No part inside uses another." if not between else
            "Also: " + ", ".join(f"{a} may use {b}" for a, b in sorted(between)) + ".")
    d.text(16, 150 + tall + 6, "A thin arrow is a dependency the model allows, and so an #include the code may have. " + note, 10, fill=SOFT)
    d.text(16, 150 + tall + 22, "The thick arrow is a connection: one part's output is the next one's input.", 10, fill=SOFT)
    return d.done()


def threads(root: pathlib.Path) -> str:
    m = model(root)
    if not m["top"]:
        return Drawing(200, 40, "The model names no top part").done()
    top = m["defs"][m["top"][0][1]]
    kinds = dict(top["parts"])
    steps = []
    for name, item, source, target in top["messages"]:
        steps.append((source, target, f"{name}: {item}", False))
        steps += [(a, b, f"{pa} to {pb}", True) for a, pa, b, pb in top["connects"] if a == target]
    order = list(dict.fromkeys(who for a, b, _, _ in steps for who in (a, b)))
    cw, top_y, row = 108, 70, 34
    d = Drawing(16 + cw * len(order) + 16, top_y + row * len(steps) + 48, "What passes between the threads, in the model's order")
    x_of = {who: 16 + cw * number + cw / 2 for number, who in enumerate(order)}
    for who in order:
        thread = kinds.get(who) == "Thread"
        d.box(x_of[who] - 48, 16, 96, 36, fill=INK if thread else SURFACE, stroke=INK if thread else RULE)
        d.text(x_of[who], 31, who, 11, anchor="middle", bold=True, fill=SURFACE if thread else INK)
        d.text(x_of[who], 45, "thread" if thread else kinds.get(who, ""), 9, anchor="middle", fill="#d0d0d0" if thread else SOFT)
        d.line(x_of[who], 52, x_of[who], top_y + row * len(steps) + 6, stroke=INK if thread else RULE, dash=not thread)
    for number, (a, b, label, connect) in enumerate(steps):
        y = top_y + row * number + 18
        tip = 2 if x_of[b] > x_of[a] else -2
        d.line(x_of[a], y, x_of[b] - tip, y, arrow=True, dash=connect, stroke=SOFT if connect else INK)
        d.text((x_of[a] + x_of[b]) / 2, y - 5, label, 10, anchor="middle", fill=SOFT if connect else INK)
    d.text(16, top_y + row * len(steps) + 30, "A dark column is a thread, a light one a part. A solid arrow is a message of the model, "
           "the way its payload moves;", 10, fill=SOFT)
    d.text(16, top_y + row * len(steps) + 44, "a dashed arrow is a connection between two parts on one thread.", 10, fill=SOFT)
    return d.done()


# ---- the decisions and the plan ----

def uids_of(text: str) -> list:
    """The requirement UIDs a line names, a range 'A-001 to A-003' counted whole."""
    found = []
    for first, last in re.findall(r"([A-Z]+-\d+) to ([A-Z]+-\d+)", text):
        stem, a, b = first.split("-")[0], int(first.split("-")[1]), int(last.split("-")[1])
        found += [f"{stem}-{n:03d}" for n in range(a, b + 1)]
    return list(dict.fromkeys(found + re.findall(r"\b[A-Z]{2,}-\d{3}\b", text)))


def decisions(root: pathlib.Path) -> str:
    text = (root / DECISIONS).read_text(encoding="utf-8")
    wanted = check_trace.requirements(root)
    entries = []
    for head, body in re.findall(r"^## (\S+)[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S):
        items = dict(re.findall(r"^- (\w+): (.*?)(?=^- \w+:|\Z)", body, re.M | re.S))
        accepts = dict(re.findall(r"([A-Z]{2,}-\d{3})\s+([0-9a-f]{8})", items.get("Accepts", "")))
        entries.append((head, items.get("Date", "").strip(), [u for u in uids_of(items.get("Changed", "")) if u in wanted], accepts))
    left, top, cw, row = 232, 56, 96, 24
    d = Drawing(left + cw * len(entries) + 16, top + row * len(wanted) + 42, "What each decision changed and accepted")
    for column, (head, date, _, _) in enumerate(entries):
        d.text(left + cw * column + cw / 2, 24, head, 11, anchor="middle", bold=True)
        d.text(left + cw * column + cw / 2, 38, date, 9, anchor="middle", fill=SOFT)
    for number, (uid, fields) in enumerate(wanted.items()):
        y = top + row * number
        d.line(left - 8, y + row / 2, left + cw * len(entries) - 8, y + row / 2, stroke=WASH)
        d.box(16, y + 3, 12, row - 9, stroke=kind_colour(fields.get("KIND", "")), thick=2)
        d.text(36, y + 16, uid, 10, bold=True)
        d.text(90, y + 16, fields.get("TITLE", ""), 10, fill=SOFT)
        for column, (_, _, changed, accepts) in enumerate(entries):
            x = left + cw * column + cw / 2
            if uid in accepts:
                d.box(x - 36, y + 3, 72, row - 7, fill=INK, stroke=INK)
                d.text(x, y + 16, accepts[uid], 10, anchor="middle", fill=SURFACE, mono=True)
            elif uid in changed:
                d.dot(x, y + row / 2, 5, fill=SURFACE, stroke=INK)
    y = top + row * len(wanted) + 22
    d.dot(22, y - 3, 5, fill=SURFACE, stroke=INK)
    d.text(36, y, "changed or added, not yet accepted", 10, fill=SOFT)
    d.box(left, y - 12, 72, 16, fill=INK, stroke=INK)
    d.text(left + 36, y, "fingerprint", 10, anchor="middle", fill=SURFACE, mono=True)
    d.text(left + 82, y, "accepted, with the fingerprint of the text accepted", 10, fill=SOFT)
    return d.done()


def packages(root: pathlib.Path) -> str:
    text = (root / PLAN).read_text(encoding="utf-8")
    table = text[text.find("| Work product |"):]
    rows = []
    for line in table.split("\n")[2:]:
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if not line.startswith("|") or len(cells) < 5:
            break
        rows.append((cells[0].replace("`", ""), cells[2], cells[3], len([p for p in cells[4].split(",") if p.strip()])))
    most = max([int(v) for _, e, a, _ in rows for v in (e, a) if v.isdigit()], default=1)
    left, span, row = 250, 380, 26
    d = Drawing(left + span + 190, 16 + row * len(rows) + 34, "The plan's work packages, in the maintainer's minutes")
    for number, (name, estimate, actual, pulls) in enumerate(rows):
        y = 16 + row * number
        d.text(16, y + 15, name, 10, mono=True)
        if actual.isdigit():
            d.box(left, y + 4, max(span * int(actual) / most, 2), 14, fill=BLUE, stroke=BLUE)
            d.text(left + span * int(actual) / most + 8, y + 15, f"{actual} min, {pulls} pull request{'s' if pulls != 1 else ''}", 10)
        elif estimate.isdigit():
            d.box(left, y + 4, max(span * int(estimate) / most, 2), 14, stroke=BLUE, dash=True)
            d.text(left + span * int(estimate) / most + 8, y + 15, f"{estimate} min estimated", 10, fill=SOFT)
    d.text(left, 16 + row * len(rows) + 20, "Filled: the time from each pull request's opening to its merge, summed. Dashed: an estimate.", 10, fill=SOFT)
    return d.done()


# ---- a review, and another repository's figures ----

def review(root: pathlib.Path) -> str:
    briefs = (root / BRIEFS).read_text(encoding="utf-8")
    page = (root / REVIEW).read_text(encoding="utf-8")
    questions = re.findall(r"^\d+\. (.+)$", briefs, re.M)
    commit = (re.findall(r"`([0-9a-f]{7,40})`", page) or ["?"])[0]
    told = re.search(r"(\d+) were confirmed,\s+(\d+) in part,\s+(none|\d+) refuted", page)
    confirmed, part, refuted = (int(told.group(1)), int(told.group(2)), 0 if told.group(3) == "none" else int(told.group(3))) if told else (0, 0, 0)
    found = sorted({int(n) for n in re.findall(r"^\| R(\d+) ", page, re.M)} | {int(n) for a, b in re.findall(r"R(\d+) to R(\d+)", page) for n in (a, b)})
    now, limit = counted(root).get(REVIEW, (0, 0))
    qw, x = 226, [16, 150, 404, 566, 732]
    cards = [["Reviewer " + str(number + 1)] + wrap(question, qw - 16, 10) for number, question in enumerate(questions)]
    heights = [10 + len(lines) * 14 for lines in cards]
    tall = sum(heights) + 10 * (len(cards) - 1)
    d = Drawing(x[4] + 132 + 16, 30 + tall + 44, "A review, from its questions to its page")
    middle = 30 + tall / 2

    def stage(at, w, lines, fill=SURFACE, stroke=RULE):
        h = 10 + len(lines) * 14
        d.card(at, middle - h / 2, w, lines, size=10, fill=fill, stroke=stroke)
        return h

    stage(x[0], 106, ["The work", "at " + commit])
    y = 30
    for lines, h in zip(cards, heights):
        d.card(x[1], y, qw, lines, size=10)
        d.curve(x[0] + 106, middle, x[1] - 2, y + h / 2)
        d.curve(x[1] + qw, y + h / 2, x[2] - 2, middle)
        y += h + 10
    stage(x[2], 134, ["Verifiers", "told to refute", f"{confirmed + part + refuted} major claims"])
    d.line(x[2] + 134, middle, x[3] - 2, middle, arrow=True)
    stage(x[3], 138, ["The page", pathlib.PurePosixPath(REVIEW).name, f"{confirmed} confirmed", f"{part} in part", f"{refuted} refuted",
                      f"findings R{found[0]} to R{found[-1]}" if found else "no finding", f"{now} of {limit} words"])
    d.line(x[3] + 138, middle, x[4] - 2, middle, arrow=True)
    stage(x[4], 132, ["The maintainer", "decides"], fill=INK, stroke=INK)
    d.text(x[4] + 8, middle - 2, "The maintainer", 10, fill=SURFACE, bold=True)
    d.text(x[4] + 8, middle + 12, "decides", 10, fill="#d0d0d0")
    d.text(16, 30 + tall + 26, "One question to a reviewer. A verifier works in a clone of its own, and only what it reproduces reaches the page.", 10, fill=SOFT)
    return d.done()


def outside(root: pathlib.Path) -> dict:
    return tomllib.loads((root / OUTSIDE).read_text(encoding="utf-8"))


def number(text: str) -> float:
    return float(re.sub(r"[^\d.]", "", text) or 0)


def words(root: pathlib.Path) -> str:
    rows = [(row["label"], number(row["text"]), row["text"] + " words", ORANGE) for row in outside(root)["words"]["rows"]]
    found = counted(root)
    here = sum(found[path][0] for _, path in READ if path in found)
    rows.append((f"This book's example: the {len(READ)} pages its maintainer reads", here, f"{here:,} words", BLUE))
    most = max(value for _, value, _, _ in rows) or 1
    left, span, row = 16, 560, 44
    d = Drawing(left + span + 110, 14 + row * len(rows) + 8, "What catenae's pilot wrote, and what is read here")
    for index, (label, value, said, colour) in enumerate(rows):
        y = 14 + row * index
        d.text(left, y + 12, label, 11, bold=True)
        d.box(left, y + 19, max(span * value / most, 2), 14, fill=colour, stroke=colour)
        d.text(left + span * value / most + 8, y + 30, said, 10)
    return d.done()


def shares(root: pathlib.Path) -> str:
    bars = outside(root)["shares"]["bars"]
    left, span, row, colours = 16, 600, 76, [BLUE, ORANGE, AQUA]
    d = Drawing(left + span + 16, 12 + row * len(bars), "What three of catenae's totals were made of")
    for index, bar in enumerate(bars):
        y, whole = 12 + row * index, number(bar["whole"])
        d.text(left, y + 12, f"{bar['label']}: {bar['whole']} {bar['of']}", 11, bold=True)
        d.box(left, y + 20, span, 18, fill=WASH, stroke=WASH)
        x = left
        for place, part in enumerate(bar["parts"]):
            share = number(part["text"]) / 100 if "%" in part["text"] else number(part["text"]) / (whole or 1)
            w = span * share
            d.box(x, y + 20, max(w - 2, 1), 18, fill=colours[place % 3], stroke=colours[place % 3])
            d.text(x, y + 52, part["text"], 10, bold=True)
            d.text(x, y + 65, part["label"], 10, fill=SOFT)
            x += w
        if x < left + span - 60:
            d.text(x + 4, y + 52, "the rest", 10, fill=SOFT)
    return d.done()


def unwritten(root: pathlib.Path) -> list:
    """Each figure of OUTSIDE that its page does not write as the file writes it."""
    failures = []
    for name, table in outside(root).items():
        page = root / table.get("page", "")
        text = page.read_text(encoding="utf-8") if page.is_file() else ""
        said = [row["text"] for row in table.get("rows", [])]
        for bar in table.get("bars", []):
            said += [bar["whole"]] + [part["text"] for part in bar["parts"]]
        failures += [f"{OUTSIDE}: [{name}] says {one}, and {table.get('page', 'no page')} does not write it"
                     for one in said if not re.search(rf"(?<![\d,.]){re.escape(one)}(?![\d,]|\.\d)", text)]
    return failures


DRAWN = {"chain": chain, "gates": gates, "budgets": budgets, "needs": needs, "parts": parts,
         "threads": threads, "units": units, "coverage": coverage, "decisions": decisions, "packages": packages,
         "review": review, "words": words, "shares": shares}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--root", type=pathlib.Path, default=REPO)
    parser.add_argument("--write", action="store_true", help="draw the figures; without it they are only checked")
    arguments = parser.parse_args()
    root = arguments.root.resolve()
    folder, failures = root / FIGURES, unwritten(root)
    for name, draw in DRAWN.items():
        path, drawn = folder / f"{name}.svg", draw(root)
        try:  # a viewer shows nothing at all for SVG that is not well-formed XML
            xml.dom.minidom.parseString(drawn)
        except Exception as error:  # noqa: BLE001: whatever the parser raises is the finding
            failures.append(f"{FIGURES}/{name}.svg would not be well-formed XML: {error}")
            continue
        if arguments.write:
            folder.mkdir(parents=True, exist_ok=True)
            path.write_text(drawn, encoding="utf-8")
        elif not path.is_file():
            failures.append(f"{FIGURES}/{name}.svg is not there: run tools/check_drawings.py --write")
        elif path.read_text(encoding="utf-8") != drawn:
            failures.append(f"{FIGURES}/{name}.svg is not what its source draws today: run tools/check_drawings.py --write")
    shown = "\n".join(page.read_text(encoding="utf-8") for page in sorted(root.glob(PAGES)))
    failures += [f"{FIGURES}/{name}.svg: no page under {PAGES} shows it" for name in DRAWN
                 if f"{pathlib.PurePosixPath(FIGURES).name}/{name}.svg" not in shown]
    for path in sorted(folder.glob("*")) if folder.is_dir() else []:
        if path.suffix != ".svg" or path.stem not in DRAWN:
            failures.append(f"{FIGURES}/{path.name}: a figure this tool does not draw")
    for failure in failures:
        print(f"check_drawings: {failure}")
    print(f"check_drawings: {len(DRAWN)} drawings, {len(failures)} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
