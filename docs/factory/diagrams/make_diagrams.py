# Generates the three factory evaluation diagrams as PNGs (run once; output kept in this folder).
#   puro-independent: run with any Python that has Pillow, e.g.
#   "C:\Users\SHad\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe" make_diagrams.py
import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample scale for crisp output
FDIR = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
OUT = os.path.dirname(os.path.abspath(__file__))


def _load(names, size):
    for n in names:
        try:
            return ImageFont.truetype(os.path.join(FDIR, n), size)
        except Exception:
            continue
    return ImageFont.load_default()


def F(size, weight="r"):
    size = int(size * S)
    if weight == "b":
        return _load(["segoeuib.ttf", "arialbd.ttf", "arial.ttf"], size)
    if weight == "s":
        return _load(["segoeuisb.ttf", "segoeuib.ttf", "arialbd.ttf"], size)
    return _load(["segoeui.ttf", "arial.ttf"], size)


PAL = {
    "blue_f": "#E8F0FE", "blue_s": "#4A78C2", "blue_t": "#1F3B66",
    "green_f": "#E7F6EC", "green_s": "#2F9E5F", "green_t": "#14532D",
    "amber_f": "#FFF3DF", "amber_s": "#D99A2B", "amber_t": "#7A4E08",
    "red_f": "#FDECEC", "red_s": "#D05656", "red_t": "#7A1F1F",
    "gray_f": "#EEF2F7", "gray_s": "#8AA0B8", "gray_t": "#2B3A4A",
    "ink": "#111111", "sub": "#555555", "line": "#555555", "white": "#FFFFFF",
}


class Canvas:
    def __init__(self, w, h):
        self.im = Image.new("RGB", (w * S, h * S), "#FFFFFF")
        self.d = ImageDraw.Draw(self.im)

    def save(self, name):
        self.im.save(os.path.join(OUT, name))

    def box(self, x, y, w, h, style, lw=2, radius=10):
        self.d.rounded_rectangle(
            [x * S, y * S, (x + w) * S, (y + h) * S], radius=radius * S,
            fill=PAL[style + "_f"], outline=PAL[style + "_s"], width=int(lw * S))

    def txt(self, x, y, s, size=13, weight="r", fill="ink", anchor="la"):
        self.d.text((x * S, y * S), s, font=F(size, weight), fill=PAL[fill], anchor=anchor)

    def ctxt(self, cx, y, s, size=13, weight="r", fill="ink"):
        self.txt(cx, y, s, size, weight, fill, anchor="ma")

    def _head(self, p1, p2, color, head):
        x1, y1, x2, y2 = p1[0] * S, p1[1] * S, p2[0] * S, p2[1] * S
        ang = math.atan2(y2 - y1, x2 - x1)
        hl, hw = head * S, head * S * 0.62
        a1 = (x2 - hl * math.cos(ang) + hw * math.sin(ang), y2 - hl * math.sin(ang) - hw * math.cos(ang))
        a2 = (x2 - hl * math.cos(ang) - hw * math.sin(ang), y2 - hl * math.sin(ang) + hw * math.cos(ang))
        self.d.polygon([(x2, y2), a1, a2], fill=PAL[color])

    def arrow(self, pts, color="line", lw=2, head=11):
        sc = [(px * S, py * S) for px, py in pts]
        self.d.line(sc, fill=PAL[color], width=int(lw * S))
        self._head(pts[-2], pts[-1], color, head)

    def dashed(self, pts, color="amber_s", lw=2, head=11, on=9, off=6):
        drawing, rem = True, on * S
        for (x1, y1), (x2, y2) in zip(pts[:-1], pts[1:]):
            x1, y1, x2, y2 = x1 * S, y1 * S, x2 * S, y2 * S
            seg = math.hypot(x2 - x1, y2 - y1)
            if seg == 0:
                continue
            ux, uy = (x2 - x1) / seg, (y2 - y1) / seg
            t = 0.0
            while t < seg:
                step = min(rem if drawing else off * S, seg - t)
                if drawing:
                    self.d.line([x1 + ux * t, y1 + uy * t, x1 + ux * (t + step), y1 + uy * (t + step)],
                                fill=PAL[color], width=int(lw * S))
                t += step
                if drawing:
                    drawing, rem = False, on * S
                else:
                    drawing = True
        self._head(pts[-2], pts[-1], color, head)

    def legend(self, x, y, items):
        cx = x
        for style, label in items:
            self.d.rectangle([cx * S, y * S, (cx + 14) * S, (y + 14) * S],
                             fill=PAL[style + "_f"], outline=PAL[style + "_s"], width=S)
            dash = style.startswith("dash_")
            if dash:
                base = style[5:]
                for gx in range(int(cx * S) + 3 * S, int((cx + 14) * S) - 3 * S, 6 * S):
                    self.d.line([gx, y * S + 2 * S, gx + 3 * S, y * S + 2 * S], fill=PAL[base + "_s"], width=S)
                    self.d.line([gx, (y + 12) * S, gx + 3 * S, (y + 12) * S], fill=PAL[base + "_s"], width=S)
            self.txt(cx + 20, y + 1, label, 12, "r", "ink")
            cx += 20 + int(self.d.textlength(label, font=F(12))) / S + 26


# ---------------------------------------------------------------- diagram 1
def diagram1():
    c = Canvas(960, 520)
    c.txt(30, 20, "Evals & benchmarks in a software factory — the general model", 19, "b")
    c.txt(30, 46, "eval = \u201cis this output good, per this task\u2019s contract?\u201d   \u00b7   "
                  "benchmark = \u201cis this factory better than a fixed reference, over time?\u201d",
          12.5, "r", "sub")

    # top row
    c.box(40, 100, 150, 64, "blue")
    c.ctxt(115, 116, "Request", 14, "b", "blue_t")
    c.ctxt(115, 137, "spec = the contract", 12, "r", "sub")

    c.box(230, 100, 170, 64, "blue")
    c.ctxt(315, 116, "Build", 14, "b", "blue_t")
    c.ctxt(315, 137, "agents branch + PR", 12, "r", "sub")

    c.box(440, 76, 240, 140, "green", lw=2)
    c.ctxt(560, 86, "EVAL LAYER (per output)", 13, "b", "green_t")
    for i, t in enumerate(["\u2460 automated gate — analyze + tests",
                           "\u2461 judge review — spec + standards",
                           "\u2462 acceptance — criteria + evidence"]):
        y = 106 + i * 36
        c.box(452, y, 216, 30, "green", lw=1, radius=6)
        c.ctxt(560, y + 7, t, 11.5, "r", "green_t")

    c.box(720, 100, 200, 64, "amber")
    c.ctxt(820, 116, "Merge to main", 14, "b", "amber_t")
    c.ctxt(820, 137, "human decision, every time", 12, "r", "sub")

    c.arrow([(190, 132), (227, 132)])
    c.arrow([(401, 132), (437, 132)])
    c.arrow([(681, 132), (717, 132)])

    # bottom row
    c.box(440, 320, 240, 76, "gray")
    c.ctxt(560, 336, "Run metrics — the ledger", 13.5, "b", "gray_t")
    c.ctxt(560, 360, "review rounds · first-pass rate", 12, "r", "sub")
    c.ctxt(560, 377, "gate failures · deferrals", 12, "r", "sub")

    c.box(720, 320, 200, 76, "red", lw=2)
    c.ctxt(820, 336, "Benchmarks", 13.5, "b", "red_t")
    c.ctxt(820, 360, "fixed reference suite", 12, "r", "sub")
    c.ctxt(820, 377, "compare configs & time", 12, "r", "sub")

    c.box(230, 320, 170, 76, "amber")
    c.ctxt(315, 336, "Factory update", 13.5, "b", "amber_t")
    c.ctxt(315, 360, "docs · prompts · skills", 12, "r", "sub")
    c.ctxt(315, 377, "(the sensors)", 12, "r", "sub")

    c.arrow([(560, 217), (560, 317)])
    c.txt(566, 258, "results", 11, "r", "sub")
    c.arrow([(820, 165), (820, 317)])
    c.txt(812, 250, "merged behaviour over time", 11, "r", "sub", anchor="ra")
    c.arrow([(681, 358), (717, 358)])
    c.txt(699, 342, "scores", 11, "r", "sub", anchor="ma")
    c.arrow([(820, 397), (820, 434), (315, 434), (315, 399)])
    c.txt(560, 420, "approved changes", 11, "r", "sub", anchor="ma")
    c.arrow([(315, 319), (315, 167)])
    c.txt(321, 240, "better prompts & sensors", 11, "r", "sub")

    c.legend(40, 470, [("green", "eval point — scores this output"),
                       ("amber", "human decision"),
                       ("blue", "production step"),
                       ("red", "benchmark layer — compares over time")])
    c.save("1-evals-benchmarks-general.png")


# ---------------------------------------------------------------- diagram 2
def diagram2():
    c = Canvas(980, 620)
    c.txt(30, 20, "HandySpeak factory — where evaluation happens", 19, "b")
    c.txt(30, 46, "two front-ends, one gated tail (repeats per work item)  \u00b7  green = eval point  \u00b7  "
                  "amber = human decision  \u00b7  dashed = self-improvement loop", 12.5, "r", "sub")

    # flow front-ends
    c.box(40, 72, 420, 56, "blue", lw=1)
    c.ctxt(250, 82, "continuous-improvement (S1 review \u2192 S2 issues \u2192 S3)", 13, "b", "blue_t")
    c.ctxt(250, 104, "cross-examiner deep-dives top issues \u2192 human approves + sequence", 12, "r", "sub")

    c.box(490, 72, 450, 56, "blue", lw=1)
    c.ctxt(715, 82, "new-feature (Intake \u2192 Challenge? \u2192 Specify \u2192 Decompose)", 13, "b", "blue_t")
    c.ctxt(715, 104, "specifier spec · planner work orders · human approves each stage", 12, "r", "sub")

    c.arrow([(250, 128), (250, 162), (115, 162), (115, 197)])
    c.arrow([(715, 128), (715, 176), (125, 176), (125, 197)])

    # shared tail
    c.box(40, 200, 150, 68, "blue")
    c.ctxt(115, 212, "Builder", 13.5, "b", "blue_t")
    c.ctxt(115, 233, "implements exactly", 12, "r", "sub")
    c.ctxt(115, 249, "per work order", 11, "r", "sub")

    c.box(230, 200, 170, 68, "green")
    c.ctxt(315, 212, "Gate — eval L1", 13.5, "b", "green_t")
    c.ctxt(315, 233, "flutter analyze + test", 12, "r", "green_t")
    c.ctxt(315, 249, "pre-PR + post-merge", 11.5, "r", "sub")

    c.box(440, 200, 180, 68, "green")
    c.ctxt(530, 212, "Gatekeeper — eval L2", 13.5, "b", "green_t")
    c.ctxt(530, 233, "fresh instance · never author", 11, "r", "green_t")
    c.ctxt(530, 249, "spec axis + standards axis", 11, "r", "sub")

    c.box(660, 200, 130, 68, "amber")
    c.ctxt(725, 212, "Human merge", 13.5, "b", "amber_t")
    c.ctxt(725, 233, "every PR; agents", 11, "r", "sub")
    c.ctxt(725, 249, "never touch main", 11, "r", "sub")

    c.box(830, 200, 130, 68, "green")
    c.ctxt(895, 212, "Gate re-run", 13.5, "b", "green_t")
    c.ctxt(895, 233, "on combined main", 11, "r", "green_t")
    c.ctxt(895, 249, "after each merge", 11, "r", "sub")

    for x in (190, 400, 620, 790):
        c.arrow([(x, 234), (x + 37, 234)])

    # review loop
    c.arrow([(530, 269), (530, 292), (115, 292), (115, 271)])
    c.ctxt(322, 278, "findings \u2192 fixes \u2192 gate re-run \u2192 re-review (until approve)", 11, "r", "sub")

    # retro + accept
    c.arrow([(725, 269), (725, 312), (220, 312), (220, 337)])
    c.arrow([(895, 269), (895, 300), (710, 300), (710, 337)])

    c.box(40, 340, 360, 76, "green")
    c.ctxt(220, 352, "Retro — process eval (both flows)", 13.5, "b", "green_t")
    c.ctxt(220, 374, "ledger + findings + amendments \u2192 retro.md;", 12, "r", "sub")
    c.ctxt(220, 391, "human approves proposals \u2192 guides change", 12, "r", "sub")

    c.box(520, 340, 380, 76, "green")
    c.ctxt(710, 352, "Accept — eval L3 (feature) · human signs off", 13.5, "b", "green_t")
    c.ctxt(710, 374, "fresh gatekeeper scores every spec success criterion", 12, "r", "sub")
    c.ctxt(710, 391, "evidence per criterion · fail \u2192 new work order", 12, "r", "sub")

    # sensors + feedback
    c.arrow([(220, 417), (220, 457)])
    c.box(40, 460, 360, 64, "amber")
    c.ctxt(220, 472, "Factory docs · agent prompts · skills", 13.5, "b", "amber_t")
    c.ctxt(220, 494, "the sensors every future run reads", 12, "r", "sub")
    c.ctxt(220, 510, "changed only via approved retro proposals", 11.5, "r", "sub")
    c.dashed([(40, 492), (20, 492), (20, 234), (37, 234)])

    c.legend(40, 560, [("green", "eval point"), ("amber", "human decision"),
                       ("blue", "production step"), ("dash_amber", "factory self-improvement")])
    c.txt(40, 592, "Eval L1·L2 run on every PR in both flows; eval L3 once per feature on merged main "
                   "(factory README, ADR-0006).", 11.5, "r", "sub")
    c.save("2-factory-eval-map.png")


# ---------------------------------------------------------------- diagram 3
def diagram3():
    c = Canvas(960, 600)
    c.txt(30, 20, "ADR-0006 (two-flow factory) vs the evals-and-benchmarks approach", 19, "b")
    c.txt(30, 46, "verdict: aligned on evals  \u00b7  silent on benchmarks", 12.5, "r", "sub")

    c.box(40, 78, 430, 30, "green", lw=1, radius=8)
    c.ctxt(255, 84, "EVALS — covered by ADR-0006 (aligned)", 14, "b", "green_t")
    c.box(510, 78, 410, 30, "red", lw=1, radius=8)
    c.ctxt(715, 84, "BENCHMARKS — not addressed (gap)", 14, "b", "red_t")

    left = [
        ("Per-branch gate + post-merge re-run",
         "puro flutter analyze + puro flutter test before every PR;",
         "conductor re-runs it on combined main (README · Gate)"),
        ("Independent judge, never self-graded",
         "fresh gatekeeper instance per PR, never the author;",
         "explicit rubric: spec axis + standards axis"),
        ("End-to-end acceptance harness",
         "Accept: fresh gatekeeper scores every spec success",
         "criterion with evidence; any fail \u2192 new work order"),
        ("Human-in-the-loop at every exit",
         "humans approve specs, merge every PR, sign off Accept;",
         "agents never commit to main"),
        ("Evals improve evals (meta-loop)",
         "retro converts recurring findings into approved changes",
         "to docs · prompts · skills — the sensors"),
    ]
    right = [
        ("No fixed reference suite",
         "nothing standard is re-run to compare the factory",
         "across rounds, features or models"),
        ("No trend metrics",
         "ledger stores review-rounds only — no first-pass rate,",
         "escaped defects or gate-flake tracking over time"),
        ("On-device behaviour sits outside the gate",
         "device smoke is a manual per-release run; at Accept it",
         "is requested as human-provided evidence"),
        ("R1 not instrumented yet",
         "no progress.json / retro.md until R2 — the measurement",
         "loop starts with the next round (per README)"),
    ]

    y = 118
    for i in range(5):
        t, l2, l3 = left[i]
        c.box(40, y, 430, 68, "green", lw=1)
        c.txt(54, y + 10, t, 13.5, "b", "green_t")
        c.txt(54, y + 30, l2, 12, "r", "sub")
        c.txt(54, y + 46, l3, 12, "r", "sub")
        if i < 4:
            t, l2, l3 = right[i]
            c.box(510, y, 410, 68, "red", lw=1)
            c.txt(524, y + 10, t, 13.5, "b", "red_t")
            c.txt(524, y + 30, l2, 12, "r", "sub")
            c.txt(524, y + 46, l3, 12, "r", "sub")
        y += 76

    c.box(40, 510, 880, 70, "amber", lw=2)
    c.txt(56, 520, "Verdict: ADR-0006 covers the eval layer end-to-end — automated gate \u2192 independent judge "
                   "\u2192 acceptance harness \u2192 meta-loop — and", 12.5, "r", "amber_t")
    c.txt(56, 538, "the flow docs implement it faithfully. It is silent on the benchmark layer. Cheapest closes: "
                   "add first-pass + review-round totals", 12.5, "r", "amber_t")
    c.txt(56, 556, "to every retro summary, and pull the device smoke / a seed suite into the gate when M8 (CI) lands.",
          12.5, "r", "amber_t")
    c.save("3-adr0006-alignment.png")


diagram1()
diagram2()
diagram3()
print("done")
