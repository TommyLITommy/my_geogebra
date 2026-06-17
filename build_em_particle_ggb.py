"""Build a high-school EM-field particle trajectory demo .ggb (Jiulongpo Q15 style)."""

from __future__ import annotations

import io
import math
import re
import zipfile
from pathlib import Path
from urllib.request import urlopen

OUTPUT = Path(__file__).with_name("电磁场粒子运动.ggb")
# Verified 2D classic template (same bundle as pulley/collision demos)
TEMPLATE_URL = (
    "https://www.geogebra.org/material/download/format/file/id/zp3n6ejf"
)

R = 1.0
R2 = 2.0 * R
X_E0 = -2.5
X_E1 = 0.0
Y_E_TOP = 0.75
Y_E_BOT = -0.75
O1 = (0.0, -R)
O = (0.0, 0.0)
LANDING = {
    "red": (0.54, 0.0),
    "green": (1.55, 0.0),
    "blue": (3.46, 0.0),
}
EXIT_Y = {"red": 0.48, "green": 0.0, "blue": -0.48}


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def _parabola_phase(x0: float, x1: float, y0: float, y1: float, n: int = 24) -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    for i in range(n + 1):
        t = i / n
        x = _lerp(x0, x1, t)
        y = y0 + (y1 - y0) * t * t
        pts.append((x, y))
    return pts


def _line_phase(p0: tuple[float, float], p1: tuple[float, float], n: int = 12) -> list[tuple[float, float]]:
    return [(_lerp(p0[0], p1[0], i / n), _lerp(p0[1], p1[1], i / n)) for i in range(n + 1)]


def _circle_hit(p0: tuple[float, float], p1: tuple[float, float], center: tuple[float, float], radius: float) -> tuple[float, float]:
  cx, cy = center
  x0, y0 = p0
  dx, dy = p1[0] - x0, p1[1] - y0
  if abs(dx) < 1e-9 and abs(dy) < 1e-9:
    return p0
  # Ray from p0 toward p1
  best = None
  best_t = 1e9
  for t in [i / 200 for i in range(1, 201)]:
    x, y = x0 + dx * t, y0 + dy * t
    d = math.hypot(x - cx, y - cy)
    if abs(d - radius) < 0.03 and t < best_t:
      best_t = t
      best = (x, y)
  return best if best else p1


def _arc_on_circle(center: tuple[float, float], radius: float, start: tuple[float, float], end: tuple[float, float], n: int = 28) -> list[tuple[float, float]]:
    cx, cy = center
    a0 = math.atan2(start[1] - cy, start[0] - cx)
    a1 = math.atan2(end[1] - cy, end[0] - cx)
    while a1 < a0:
        a1 += 2 * math.pi
    if a1 - a0 > math.pi:
        a1 -= 2 * math.pi
        while a1 < a0:
            a1 += 2 * math.pi
    return [
        (cx + radius * math.cos(_lerp(a0, a1, i / n)), cy + radius * math.sin(_lerp(a0, a1, i / n)))
        for i in range(n + 1)
    ]


def _upper_semicircle(start: tuple[float, float], end: tuple[float, float], radius: float, n: int = 40) -> list[tuple[float, float]]:
    xa = end[0] - start[0]
    mid = (start[0] + end[0]) / 2
    h = math.sqrt(max(radius * radius - (xa / 2) ** 2, 0.01))
    cx, cy = mid, h
    a0 = math.atan2(start[1] - cy, start[0] - cx)
    a1 = math.atan2(end[1] - cy, end[0] - cx)
    if a1 > a0:
        a1 -= 2 * math.pi
    return [
        (cx + radius * math.cos(_lerp(a0, a1, i / n)), cy + radius * math.sin(_lerp(a0, a1, i / n)))
        for i in range(n + 1)
    ]


def build_trajectory(color: str) -> list[tuple[float, float]]:
    y_exit = EXIT_Y[color]
    land = LANDING[color]
    start = (X_E0, 0.0)
    pts: list[tuple[float, float]] = []
    pts += _parabola_phase(X_E0, X_E1, 0.0, y_exit)
    exit_pt = (X_E1, y_exit)
    if color == "green":
        entry = O
    else:
        probe = (exit_pt[0] + 1.2, exit_pt[1] + (0.15 if color == "red" else -0.15))
        entry = _circle_hit(exit_pt, probe, O1, R)
    pts += _line_phase(exit_pt, entry)[1:]
    if color != "green" or math.hypot(entry[0] - O[0], entry[1] - O[1]) > 0.05:
        pts += _arc_on_circle(O1, R, entry, O)[1:]
    pts += _upper_semicircle(O, land, R2)[1:]
    return pts


def _xml_point(label: str, x: float, y: float, *, show: bool = False, fixed: bool = True, size: int = 3) -> str:
    show_s = "true" if show else "false"
    fixed_s = "true" if fixed else "false"
    return f"""<element type="point" label="{label}">
\t<show object="{show_s}" label="false"/>
\t<objColor r="0" g="0" b="0" alpha="0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="{fixed_s}"/>
\t<coords x="{x}" y="{y}" z="1"/>
\t<pointSize val="{size}"/>
\t<pointStyle val="0"/>
</element>"""


def _circle_matrix(cx: float, cy: float, radius: float) -> tuple[float, float, float, float, float, float]:
    # x² + y² - 2cx·x - 2cy·y + (cx² + cy² - r²) = 0
    return (1.0, 1.0, cx * cx + cy * cy - radius * radius, 0.0, -2.0 * cx, -2.0 * cy)


def _xml_conic(
    label: str,
    cx: float,
    cy: float,
    radius: float,
    *,
    color: tuple[int, int, int],
    thickness: int = 2,
    line_type: int = 0,
) -> str:
    a0, a1, a2, a3, a4, a5 = _circle_matrix(cx, cy, radius)
    r, g, b = color
    return f"""<element type="conic" label="{label}">
\t<show object="true" label="false"/>
\t<objColor r="{r}" g="{g}" b="{b}" alpha="0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<lineStyle thickness="{thickness}" type="{line_type}" typeHidden="1"/>
\t<eigenvectors x0="1" y0="0" z0="1.0" x1="0" y1="1" z1="1.0"/>
\t<matrix A0="{a0}" A1="{a1}" A2="{a2}" A3="{a3}" A4="{a4}" A5="{a5}"/>
\t<eqnStyle style="specific"/>
</element>"""


def _xml_polyline(
    path_label: str,
    point_labels: list[str],
    color: tuple[int, int, int],
    width: int = 4,
    condition: str = "",
) -> str:
    plist = "{" + ",".join(point_labels) + "}"
    cond = f'\n\t<condition showObject="{condition}"/>' if condition else ""
    r, g, b = color
    return f"""<command name="Polyline">
\t<input a0="{plist}"/>
\t<output a0="{path_label}"/>
</command>
<element type="polyline" label="{path_label}">
\t<show object="true" label="false"/>
\t<objColor r="{r}" g="{g}" b="{b}" alpha="0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>{cond}
\t<lineStyle thickness="{width}" type="0" typeHidden="1"/>
</element>"""


def _xml_point_on_path(
    label: str,
    path: str,
    x: float,
    y: float,
    color: tuple[int, int, int],
    condition: str,
) -> str:
    r, g, b = color
    return f"""<command name="Point">
\t<input a0="{path}" a1="t"/>
\t<output a0="{label}"/>
</command>
<element type="point" label="{label}">
\t<show object="true" label="false"/>
\t<condition showObject="{condition}"/>
\t<objColor r="{r}" g="{g}" b="{b}" alpha="0"/>
\t<layer val="1"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<coords x="{x}" y="{y}" z="1"/>
\t<pointSize val="7"/>
\t<pointStyle val="0"/>
</element>"""


def build_construction_xml() -> str:
    trajectories = {
        "red": (build_trajectory("red"), (255, 0, 0), "tr1"),
        "green": (build_trajectory("green"), (0, 153, 0), "tr2"),
        "blue": (build_trajectory("blue"), (0, 0, 255), "tr3"),
    }

    parts: list[str] = []
    path_labels: dict[str, str] = {}

    # --- time slider ---
    parts.append("""<expression label="t" exp="0"/>
<element type="numeric" label="t">
\t<value val="0"/>
\t<show object="true" label="true"/>
\t<objColor r="0" g="0" b="0" alpha="0.1"/>
\t<layer val="0"/>
\t<labelMode val="3"/>
\t<slider min="0" max="1" absoluteScreenLocation="true" width="180" x="40" y="30" fixed="true" horizontal="true" showAlgebra="true"/>
\t<lineStyle thickness="10" type="0" typeHidden="1"/>
\t<animation step="0.002" speed="1" type="0" playing="false"/>
\t<caption val="t"/>
</element>""")

    # --- checkboxes ---
    for lab, cap, ox, oy in [
        ("tr1", "轨迹1", 40, 110),
        ("tr2", "轨迹2", 40, 140),
        ("tr3", "轨迹3", 40, 170),
    ]:
        parts.append(f"""<element type="boolean" label="{lab}">
\t<value val="true"/>
\t<show object="true" label="true"/>
\t<objColor r="0" g="0" b="0" alpha="0"/>
\t<layer val="0"/>
\t<labelOffset x="{ox}" y="{oy}"/>
\t<labelMode val="0"/>
\t<checkbox fixed="true"/>
\t<caption val="{cap}"/>
</element>""")

    # --- buttons ---
    parts.append("""<element type="button" label="btnStart">
\t<show object="true" label="true"/>
\t<objColor r="102" g="51" b="153" alpha="0"/>
\t<layer val="0"/>
\t<labelOffset x="40" y="70"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<ggbscript val="StartAnimation[t,true]"/>
\t<caption val="启动"/>
</element>
<element type="button" label="btnReset">
\t<show object="true" label="true"/>
\t<objColor r="102" g="51" b="153" alpha="0"/>
\t<layer val="0"/>
\t<labelOffset x="110" y="70"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<ggbscript val="t=0&#xa;StartAnimation[t,false]"/>
\t<caption val="复位"/>
</element>""")

    # --- axis frame points ---
    parts.append(_xml_point("Ax1", -3.2, 0))
    parts.append(_xml_point("Ax2", 4.5, 0))
    parts.append(_xml_point("Ay1", 0, -1.5))
    parts.append(_xml_point("Ay2", 0, 4.2))
    parts.append("""<command name="Segment"><input a0="Ax1" a1="Ax2"/><output a0="xAxis"/></command>
<element type="segment" label="xAxis"><show object="true" label="false"/><objColor r="0" g="0" b="0" alpha="0"/><lineStyle thickness="2" type="0" typeHidden="1"/></element>
<command name="Segment"><input a0="Ay1" a1="Ay2"/><output a0="yAxis"/></command>
<element type="segment" label="yAxis"><show object="true" label="false"/><objColor r="0" g="0" b="0" alpha="0"/><lineStyle thickness="2" type="0" typeHidden="1"/></element>""")

    # --- electric field region P P1 Q1 Q ---
    for lab, x, y in [
        ("P", X_E0, Y_E_TOP),
        ("P1", X_E1, Y_E_TOP),
        ("Q1", X_E1, Y_E_BOT),
        ("Q", X_E0, Y_E_BOT),
        ("O", 0, 0),
        ("O1", 0, -R),
    ]:
        parts.append(_xml_point(lab, x, y, show=(lab in {"O", "O1"})))

    parts.append("""<command name="Polygon"><input a0="P" a1="P1" a2="Q1" a3="Q"/><output a0="eField"/></command>
<element type="polygon" label="eField">
\t<show object="true" label="false"/>
\t<objColor r="220" g="240" b="220" alpha="0.15"/>
\t<layer val="0"/>
\t<lineStyle thickness="1" type="0" typeHidden="1"/>
</element>""")

    # E-field arrows (downward)
    for i, x in enumerate([-2.0, -1.2, -0.4]):
        ya, yb = 0.35, -0.35
        pa, pb = f"Ea{i}a", f"Ea{i}b"
        parts.append(_xml_point(pa, x, ya))
        parts.append(_xml_point(pb, x, yb))
        parts.append(f"""<command name="Segment"><input a0="{pa}" a1="{pb}"/><output a0="Earr{i}"/></command>
<element type="segment" label="Earr{i}"><show object="true" label="false"/><objColor r="0" g="153" b="0" alpha="0"/><lineStyle thickness="2" type="0" typeHidden="1"/></element>""")

    # circular magnetic field I
    parts.append(f"""<command name="Circle"><input a0="O1" a1="{R}"/><output a0="cB1"/></command>
{_xml_conic("cB1", O1[0], O1[1], R, color=(120, 120, 120), thickness=2)}""")

    # dots inside circle B I
    for ang in range(0, 360, 30):
        rad = math.radians(ang)
        x = O1[0] + 0.65 * R * math.cos(rad)
        y = O1[1] + 0.65 * R * math.sin(rad)
        lab = f"d{ang}"
        parts.append(_xml_point(lab, x, y, size=2))
        parts.append(f"""<expression label="txt{ang}" exp="&quot;·&quot;"/>
<element type="text" label="txt{ang}"><show object="true" label="false"/><fixed val="true"/><font size="8"/><startPoint exp="{lab}"/></element>""")

    # B field II crosses (y>0)
    for xi in range(-2, 5):
        for yi in range(1, 5):
            x, y = xi * 0.9, yi * 0.85
            if y <= 0:
                continue
            lab = f"Bx{xi}y{yi}"
            parts.append(f"""<expression label="{lab}" exp="&quot;×&quot;"/>
<element type="text" label="{lab}"><show object="true" label="false"/><fixed val="true"/><objColor r="0" g="130" b="0" alpha="0"/><font size="9"/><startPoint exp="({x},{y})"/></element>""")

    # landing points a, b, J
    for lab, pt in [("a", LANDING["red"]), ("b", LANDING["green"]), ("J", LANDING["blue"])]:
        parts.append(_xml_point(lab, pt[0], pt[1], show=True, size=4))

    parts.append("""<command name="Segment"><input a0="a" a1="b"/><output a0="recv"/></command>
<element type="segment" label="recv">
\t<show object="true" label="false"/>
\t<objColor r="0" g="0" b="0" alpha="0"/>
\t<layer val="0"/>
\t<lineStyle thickness="6" type="0" typeHidden="1"/>
</element>""")

    # dashed guide arcs for upper semicircles
    for name, land in [("red", LANDING["red"]), ("green", LANDING["green"]), ("blue", LANDING["blue"])]:
        xa = land[0]
        mid = xa / 2
        h = math.sqrt(R2 * R2 - (xa / 2) ** 2)
        clab = f"C_{name}"
        glab = f"g{name}"
        parts.append(_xml_point(clab, mid, h, show=False))
        col = {"red": (255, 0, 0), "green": (0, 153, 0), "blue": (0, 0, 255)}[name]
        parts.append(f"""<command name="Circle"><input a0="{clab}" a1="{R2}"/><output a0="{glab}"/></command>
{_xml_conic(glab, mid, h, R2, color=col, thickness=1, line_type=2)}""")

    # trajectories
    for name, (pts, color, tr) in trajectories.items():
        point_labels = []
        for i, (x, y) in enumerate(pts):
            plab = f"{name}_{i}"
            point_labels.append(plab)
            parts.append(_xml_point(plab, x, y))
        path = f"path_{name}"
        path_labels[name] = path
        parts.append(_xml_polyline(path, point_labels, color, condition=tr))
        x0, y0 = pts[0]
        parts.append(_xml_point_on_path(f"Pt_{name}", path, x0, y0, color, tr))

    parts.append(_xml_point("S", X_E0, 0, show=True, size=5))

    # labels
    parts.append("""<expression label="title" exp="&quot;九龙坡区高2025届学业质量调研抽测（第一次）第15题第3小问&quot;"/>
<element type="text" label="title">
\t<show object="true" label="false"/>
\t<objColor r="255" g="0" b="0" alpha="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.4" size="7" style="1"/>
\t<absoluteScreenLocation x="280" y="18"/>
</element>""")

    for plab in ["P", "P1", "Q", "Q1", "O", "O1", "a", "b", "J"]:
        parts.append(f"""<expression label="lbl{plab}" exp="&quot;{plab.replace('1','₁')}&quot;"/>
<element type="text" label="lbl{plab}"><show object="true" label="false"/><fixed val="true"/><startPoint exp="{plab}"/><labelOffset x="6" y="6"/></element>""")

    parts.append("""<expression label="lS" exp="&quot;粒子源&quot;"/>
<element type="text" label="lS"><show object="true" label="false"/><fixed val="true"/><startPoint exp="S"/><labelOffset x="-28" y="-18"/></element>
<expression label="lB2hint" exp="&quot;BⅡ（垂直纸面向里）&quot;"/>
<element type="text" label="lB2hint"><show object="true" label="false"/><objColor r="0" g="120" b="0" alpha="0"/><fixed val="true"/><startPoint exp="(2.5, 3.2)"/></element>
<expression label="lB1hint" exp="&quot;BⅠ（垂直纸面向外）&quot;"/>
<element type="text" label="lB1hint"><show object="true" label="false"/><objColor r="80" g="80" b="80" alpha="0"/><fixed val="true"/><startPoint exp="(0.6, -1.6)"/></element>""")

    body = "\n".join(parts)
    return body


def customize_xml(template_xml: str, construction_body: str) -> str:
    xml = re.sub(
        r'<construction title="[^"]*"[^>]*>.*?</construction>',
        f'<construction title="电磁场粒子运动" author="" date="">\n{construction_body}\n</construction>',
        template_xml,
        count=1,
        flags=re.DOTALL,
    )
    xml = re.sub(
        r'<coordSystem[^>]*/>',
        '<coordSystem xZero="520" yZero="360" scale="85" yscale="85"/>',
        xml,
        count=1,
    )
    xml = re.sub(
        r'<size\s+width="[^"]*"\s+height="[^"]*"/>',
        '<size width="1280" height="720"/>',
        xml,
        count=1,
    )
    xml = re.sub(
        r'<window width="[^"]*" height="[^"]*"\s*/>',
        '<window width="1280" height="720" />',
        xml,
        count=1,
    )
    xml = xml.replace(
        '<toolbar show="true"',
        '<toolbar show="false"',
        1,
    )
    xml = xml.replace(
        '<input show="true" cmd="true" top="false" />',
        '<input show="false" cmd="false" top="algebra" />',
        1,
    )
    return xml


def build_ggb(output_path: Path) -> None:
    raw = urlopen(TEMPLATE_URL, timeout=30).read()
    with zipfile.ZipFile(io.BytesIO(raw), "r") as template:
        files = {name: template.read(name) for name in template.namelist()}
        xml = files["geogebra.xml"].decode("utf-8")
        files["geogebra.xml"] = customize_xml(
            xml, build_construction_xml()
        ).encode("utf-8")

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    output_path.write_bytes(buffer.getvalue())


def main() -> None:
    build_ggb(OUTPUT)
    print(f"Created: {OUTPUT}")
    print(f"Size: {OUTPUT.stat().st_size} bytes")


if __name__ == "__main__":
    main()
