# Shop drawing generator: Surge tank + glass overflow edge (A3 landscape, units = paper mm)
import textwrap, os
OUT = os.path.dirname(os.path.abspath(__file__))

class V:
    def __init__(s, ox, oy, den, x0, z0):
        s.ox, s.oy, s.k, s.x0, s.z0 = ox, oy, 1000.0 / den, x0, z0
    def p(s, x, z):
        return (s.ox + (x - s.x0) * s.k, s.oy - (z - s.z0) * s.k)

def f(v): return f"{v:.2f}"

class Sheet:
    def __init__(s):
        s.el = []
    def add(s, x): s.el.append(x)
    # model-space primitives
    def poly(s, v, pts, cls, extra=""):
        d = " ".join(f"{f(a)},{f(b)}" for a, b in (v.p(x, z) for x, z in pts))
        s.add(f'<polygon points="{d}" class="{cls}" {extra}/>')
    def pline(s, v, pts, cls):
        d = " ".join(f"{f(a)},{f(b)}" for a, b in (v.p(x, z) for x, z in pts))
        s.add(f'<polyline points="{d}" class="{cls}"/>')
    def rect(s, v, x1, z1, x2, z2, cls):
        s.poly(v, [(x1, z1), (x2, z1), (x2, z2), (x1, z2)], cls)
    def line(s, v, x1, z1, x2, z2, cls):
        a, b = v.p(x1, z1); c, d = v.p(x2, z2)
        s.add(f'<line x1="{f(a)}" y1="{f(b)}" x2="{f(c)}" y2="{f(d)}" class="{cls}"/>')
    def circ(s, v, x, z, r_m, cls):
        a, b = v.p(x, z)
        s.add(f'<circle cx="{f(a)}" cy="{f(b)}" r="{f(r_m * v.k)}" class="{cls}"/>')
    # paper-space
    def t(s, x, y, txt, size=2.4, anchor="start", cls="tx", weight=None, rot=None):
        w = f' font-weight="{weight}"' if weight else ""
        r = f' transform="rotate({rot} {f(x)} {f(y)})"' if rot is not None else ""
        txt = txt.replace("&", "&amp;").replace("<", "&lt;")
        s.add(f'<text x="{f(x)}" y="{f(y)}" font-size="{size}" text-anchor="{anchor}" class="{cls}"{w}{r}>{txt}</text>')
    def pl(s, x1, y1, x2, y2, cls="th"):
        s.add(f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" class="{cls}"/>')
    def prect(s, x, y, w, h, cls="frame"):
        s.add(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" class="{cls}"/>')
    # annotation
    def key(s, v, x, z, n, dx, dy):
        """keynote bubble: leader from model point to bubble offset (paper mm)"""
        a, b = v.p(x, z); c, d = a + dx, b + dy
        s.add(f'<circle cx="{f(a)}" cy="{f(b)}" r="0.45" class="dot"/>')
        s.pl(a, b, c, d, "ld")
        s.add(f'<circle cx="{f(c)}" cy="{f(d)}" r="2.3" class="bub"/>')
        s.t(c, d + 0.85, str(n), 2.2, "middle", "bt", 700)
    def lvl(s, v, x, z, txt, side=1, color="tx"):
        a, b = v.p(x, z)
        s.add(f'<polygon points="{f(a)},{f(b)} {f(a-1.1)},{f(b-1.8)} {f(a+1.1)},{f(b-1.8)}" class="lvtri"/>')
        s.pl(a - 1.6, b, a + 1.6 + (9 if side > 0 else 0), b, "th")
        s.t(a + 2.0 if side > 0 else a - 2.0, b - 0.7, txt, 2.1, "start" if side > 0 else "end", color)
    def wl(s, v, x1, x2, z, txt, cls="wlt"):
        s.line(v, x1, z, x2, z, "wline")
        a, b = v.p(x2, z)
        s.t(a - 1, b - 0.8, txt, 1.9, "end", cls)
    def dimh(s, v, xs, z, labels=None, off=0):
        """chain dim horizontal at model level z; xs list of model x"""
        y = v.p(0, z)[1]
        pts = [v.p(x, z)[0] for x in xs]
        s.pl(pts[0] - 2, y, pts[-1] + 2, y, "dm")
        for i, px in enumerate(pts):
            s.pl(px, y - 2.2, px, y + 2.2, "dm")
            s.pl(px - 1, y + 1, px + 1, y - 1, "tick")
        for i in range(len(xs) - 1):
            lab = labels[i] if labels else f"{(xs[i+1]-xs[i])*1000:.0f}"
            s.t((pts[i] + pts[i+1]) / 2, y - 1.0, lab, 2.0, "middle", "dt")
    def dimv(s, v, x, zs, labels=None):
        px = v.p(x, 0)[0]
        ys = [v.p(x, z)[1] for z in zs]
        s.pl(px, min(ys) - 2, px, max(ys) + 2, "dm")
        for py in ys:
            s.pl(px - 2.2, py, px + 2.2, py, "dm")
            s.pl(px - 1, py + 1, px + 1, py - 1, "tick")
        for i in range(len(zs) - 1):
            lab = labels[i] if labels else f"{abs(zs[i+1]-zs[i])*1000:.0f}"
            s.t(px - 1.0, (ys[i] + ys[i+1]) / 2, lab, 2.0, "middle", "dt", rot=-90)

    def svg(s, title):
        body = "\n".join(s.el)
        return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 297" class="sheet" role="img" aria-label="{title}">
<defs>
<pattern id="conc" patternUnits="userSpaceOnUse" width="7" height="7">
 <rect width="7" height="7" fill="#f1f1ef"/>
 <circle cx="1.2" cy="1.5" r="0.18" fill="#555"/><circle cx="4.6" cy="2.4" r="0.14" fill="#555"/>
 <circle cx="2.8" cy="5.4" r="0.16" fill="#555"/><circle cx="6.2" cy="6.0" r="0.12" fill="#555"/>
 <path d="M4.6 4.4 l0.9 0 l-0.45 -0.8 z" fill="none" stroke="#555" stroke-width="0.12"/>
 <path d="M0.8 3.6 l0.7 0.2 l-0.5 -0.6 z" fill="none" stroke="#555" stroke-width="0.12"/>
</pattern>
<pattern id="earth" patternUnits="userSpaceOnUse" width="5" height="5" patternTransform="rotate(45)">
 <rect width="5" height="5" fill="#fbfaf7"/><line x1="0" y1="0" x2="0" y2="5" stroke="#b8ab97" stroke-width="0.2"/>
</pattern>
<pattern id="lean" patternUnits="userSpaceOnUse" width="2" height="2">
 <rect width="2" height="2" fill="#e9e6df"/><circle cx="1" cy="1" r="0.15" fill="#8d8471"/>
</pattern>
<pattern id="gravel" patternUnits="userSpaceOnUse" width="3.2" height="2.6">
 <rect width="3.2" height="2.6" fill="#f4f1ea"/>
 <ellipse cx="0.9" cy="0.8" rx="0.75" ry="0.55" fill="#ddd6c7" stroke="#6e6556" stroke-width="0.12"/>
 <ellipse cx="2.5" cy="1.9" rx="0.6" ry="0.5" fill="#cfc6b3" stroke="#6e6556" stroke-width="0.12"/>
</pattern>
<pattern id="grout" patternUnits="userSpaceOnUse" width="1.5" height="1.5">
 <rect width="1.5" height="1.5" fill="#d9d4cb"/><circle cx="0.7" cy="0.7" r="0.12" fill="#6b6455"/>
</pattern>
<marker id="ar" viewBox="0 0 6 6" refX="5" refY="3" markerWidth="4" markerHeight="4" orient="auto"><path d="M0,0 L6,3 L0,6 z" fill="#1f6fa8"/></marker>
</defs>
<style>
 .sheet text{{font-family:'Sarabun','Loma','Noto Sans Thai',sans-serif;fill:#1b1b1b}}
 .paper{{fill:#fff}}
 .frame{{fill:none;stroke:#1b1b1b;stroke-width:0.5}}
 .frame2{{fill:none;stroke:#1b1b1b;stroke-width:0.25}}
 .cut{{fill:url(#conc);stroke:#111;stroke-width:0.55;stroke-linejoin:round}}
 .earth{{fill:url(#earth);stroke:none}}
 .lean{{fill:url(#lean);stroke:#333;stroke-width:0.18}}
 .white{{fill:#fff;stroke:none}}
 .water{{fill:#dcEEF8;stroke:none}}
 .glass{{fill:#b9e3ec;stroke:#0e6f86;stroke-width:0.3}}
 .ss{{fill:#9aa3ab;stroke:#333;stroke-width:0.2}}
 .grating{{fill:#5f7f5a;stroke:#203a1c;stroke-width:0.2}}
 .gravel{{fill:url(#gravel);stroke:#6e6556;stroke-width:0.2}}
 .grout{{fill:url(#grout);stroke:#333;stroke-width:0.15}}
 .fin{{fill:#e4e0d6;stroke:#555;stroke-width:0.15}}
 .tile{{fill:#7fb0c8;stroke:#2f5f77;stroke-width:0.12}}
 .mem{{fill:none;stroke:#c23b22;stroke-width:0.35;stroke-dasharray:1.2 0.6}}
 .blk{{fill:#222;stroke:none}}
 .pipe{{fill:#e9eef2;stroke:#1d3d57;stroke-width:0.3}}
 .pipeh{{fill:none;stroke:#1d3d57;stroke-width:0.25;stroke-dasharray:1.6 0.8}}
 .flange{{fill:#1d3d57;stroke:none}}
 .wline{{stroke:#1f6fa8;stroke-width:0.25;stroke-dasharray:2 0.7}}
 .wlt{{fill:#1f6fa8 !important}}
 .film{{fill:none;stroke:#1f6fa8;stroke-width:0.45;marker-end:url(#ar)}}
 .ribf{{fill:#f1f1ef;fill-opacity:.95;stroke:none}}
 .hid{{fill:none;stroke:#333;stroke-width:0.22;stroke-dasharray:1.4 0.8}}
 .th{{stroke:#1b1b1b;stroke-width:0.18}}
 .ld{{stroke:#1b1b1b;stroke-width:0.15}}
 .dot{{fill:#1b1b1b}}
 .bub{{fill:#fff;stroke:#1b1b1b;stroke-width:0.25}}
 .dm{{stroke:#444;stroke-width:0.15}}
 .tick{{stroke:#111;stroke-width:0.4}}
 .dt{{fill:#222}}
 .lvtri{{fill:#1b1b1b}}
 .cl{{stroke:#666;stroke-width:0.18;stroke-dasharray:4 1 0.6 1}}
 .red{{fill:#c23b22 !important}}
 .mut{{fill:#5b5b5b !important}}
 .stamp{{fill:none;stroke:#c23b22;stroke-width:0.5}}
 .hdr{{fill:#1b1b1b}}
 .hdrt{{fill:#fff !important}}
 .tbl{{stroke:#1b1b1b;stroke-width:0.15}}
 .band{{fill:#eef3f6}}
</style>
<rect class="paper" x="0" y="0" width="420" height="297"/>
{body}
</svg>'''

def wrap(txt, n):
    out = []
    for para in txt.split("\n"):
        out += textwrap.wrap(para, n, break_long_words=True) or [""]
    return out

def notes_block(sh, x, y, items, width_chars=66, size=2.15, lh=3.0, gap=0.9):
    for n, txt in items:
        lines = wrap(txt, width_chars)
        sh.add(f'<circle cx="{f(x+2.2)}" cy="{f(y-0.8)}" r="1.9" class="bub"/>')
        sh.t(x + 2.2, y - 0.05, str(n), 1.9, "middle", "bt", 700)
        for i, ln in enumerate(lines):
            sh.t(x + 5.5, y + i * lh, ln, size)
        y += len(lines) * lh + gap
    return y

def title_block(sh, sheet_no, dwg_title, scale, sub):
    X, Y, W = 332, 10, 78
    sh.prect(10, 10, 400, 277, "frame")
    sh.prect(X, Y, W, 277, "frame")
    # header band
    sh.add(f'<rect x="{X}" y="{Y}" width="{W}" height="16" class="hdr"/>')
    sh.t(X + 4, Y + 7, "SHOP DRAWING", 4.2, cls="hdrt", weight=700)
    sh.t(X + 4, Y + 12.5, "ร่างเพื่อตรวจสอบ / FOR REVIEW", 2.4, cls="hdrt")
    rows = [
        ("โครงการ / PROJECT", ["บ้านพักอาศัย คสล. 2 ชั้น", "จังหวัดนนทบุรี"]),
        ("อ้างอิงแบบ / REF.", ["K'PIM.CON – REV.12 (16-11-2026)", "แผ่น 8 (ผัง), 42 (รูปตัด), 52 (โครงสร้าง)"]),
        ("ชื่อแบบ / DRAWING", dwg_title),
        ("มาตราส่วน / SCALE", [scale]),
    ]
    y = Y + 22
    for head, vals in rows:
        sh.t(X + 3, y, head, 1.9, cls="mut")
        for i, vtxt in enumerate(vals):
            sh.t(X + 3, y + 4.2 + i * 3.6, vtxt, 2.4, weight=600 if head.startswith("ชื่อ") else None)
        y += 6 + 3.6 * len(vals)
        sh.pl(X, y - 2.5, X + W, y - 2.5, "tbl")
    # sub content (sheet specific small text)
    for i, ln in enumerate(sub):
        sh.t(X + 3, y + 1 + i * 3.2, ln, 2.0)
    y += 1 + 3.2 * len(sub) + 2
    sh.pl(X, y, X + W, y, "tbl")
    # revision table
    y += 4
    sh.t(X + 3, y, "แก้ไข / REVISION", 1.9, cls="mut"); y += 3
    cols = [X, X + 10, X + 30, X + W]
    sh.pl(X, y, X + W, y, "tbl")
    for c, h in zip(cols[:-1], ["REV", "วันที่", "รายละเอียด"]):
        sh.t(c + 2, y + 3.2, h, 2.0, weight=600)
    y += 4.5; sh.pl(X, y, X + W, y, "tbl")
    for rev in [("A", "02-12-2026", "ร่างแรก เสนอผู้ออกแบบ"), ("B", "02-12-2026", "เพิ่มคานขอบ+คานซอยใต้ราง"), ("", "", "")]:
        for c, h in zip(cols[:-1], rev):
            sh.t(c + 2, y + 3.4, h, 2.0)
        y += 5; sh.pl(X, y, X + W, y, "tbl")
    for c in cols[1:-1]:
        sh.pl(c, y - 19.5, c, y, "tbl")
    # signatures
    y += 5
    for role in ["จัดทำโดย", "ตรวจโดย (ผู้รับเหมา)", "อนุมัติ (สถาปนิก)", "อนุมัติ (วิศวกรโครงสร้าง)", "อนุมัติ (วิศวกรงานระบบ)"]:
        sh.t(X + 3, y, role, 2.0, cls="mut")
        sh.pl(X + 3, y + 6, X + W - 3, y + 6, "dm")
        sh.t(X + W - 3, y + 9, "วันที่ ......../......../........", 1.7, "end", "mut")
        y += 13
    # stamp
    sh.add(f'<rect x="{X+4}" y="{y}" width="{W-8}" height="13" rx="1.5" class="stamp"/>')
    sh.t(X + W / 2, y + 5.5, "ห้ามใช้ก่อสร้าง", 3.4, "middle", "red", 700)
    sh.t(X + W / 2, y + 10, "จนกว่าผู้ออกแบบจะลงนามอนุมัติ", 2.2, "middle", "red")
    # sheet number
    sh.pl(X, 263, X + W, 263, "tbl")
    sh.t(X + 3, 268, "แผ่นที่ / SHEET", 1.9, cls="mut")
    sh.t(X + W - 4, 282, sheet_no, 9, "end", weight=700)
    sh.t(X + 3, 282, "ชุดละ 2 แผ่น (SD-01, SD-02)", 2.0, cls="mut")


# ============================ SHEET 1 ============================
s1 = Sheet()
v = V(30, 36, 20, -0.60, 0.25)     # section 1:20

# earth background + lean
s1.rect(v, -0.60, -1.95, 2.60, -0.15, "earth")
lean = [(-0.05, -1.60), (0.10 - 0.05, -1.60), (0.05, -1.85), (0.75, -1.85), (0.75, -1.65), (1.50, -1.65),
        (1.50, -1.35), (2.60, -1.35), (2.60, -1.30), (1.45, -1.30), (1.45, -1.60), (0.70, -1.60),
        (0.70, -1.80), (0.10, -1.80), (0.10, -1.60), (0.0, -1.60), (0.0, -1.65), (-0.05, -1.65)]
s1.poly(v, [(-0.05, -1.65), (0.05, -1.65), (0.05, -1.85), (0.75, -1.85), (0.75, -1.65), (1.50, -1.65),
            (1.50, -1.35), (2.60, -1.35), (2.60, -1.30), (1.45, -1.30), (1.45, -1.60), (0.70, -1.60),
            (0.70, -1.80), (0.10, -1.80), (0.10, -1.60), (-0.05, -1.60)], "lean")
# clear interiors
s1.rect(v, 0.20, -1.60, 1.25, -0.10, "white")
s1.rect(v, 1.25, -0.25, 1.45, 0.25, "white")
s1.rect(v, 1.45, -1.10, 2.60, 0.25, "white")
s1.rect(v, -0.60, -0.15, 1.45, 0.25, "white")
# water in tank (rest level HWL -0.55) and sump
s1.poly(v, [(0.20, -1.60), (0.60, -1.60), (0.60, -1.40), (1.25, -1.40), (1.25, -0.55), (0.20, -0.55)], "water")
# pool water
s1.poly(v, [(1.339, -0.02), (2.60, -0.02), (2.60, -1.05), (1.465, -1.05), (1.465, -0.23), (1.339, -0.23)], "water")

# structure (monolithic outline)
A = [(0.0, -0.05), (0.30, -0.05), (0.30, -0.20), (0.20, -0.20), (0.20, -1.60), (0.60, -1.60), (0.60, -1.40),
     (1.25, -1.40), (1.25, -0.27), (1.30, -0.25), (1.30, -0.38), (1.36, -0.38), (1.36, -0.25), (1.45, -0.25),
     (1.45, -1.10), (2.60, -1.10), (2.60, -1.30), (1.45, -1.30), (1.45, -1.60), (0.70, -1.60), (0.70, -1.80),
     (0.10, -1.80), (0.10, -1.60), (0.0, -1.60)]
s1.poly(v, A, "cut")
s1.rect(v, 0.75, -0.40, 0.90, -0.05, "cut")             # edge beam 150x350
s1.rect(v, 0.90, -0.50, 1.25, -0.338, "hid")             # tie rib beyond
px, py = v.p(0.30, -0.36); s1.t(px, py, "ท้องคาน −0.40", 1.7)
s1.rect(v, -0.60, -0.15, -0.01, -0.05, "cut")           # deck slab on grade
s1.rect(v, -0.01, -0.15, 0.0, -0.05, "blk")             # expansion joint
# slot grout + channel + glass
s1.rect(v, 1.30, -0.38, 1.36, -0.25, "grout")
s1.poly(v, [(1.315, -0.25), (1.315, -0.35), (1.345, -0.35), (1.345, -0.25), (1.342, -0.25), (1.342, -0.347),
            (1.318, -0.347), (1.318, -0.25)], "ss")
s1.rect(v, 1.3212, -0.342, 1.3388, -0.02, "glass")
# finishes
s1.rect(v, -0.60, -0.05, 0.24, 0.0, "fin")
s1.rect(v, 0.81, -0.05, 0.90, 0.0, "fin")
s1.rect(v, 1.45, -1.10, 2.60, -1.05, "fin")
s1.rect(v, 1.45, -1.05, 1.465, -0.25, "tile")
s1.rect(v, 1.36, -0.25, 1.465, -0.235, "tile")
# manhole recessed cover
s1.poly(v, [(0.24, 0.0), (0.81, 0.0), (0.81, -0.012), (0.75, -0.012), (0.75, -0.075), (0.30, -0.075),
            (0.30, -0.012), (0.24, -0.012)], "ss")
s1.rect(v, 0.305, -0.065, 0.745, 0.0, "fin")
# grating supports & grating & gravel
for xa, sgn in [(0.90, 1), (1.25, -1)]:
    s1.rect(v, xa, -0.388, xa + 0.005 * sgn, -0.338, "ss") if sgn > 0 else s1.rect(v, xa - 0.005, -0.388, xa, -0.338, "ss")
    s1.rect(v, xa, -0.343, xa + 0.05 * sgn, -0.338, "ss") if sgn > 0 else s1.rect(v, xa - 0.05, -0.343, xa, -0.338, "ss")
s1.rect(v, 0.91, -0.338, 1.24, -0.30, "grating")
s1.rect(v, 0.91, -0.30, 1.24, -0.20, "gravel")
# waterproof membrane (tank inner faces + pool)
s1.pline(v, [(0.21, -0.21), (0.21, -1.59), (0.59, -1.59), (0.59, -1.39), (1.24, -1.39), (1.24, -0.28)], "mem")
s1.pline(v, [(1.455, -1.09), (1.455, -0.26), (1.37, -0.26)], "mem")
s1.line(v, 1.465, -1.095, 2.60, -1.095, "mem")
# water film over glass
a = [(1.335, -0.012), (1.350, -0.03), (1.345, -0.10), (1.345, -0.22), (1.28, -0.255), (1.22, -0.21)]
s1.pline(v, a, "film")
# pipes ---------------------------------------------------------
# P1 suction dia75 through outer wall into sump
s1.rect(v, -0.60, -1.5375, 0.45, -1.4625, "pipe")
s1.rect(v, 0.095, -1.57, 0.105, -1.43, "flange")
s1.poly(v, [(0.45, -1.56), (0.52, -1.56), (0.52, -1.44), (0.45, -1.44)], "ss")   # strainer
# P2 EOF dia100 (beyond) & P3 make-up (beyond) & P4 main drain (beyond)
s1.rect(v, -0.60, -0.50, 0.32, -0.40, "pipeh")
s1.rect(v, -0.60, -0.29, 0.55, -0.27, "pipeh")
s1.line(v, 0.55, -0.28, 0.55, -0.33, "pipeh")
s1.circ(v, 0.55, -0.37, 0.035, "pipeh")
s1.rect(v, 1.10, -1.232, 2.30, -1.168, "pipeh")
# level switches (hanging)
s1.line(v, 0.70, -0.20, 0.70, -1.15, "hid")
for zz in (-0.50, -1.00, -1.10):
    s1.rect(v, 0.68, zz - 0.03, 0.72, zz + 0.03, "ss")
# water level lines in tank
s1.wl(v, 0.20, 1.24, -0.45, "EOF −0.45")
s1.wl(v, 0.20, 1.24, -0.55, "HWL −0.55 (ปั๊มหยุด)")
s1.wl(v, 0.20, 1.24, -0.90, "เติมน้ำ OFF −0.90")
s1.wl(v, 0.20, 1.24, -1.00, "เติมน้ำ ON −1.00")
s1.wl(v, 0.20, 1.24, -1.10, "LLC ตัดปั๊ม −1.10")
# labels inside
px, py = v.p(0.38, -1.25); s1.t(px, py, "SURGE TANK", 2.6, weight=700)
px, py = v.p(0.38, -1.31); s1.t(px, py, "ความจุรวม ≈ 3.4 ม³", 2.1)
px, py = v.p(2.0, -0.6); s1.t(px, py, "สระว่ายน้ำ", 2.8, "middle", weight=700)
px, py = v.p(2.0, -0.68); s1.t(px, py, "ระดับน้ำ = ขอบบนกระจก −0.02", 2.0, "middle", "wlt")
px, py = v.p(-0.30, 0.025); s1.t(px, py, "ลาน / DECK", 2.2, "middle")
px, py = v.p(1.07, 0.025); s1.t(px, py, "รางกรวด", 2.2, "middle")
px, py = v.p(-0.58, -1.60); s1.t(px, py, "→ ห้องเครื่อง", 1.9)
px, py = v.p(-0.58, -0.53); s1.t(px, py, "→ บ่อระบาย", 1.9)
px, py = v.p(1.60, -1.26); s1.t(px, py, "← จาก MAIN DRAIN (ด้านหลัง)", 1.8)
# detail A callout circle
cx, cy = v.p(1.12, -0.18)
s1.add(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="12" fill="none" stroke="#c23b22" stroke-width="0.35" stroke-dasharray="2 1"/>')
s1.add(f'<circle cx="{f(cx+11)}" cy="{f(cy-9)}" r="3" fill="#fff" stroke="#c23b22" stroke-width="0.35"/>')
s1.t(cx + 11, cy - 8, "A", 2.8, "middle", "red", 700)
# keynotes on section
s1.key(v, 1.33, -0.10, 1, 14, -24)
s1.key(v, 1.07, -0.25, 4, 9, -35)
s1.key(v, 1.05, -0.32, 3, -2, -38)
s1.key(v, 0.55, 0.0, 5, -4, -21)
s1.key(v, -0.40, -0.02, 6, -2, -20)
s1.key(v, 0.20, -0.80, 7, 7, 0)
s1.key(v, 0.20, -1.60, 8, 10, 6)
s1.key(v, 0.40, -1.58, 9, 8, 9)
s1.key(v, -0.20, -1.50, 10, 0, 9)
s1.key(v, -0.20, -0.45, 11, 0, -8)
s1.key(v, 0.55, -0.28, 12, 6, 4)
s1.key(v, 0.70, -0.75, 13, 7, 0)
s1.key(v, 1.80, -1.20, 14, 8, 8)
s1.key(v, 1.465, -0.70, 15, 8, 0)
s1.key(v, 0.40, -1.83, 16, 0, 8)
s1.key(v, 0.90, 0.0, 17, -8, -21)
s1.key(v, -0.005, -0.10, 18, -3, -24)
# levels on right (structure / finish)
for z, t in [(0.0, "±0.00 FFL ลาน"), (-0.02, ""), (-0.25, "−0.25 หัวผนัง"), (-1.05, "−1.05 FFL สระ"),
             (-1.10, "−1.10 TOS"), (-1.30, "−1.30 BOS"), (-1.40, ""), (-1.60, "")]:
    if t: s1.lvl(v, 2.62, z, t)
for z, t in [(-1.35, "−1.35 FFL ถัง"), (-1.40, "−1.40 TOS"), (-1.60, "−1.60 BOS")]:
    s1.lvl(v, -0.62, z, t, side=-1)
# dimensions
s1.dimh(v, [0.0, 0.20, 0.90, 1.25, 1.45], -2.04)
s1.dimh(v, [0.0, 1.45], -2.14, ["1450 (ตรวจกับแบบ REV.12)"])
s1.dimh(v, [0.20, 0.30, 0.75, 0.90], 0.09, ["100", "ช่องเปิด 450", "150"])
s1.key(v, 0.82, -0.30, 19, -10, 12)
s1.dimv(v, 1.37, [-0.02, -0.25, -0.342], ["230", "92"])
s1.dimv(v, 0.12, [-0.45, -1.10, -1.35], ["650", "250"])
# view title
tx, ty = 30, 168
s1.t(tx, ty, "รูปตัด S-S1  SURGE TANK + ขอบกระจกน้ำล้น", 3.6, weight=700)
s1.pl(tx, ty + 1.5, tx + 120, ty + 1.5, "th")
s1.t(tx, ty + 5.5, "มาตราส่วน 1:20  ·  ระดับอ้างอิง ±0.00 = ผิวลานสำเร็จรอบสระ  ·  หน่วย มม. (ระดับ ม.)", 2.1, cls="mut")

# ---------------- detail A 1:5 ----------------
d = V(22, 180, 5, 0.70, 0.03)
s1.rect(d, 0.70, -0.50, 1.50, 0.03, "white")
s1.poly(d, [(1.36, -0.02), (1.50, -0.02), (1.50, -0.235), (1.36, -0.235)], "water")
s1.poly(d, [(1.3388, -0.02), (1.36, -0.02), (1.36, -0.235), (1.3388, -0.235)], "water")
s1.poly(d, [(1.25, -0.50), (1.25, -0.27), (1.30, -0.25), (1.30, -0.38), (1.36, -0.38), (1.36, -0.25),
            (1.45, -0.25), (1.45, -0.50)], "cut")
s1.rect(d, 1.45, -0.50, 1.50, -0.25, "white")
s1.poly(d, [(1.45, -0.50), (1.50, -0.50), (1.50, -0.25), (1.465, -0.25), (1.465, -0.50)], "water")
s1.rect(d, 1.45, -0.50, 1.465, -0.25, "tile")
s1.rect(d, 1.36, -0.25, 1.465, -0.235, "tile")
s1.rect(d, 0.75, -0.40, 0.90, -0.05, "cut")
s1.rect(d, 0.81, -0.05, 0.90, 0.0, "fin")
s1.poly(d, [(0.70, 0.0), (0.81, 0.0), (0.81, -0.012), (0.75, -0.012), (0.75, -0.075), (0.70, -0.075), (0.70, -0.065), (0.745, -0.065), (0.745, -0.012), (0.70, -0.012)], "ss")
s1.rect(d, 0.70, -0.065, 0.745, -0.012, "fin")
s1.rect(d, 0.90, -0.50, 1.25, -0.338, "hid")
px, py = d.p(0.92, -0.47); s1.t(px, py, "คานซอย 150 @1.20 ด้านหลัง (ผิวบน −0.338)", 1.9)
px, py = d.p(0.71, -0.30); s1.t(px, py, "ฝาบ่อ →", 1.8)
px, py = d.p(0.77, -0.43); s1.t(px, py, "ท้องคาน −0.40", 1.9)
px, py = d.p(0.93, -0.40); s1.t(px, py, "↓ ใต้ตะแกรงเปิดโล่งลงถัง", 2.0, cls="wlt")
s1.dimh(d, [0.75, 0.90], -0.035, ["150"])
s1.dimv(d, 0.73, [-0.05, -0.40], ["คาน 350"])
s1.rect(d, 1.30, -0.38, 1.36, -0.25, "grout")
s1.poly(d, [(1.315, -0.25), (1.315, -0.35), (1.345, -0.35), (1.345, -0.25), (1.342, -0.25), (1.342, -0.347),
            (1.318, -0.347), (1.318, -0.25)], "ss")
s1.rect(d, 1.320, -0.347, 1.340, -0.342, "blk")          # setting block
s1.rect(d, 1.3212, -0.342, 1.3388, -0.02, "glass")
s1.line(d, 1.330, -0.338, 1.330, -0.024, "ld")           # interlayer
for xx in (1.318, 1.3388):
    s1.rect(d, xx, -0.256, xx + 0.0032 if xx < 1.33 else xx + 0.0032, -0.244, "blk")  # silicone caps
s1.rect(d, 0.90, -0.388, 0.905, -0.338, "ss"); s1.rect(d, 0.90, -0.343, 0.95, -0.338, "ss")
s1.rect(d, 1.245, -0.388, 1.25, -0.338, "ss"); s1.rect(d, 1.20, -0.343, 1.25, -0.338, "ss")
s1.rect(d, 0.91, -0.338, 1.24, -0.30, "grating")
s1.rect(d, 0.91, -0.30, 1.24, -0.20, "gravel")
s1.pline(d, [(1.24, -0.50), (1.24, -0.28), (1.30 - 0.003, -0.262), (1.30 - 0.003, -0.377), (1.363, -0.377),
             (1.363, -0.26), (1.455, -0.26), (1.455, -0.50)], "mem")
s1.pline(d, [(1.336, -0.016), (1.346, -0.03), (1.344, -0.12), (1.343, -0.235), (1.29, -0.258), (1.245, -0.24), (1.20, -0.215)], "film")
s1.circ(d, 0.885, -0.20, 0.006, "blk")  # anchor marks
s1.line(d, 0.86, -0.36, 0.93, -0.36, "pipeh")
s1.line(d, 1.22, -0.36, 1.29, -0.36, "pipeh")
s1.wl(d, 1.36, 1.50, -0.02, "WL −0.02")
s1.dimv(d, 1.48, [-0.02, -0.25, -0.342], ["230", "92"])
s1.dimh(d, [0.90, 1.25], 0.015, ["รางกว้าง 350"])
s1.dimh(d, [1.30, 1.36], -0.41, ["60"])
s1.dimv(d, 0.93, [0.0, -0.02], ["20"])
s1.dimv(d, 0.93, [-0.20, -0.30, -0.338], ["100", "38"])
for (x, z, n, dx, dy) in [(1.33, -0.10, 1, 12, -10), (1.345, -0.30, 2, 18, 4), (1.30, -0.36, "A3", -14, 8),
                          (1.33, -0.345, "A1", 12, 12), (1.3388, -0.25, "A2", 18, -4), (1.27, -0.26, "A4", -6, -16),
                          (1.24, -0.325, "A5", -10, 10), (1.10, -0.32, 3, 12, 16), (1.05, -0.25, 4, -6, -20),
                          (1.24, -0.40, 7, 0, 8), (1.457, -0.33, 15, 10, 6), (0.87, -0.02, 17, 8, -14)]:
    s1.key(d, x, z, n, dx, dy)
s1.t(200, 190, "รายละเอียด A  ขอบกระจก + รางกรวด", 3.6, weight=700)
s1.pl(200, 191.5, 326, 191.5, "th")
s1.t(200, 195.5, "มาตราส่วน 1:5", 2.1, cls="mut")
dnotes = [
    ("A1", "ยางรองกระจก (setting block) EPDM 70–80 Shore A หนา 5 มม. ยาว 100 มม. 2 จุด/แผ่น ที่ระยะ L/4 ปรับระดับขอบบนด้วยเลเซอร์ ±1.5 มม."),
    ("A2", "ซิลิโคนชนิด neutral cure สำหรับงานแช่น้ำ ปิดรอยต่อ channel–กระจก ทั้งสองด้าน ขัดเรียบไม่ให้นูนเหนือ channel"),
    ("A3", "ปูนนอนชริ้งค์ (non-shrink grout) อัดเต็มร่อง หลังจัดระดับ U-channel ครั้งแรก ±2 มม."),
    ("A4", "ปาดเอียงหัวผนังด้านถัง 1:2.5 ให้น้ำจากผิวกระจกลงรางโดยไม่ขัง"),
    ("A5", "เว้นช่อง 10 มม. ระหว่างตะแกรงกับผนัง/กระจก ห้ามตะแกรงหรือกรวดแตะกระจก"),
    ("!", "รอยต่อกระจก (ถ้ามี) ไม่เกิน 1 จุด กว้าง 3 มม. ยาแนวซิลิโคนใส ปาดเสมอขอบบน · เปิดน้ำทดสอบไหลล้น 24 ชม. ก่อนอัดปูนและยาแนวถาวร"),
]
yy = 202
for n, txt in dnotes:
    lines = wrap(txt, 52)
    s1.t(200, yy, n, 2.2, weight=700, cls="red" if n == "!" else "tx")
    for i, ln in enumerate(lines):
        s1.t(207, yy + i * 3.0, ln, 2.1)
    yy += len(lines) * 3.0 + 1.2

# ---- keynotes column ----
s1.t(222, 20, "หมายเหตุอ้างอิง (KEYNOTES)", 3.0, weight=700)
s1.pl(222, 21.5, 326, 21.5, "th")
keyn = [
    (1, "กระจกนิรภัยลามิเนต Tempered 8+8 มม. ฟิล์ม SGP 1.52 ผ่าน Heat-soak ขอบบนขัดเรียบ (flat polish) ลบมุม 2 มม. ขอบบน = ระดับน้ำ −0.02 ตลอดแนว"),
    (2, "U-channel สแตนเลส 316 กว้าง 30 ลึก 100 หนา 3 มม. ในร่อง 60×130 (ดูรายละเอียด A)"),
    (3, "ตะแกรง FRP molded หนา 38 ช่อง 38×38 วางบนเหล็กฉาก SS316 L50×50×5 พุก SS M10 @500"),
    (4, "กรวดแม่น้ำล้างสะอาด 20–40 มม. หนา 100 มม. (ห้ามมีฝุ่น/ทรายปน)"),
    (5, "ฝาบ่อสแตนเลส 316 แบบปูกระเบื้องทับ ขนาด 550×600 ช่องเปิดสุทธิ 450×550 ขอบยาง EPDM"),
    (6, "ปูนทราย + กระเบื้องลาน ผิว ±0.00 ลาดออกจากราง 1:100"),
    (7, "คสล. ผสมสารกันซึมชนิด Crystalline + ทาซีเมนต์กันซึม 2 ชั้น ภายในถังและสระ (เส้นประแดง) ต่อเนื่องเข้าร่องกระจก"),
    (8, "Waterstop PVC กว้าง 150 มม. ทุกรอยต่อพื้น–ผนัง และรอยหยุดเท"),
    (9, "บ่อพัก 400×400 ลึก 200 พื้นถังเทปรับลาด 1:100 เข้าบ่อพัก"),
    (10, "ท่อดูดปั๊ม PVC ø75 (2½\") ชั้น 13.5 + Puddle flange + ตะแกรงกันเศษ ปลายห่างก้นบ่อ 50 มม."),
    (11, "ท่อล้นฉุกเฉิน ø100 (4\") ท้องท่อ −0.45 ลงบ่อพักระบายน้ำ ติด Flap valve กันย้อน"),
    (12, "ท่อเติมน้ำ ø20 (¾\") + วาล์วลูกลอย/โซลินอยด์ ปลายท่อสูงกว่า EOF ≥150 มม. (air gap)"),
    (13, "Level switch 3 ตัว (LLC / เติมน้ำ / แจ้งเตือนน้ำสูง) ร้อยท่อ conduit ø25 ไปตู้ควบคุม"),
    (14, "ท่อ Main drain ø63 (2\") จากสระ เข้าถังที่ −1.20 (ต่ำกว่า LLC) + Puddle flange"),
    (15, "กระเบื้องสระ + ปูนกาวชนิดกันน้ำ บนซีเมนต์กันซึม"),
    (16, "คอนกรีตหยาบ (lean concrete) หนา 50 มม. บนทรายบดอัด"),
    (17, "ขอบรางฝั่งลานสูงกว่าขอบกระจก 20 มม. กันน้ำกระเด็นออกลาน"),
    (18, "รอยต่อ Expansion 10 มม. + Backer rod + PU sealant ระหว่างลานกับผนังถัง"),
    (19, "คานขอบ คสล. 150×350 ต่อเนื่องกับพื้นฝาถัง รับขอบรางและลาน + คานซอย 150 ข้ามรางไปผนังสระ @1.20 (ผิวบน −0.338 รองตะแกรง) ใต้ตะแกรงเปิดโล่งให้น้ำลงถัง (วิศวกรโครงสร้างออกแบบเหล็ก)"),
]
notes_block(s1, 222, 27, keyn, width_chars=60, size=2.05, lh=2.85, gap=0.8)
title_block(s1, "SD-01", ["SURGE TANK & ขอบกระจกน้ำล้น", "รูปตัด S-S1 และรายละเอียด A"], "1:20, 1:5 (กระดาษ A3)",
            ["ทุกระดับอ้างอิง ±0.00 = ผิวลานสำเร็จ", "ตรวจระดับจริงกับแบบสถาปัตย์ก่อนใช้", "ขนาดเป็น มม. เว้นแต่ระบุ"])

# ============================ SHEET 2 ============================
s2 = Sheet()
p = V(30, 36, 25, -0.55, 4.30)   # plan 1:25 ; model (X, Y) -> z=Y
L = 4.00
# pool water region
s2.rect(p, 1.45, 0.20, 2.20, L - 0.20, "water")
# concrete walls in plan (cut at ~-0.30)
for (x1, y1, x2, y2) in [(0, 0, 0.20, L), (0, 0, 2.20, 0.20), (0, L - 0.20, 2.20, L), (1.25, 0.20, 1.45, L - 0.20)]:
    s2.rect(p, x1, y1, x2, y2, "cut")
# roof slab strip (above, shown with finish) and edge beam
s2.rect(p, 0.20, 0.20, 0.90, L - 0.20, "fin")
s2.rect(p, 0.24, 1.70, 0.81, 2.30, "ss")
s2.rect(p, 0.30, 1.75, 0.75, 2.25, "fin")
s2.line(p, 0.75, 0.20, 0.75, 1.70, "hid"); s2.line(p, 0.75, 2.30, 0.75, L - 0.20, "hid")
a1, b1 = p.p(1.075, 1.40); s2.t(a1, b1 + 0.6, "คานซอย 150", 1.6, "middle")
a1, b1 = p.p(1.075, 2.60); s2.t(a1, b1 + 0.6, "คานซอย 150", 1.6, "middle")
a1, b1 = p.p(0.70, 0.60); s2.t(a1, b1, "คานขอบ 150×350", 1.7, "end", rot=-90)
a1, b1 = p.p(0.55, 2.0); s2.t(a1, b1 - 1, "MH", 2.4, "middle", weight=700); s2.t(a1, b1 + 2.6, "550×600", 1.9, "middle")
# gutter gravel
s2.rect(p, 0.90, 0.20, 1.25, L - 0.20, "gravel")
for yr in (1.40, 2.60):
    s2.rect(p, 0.90, yr - 0.075, 1.25, yr + 0.075, "hid")
    s2.rect(p, 0.905, yr - 0.07, 1.245, yr + 0.07, "ribf")
    a1, b1 = p.p(1.075, yr); s2.t(a1, b1 + 0.6, "คานซอย", 1.6, "middle")
# glass line
s2.rect(p, 1.3212, 0.20, 1.3388, L - 0.20, "glass")
s2.line(p, 1.30, 0.20, 1.30, L - 0.20, "hid"); s2.line(p, 1.36, 0.20, 1.36, L - 0.20, "hid")
# hidden below: sump, tank inner faces
s2.rect(p, 0.20, 1.80, 0.60, 2.20, "hid")
s2.line(p, 0.60, 1.80, 0.20, 2.20, "hid"); s2.line(p, 0.20, 1.80, 0.60, 2.20, "hid")
s2.line(p, 0.90, 0.20, 0.90, L - 0.20, "th")
# penetrations
pen = [("P1", 0.0, 2.00, "W"), ("P2", 0.0, 3.30, "W"), ("P3", 0.0, 2.60, "W"), ("P5", 0.0, 1.20, "W"), ("P4", 1.45, 0.80, "E")]
for name, x, y, side in pen:
    if side == "W":
        s2.rect(p, -0.45, y - 0.04, 0.25, y + 0.04, "pipeh")
        a1, b1 = p.p(-0.47, y + (0.14 if name == 'P1' else 0)); s2.t(a1, b1 + 0.8, name, 2.2, "end", weight=700)
    else:
        s2.rect(p, 1.15, y - 0.03, 2.15, y + 0.03, "pipeh")
        a1, b1 = p.p(2.15, y); s2.t(a1 - 1, b1 - 1.6, name + " จาก Main drain", 2.0, "end", weight=700)
for (x, y, dy) in [(0.45, 1.30, 0.4), (0.45, 2.70, -0.4)]:
    a1, b1 = p.p(x, y); a2, b2 = p.p(x, y + dy)
    s2.add(f'<line x1="{f(a1)}" y1="{f(b1)}" x2="{f(a2)}" y2="{f(b2)}" class="wline" marker-end="url(#ar)"/>')
a1, b1 = p.p(0.62, 1.20); s2.t(a1, b1, "ลาด 1:100 (พื้นถัง)", 1.8, "start", "wlt")
# section cut line
y0 = 2.00
a1, b1 = p.p(-0.52, y0); a2, b2 = p.p(2.20, y0)
s2.add(f'<line x1="{f(a1)}" y1="{f(b1)}" x2="{f(a2)}" y2="{f(b2)}" class="cl"/>')
for xx in (a1, a2):
    s2.add(f'<path d="M{f(xx)},{f(b1)} l0,-6" stroke="#111" stroke-width="0.5" marker-end="url(#ar)"/>')
    s2.add(f'<circle cx="{f(xx)}" cy="{f(b1+4)}" r="3" class="bub"/>')
    s2.t(xx, b1 + 4.8, "S1", 2.0, "middle", weight=700)
# labels
a1, b1 = p.p(1.83, 2.9); s2.t(a1, b1, "สระว่ายน้ำ", 2.8, "middle", weight=700)
a1, b1 = p.p(1.83, 2.75); s2.t(a1, b1, "(ต่อเนื่อง)", 2.0, "middle", "mut")
a1, b1 = p.p(1.075, 3.2); s2.t(a1, b1, "รางกรวด", 2.0, "middle", rot=-90)
a1, b1 = p.p(1.33, 3.25); s2.t(a1 + 1.2, b1, "กระจก 8+8", 1.9, rot=-90)
a1, b1 = p.p(0.55, 3.0); s2.t(a1, b1, "พื้นฝาถัง", 2.0, "middle", rot=-90)
a1, b1 = p.p(0.40, 1.60); s2.t(a1, b1, "บ่อพัก", 1.8, "middle")
# dims
s2.dimh(p, [0.0, 0.20, 0.90, 1.25, 1.45], 4.42)
s2.dimv(p, -0.62, [0.0, 0.20, L - 0.20, L], ["200", "3600 *", "200"])
s2.dimv(p, 0.72, [0.20, 1.70], ["1500"]); s2.dimv(p, 0.72, [2.30, L - 0.20], ["1500"])
s2.t(30, 235, "แปลน SURGE TANK + รางกรวด", 3.6, weight=700)
s2.pl(30, 236.5, 130, 236.5, "th")
s2.t(32, 240.5, "มาตราส่วน 1:25", 2.1, cls="mut")
s2.t(32, 246, "* ความยาวภายใน 3,600 ประมาณจากความกว้างสระ ~4.00 ม.", 2.0, cls="red")
s2.t(32, 249.5, "  ต้องยืนยันจากแบบ/หน้างานก่อนสั่งกระจกและตะแกรง", 2.0, cls="red")
# legend
ly = 257
s2.t(32, ly, "สัญลักษณ์", 2.4, weight=700)
leg = [("cut", "คอนกรีตเสริมเหล็ก (ตัด)"), ("gravel", "กรวดบนตะแกรง"), ("glass", "กระจกขอบล้น"),
       ("water", "น้ำ"), ("fin", "พื้นสำเร็จ / ฝาบ่อ")]
for i, (c, t) in enumerate(leg):
    xx = 32 + (i % 3) * 34; yy = ly + 3 + (i // 3) * 6
    s2.prect(xx, yy, 6, 4, c); s2.t(xx + 8, yy + 3.2, t, 1.9)
s2.pl(32, ly + 17, 40, ly + 17, "hid"); s2.t(42, ly + 18, "ซ่อน / ใต้พื้น", 1.9)
s2.pl(66, ly + 17, 74, ly + 17, "mem"); s2.t(76, ly + 18, "ชั้นกันซึม", 1.9)

# ---- tables on right side of sheet 2 ----
def table(sh, x, y, title, cols, rows, widths, fs=2.0, rh=4.6):
    sh.t(x, y, title, 3.0, weight=700); y += 2.5
    W = sum(widths)
    sh.add(f'<rect x="{f(x)}" y="{f(y)}" width="{f(W)}" height="{rh}" class="band"/>')
    cx = x
    for c, w in zip(cols, widths):
        sh.t(cx + 1.5, y + rh - 1.4, c, fs, weight=700); cx += w
    sh.pl(x, y, x + W, y, "tbl")
    y += rh; sh.pl(x, y, x + W, y, "tbl")
    for r in rows:
        cx = x
        for c, w in zip(r, widths):
            sh.t(cx + 1.5, y + rh - 1.4, c, fs, cls="red" if c.startswith("!") else "tx"); cx += w
        y += rh; sh.pl(x, y, x + W, y, "dm")
    sh.pl(x, y, x + W, y, "tbl")
    return y

TX = 158
y = 20
y = table(s2, TX, y, "ตารางระดับ (LEVEL SCHEDULE)", ["ระดับ (ม.)", "ตำแหน่ง", "หมายเหตุ"], [
    ["±0.00", "ผิวลาน / ขอบรางฝั่งลาน / ฝาบ่อ", "อ้างอิงแบบสถาปัตย์"],
    ["−0.02", "ขอบบนกระจก = ระดับน้ำสระ", "ความคลาดเคลื่อน ±1.5 มม."],
    ["−0.20", "ผิวบนกรวด", ""],
    ["−0.25", "หัวผนังสระ คสล. (ร่องกระจก)", ""],
    ["−0.30", "ผิวบนตะแกรง FRP", ""],
    ["−0.45", "EOF ท้องท่อล้นฉุกเฉิน", ""],
    ["−0.55", "HWL น้ำในถังเมื่อปั๊มหยุด", "น้ำไหลกลับจากราง"],
    ["−0.90 / −1.00", "เติมน้ำ OFF / ON", "Level switch"],
    ["−1.10", "LLC ตัดปั๊ม  ·  TOS พื้นสระ", ""],
    ["−1.35", "พื้นสำเร็จถัง (ลาด 1:100)", ""],
    ["−1.40", "TOS พื้นถัง", "! เปลี่ยนจาก −1.10"],
    ["−1.60 / −1.80", "ก้นบ่อพัก / BOS ใต้บ่อพัก", "! รอวิศวกรโครงสร้าง"],
], [22, 48, 36])

y += 9
y = table(s2, TX, y, "ท่อและช่องเปิด (PENETRATIONS)", ["รหัส", "รายการ", "ขนาด", "ระดับ CL", "ผนัง"], [
    ["P1", "ท่อดูดปั๊ม (จากบ่อพัก)", "ø75 (2½\")", "−1.50", "ผนังนอก"],
    ["P2", "ท่อล้นฉุกเฉิน + flap valve", "ø100 (4\")", "inv −0.45", "ผนังนอก"],
    ["P3", "ท่อเติมน้ำ + ลูกลอย/โซลินอยด์", "ø20 (¾\")", "−0.28", "ผนังนอก"],
    ["P4", "Main drain จากสระ", "ø63 (2\")", "−1.20", "ผนังกั้นสระ"],
    ["P5", "Conduit level switch", "ø25", "−0.28", "ผนังนอก"],
], [10, 44, 18, 16, 18])
s2.t(TX, y + 4, "ทุกจุดใช้ Sleeve + Puddle flange ฝังก่อนเทคอนกรีต ห้ามเจาะภายหลัง", 2.0, cls="red")

y += 13
y = table(s2, TX, y, "ตรวจปริมาตร SURGE TANK", ["รายการ", "การคำนวณ", "ปริมาตร (ม³)"], [
    ["ปริมาตรรวม (พื้น → EOF)", "1.05 × 3.60 × 0.90", "3.40"],
    ["ปริมาตรใช้งาน (LLC → EOF)", "1.05 × 3.60 × 0.65", "2.46"],
    ["ความต้องการ: คนลงสระ 6 คน", "6 × 0.075", "0.45"],
    ["ความต้องการ: น้ำไหลกลับจากราง/ผิวกระจก", "ประมาณ", "0.30"],
    ["ความต้องการ: ฝน 50 มม. บนสระ ~32 ม²", "0.05 × 32", "1.60"],
    ["รวมความต้องการ", "", "2.35 ≤ 2.46 ผ่าน"],
], [52, 32, 22])
s2.t(TX, y + 4, "ถ้าคงพื้นถังที่ −1.10 ตามแบบเดิม: ปริมาตรใช้งานเหลือ ≈1.6 ม³ ไม่พอ ต้องขยายถังแทน", 2.0, cls="red")

# right column 2 (x 270-326): change list + QA sequence
CX = 272
s2.t(CX, 20, "ข้อเสนอเปลี่ยนจากแบบ REV.12", 2.9, weight=700)
s2.pl(CX, 21.5, 326, 21.5, "th")
chg = [
    "1. ตัดผนังลาดในถังออก ให้รางกรวดเปิดลงถังโดยตรง ไม่ต้องเดินท่อจากราง",
    "2. ลดพื้นถังเป็น TOS −1.40 (+บ่อพัก) ให้ได้ปริมาตรใช้งาน ≥2.4 ม³",
    "3. เพิ่มท่อล้นฉุกเฉิน, level switch 3 ระดับ, ระบบเติมน้ำที่ถัง",
    "5. เพิ่มคานขอบ 150×350 + คานซอย @1.20 ข้ามราง ใต้ตะแกรงเปิดลงถัง",
    "4. ท่อ ø2\" ในแผ่น 8 ใช้เป็น Main drain (P4) ยืนยันกับผู้ออกแบบระบบ",
]
yy = 27
for c in chg:
    for i, ln in enumerate(wrap(c, 36)):
        s2.t(CX, yy, ln, 2.0); yy += 2.9
    yy += 1
yy += 3
s2.t(CX, yy, "ต้องยืนยันก่อนก่อสร้าง", 2.9, weight=700, cls="red"); yy += 1.5
s2.pl(CX, yy, 326, yy, "th"); yy += 5
hold = [
    "ความกว้างสระจริง / ความยาวถัง",
    "สี่เหลี่ยมกลางสระในแผ่น 52 (เสา หรือ ตอม่อใต้พื้น)",
    "เหล็กเสริมพื้นถังที่ลดระดับ + แรงยก (น้ำใต้ดินสูง)",
    "อัตราไหลปั๊มน้ำล้นต่อเมตรขอบ (ผู้ออกแบบระบบ)",
    "ระดับปั๊มในห้องเครื่อง (flooded suction / self-priming)",
]
for h in hold:
    for i, ln in enumerate(wrap("□ " + h, 36)):
        s2.t(CX, yy, ln, 2.0); yy += 2.9
    yy += 0.8
yy += 4
s2.t(CX, yy, "ลำดับงานและจุดตรวจ (QA)", 2.9, weight=700); yy += 1.5
s2.pl(CX, yy, 326, yy, "th"); yy += 5
qa = [
    "1. ฝัง sleeve, waterstop, ร่องกระจก ก่อนเท — ถ่ายรูปก่อนเท",
    "2. Ponding test สระ+ถัง 72 ชม. ระดับน้ำลดไม่เกิน 3 มม.",
    "3. ทากันซึม ต่อเนื่องเข้าร่องกระจก",
    "4. ติด U-channel ปรับระดับเลเซอร์ ±1.5 มม. แล้วอัด grout",
    "5. ติดกระจก บนยางรอง จัดระดับขอบบน",
    "6. เปิดปั๊มทดสอบน้ำล้น 24 ชม. ตรวจแผ่นน้ำต่อเนื่องทั้งแนว",
    "7. ยาแนวซิลิโคน → ติดเหล็กฉาก → ตะแกรง → โรยกรวด",
    "8. ทดสอบ level switch / ท่อล้น / ระบบเติมน้ำ",
]
for q in qa:
    for i, ln in enumerate(wrap(q, 36)):
        s2.t(CX, yy, ln, 2.0); yy += 2.9
    yy += 0.8
title_block(s2, "SD-02", ["SURGE TANK & ขอบกระจกน้ำล้น", "แปลน ตารางระดับ ท่อ และปริมาตร"], "1:25 (กระดาษ A3)",
            ["ใช้ร่วมกับ SD-01", "ตรวจขนาดจริงกับแบบ REV.12", "ขนาดเป็น มม. เว้นแต่ระบุ"])

open(os.path.join(OUT, "sd01.svg"), "w").write(s1.svg("SD-01 Section S-S1 and Detail A"))
open(os.path.join(OUT, "sd02.svg"), "w").write(s2.svg("SD-02 Plan and schedules"))
print("ok")
