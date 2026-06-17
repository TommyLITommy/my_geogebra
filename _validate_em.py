import re
import zipfile
from pathlib import Path

study = Path(__file__).parent
ggb = study / "电磁场粒子运动.ggb"
xml = zipfile.ZipFile(ggb).read("geogebra.xml").decode("utf-8")
(study / "_em_debug.xml").write_text(xml, encoding="utf-8")

checks = []
checks.append(("has Spline", "Spline" in xml))
checks.append(("has Polyline", "Polyline" in xml))
checks.append(("conic has matrix", 'type="conic"' in xml and "<matrix " in xml))
checks.append(("conic has eigenvectors", "<eigenvectors" in xml))
checks.append(("invalid label x_-2", 'label="x_-' in xml))
checks.append(("Pt_red has coords", bool(re.search(r'label="Pt_red"[\s\S]*?<coords', xml))))
checks.append(("uses template gui", "<perspectives>" in xml))
checks.append(("zip files", zipfile.ZipFile(ggb).namelist()))

bad_conics = re.findall(
    r'<element type="conic" label="[^"]+">(?:(?!</element>).)*</element>',
    xml,
    re.S,
)
incomplete = [c for c in bad_conics if "<matrix" not in c]
checks.append(("incomplete conics", len(incomplete)))

for name, val in checks:
    print(f"{name}: {val}")
