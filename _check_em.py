import re
import zipfile
from pathlib import Path
from collections import Counter

study = Path(r"D:\Document\geogebra_related\study")

def load_xml(path):
    with zipfile.ZipFile(path) as z:
        return z.read("geogebra.xml").decode("utf-8"), z.namelist()

# EM file
em = None
for p in study.glob("*.ggb"):
    if 13000 < p.stat().st_size < 16000:
        em = p
        break
work = study / "定滑轮受力演示.ggb"
if not work.exists():
    for p in study.glob("*.ggb"):
        if 50000 < p.stat().st_size < 60000:
            work = p
            break

em_xml, em_files = load_xml(em)
work_xml, work_files = load_xml(work)

out = []
out.append(f"EM: {em.name} files={em_files}")
out.append(f"WORK: {work.name} files={work_files}")

# duplicate labels
labels = re.findall(r'label="([^"]+)"', em_xml)
cnt = Counter(labels)
dups = [k for k,v in cnt.items() if v > 1]
out.append(f"duplicate labels ({len(dups)}): {dups[:30]}")

# check O point - how many element type point label O
for lab in ["O", "O1", "S", "t"]:
    n = len(re.findall(rf'<element type="[^"]+" label="{lab}"', em_xml))
    out.append(f"element count {lab}: {n}")

# spline/curve structure in working file
for pat in ["Spline", "Point", "type=\"curve\""]:
    out.append(f"EM has {pat}: {pat in em_xml}")
    out.append(f"WORK has {pat}: {pat in work_xml}")

# sample spline from working
m = re.search(r'<command name="Spline">.*?</command>', work_xml, re.S)
out.append("work spline sample:\n" + (m.group(0)[:500] if m else "none"))

m = re.search(r'<command name="Spline">.*?</command>', em_xml, re.S)
out.append("em spline sample:\n" + (m.group(0)[:800] if m else "none"))

m = re.search(r'<command name="Point">\s*<input a0="[^"]+" a1="t"/>.*?</command>', em_xml, re.S)
out.append("em point-on-path:\n" + (m.group(0)[:400] if m else "none"))

# write full em xml for inspection
(study / "_em_debug.xml").write_text(em_xml, encoding="utf-8")
(study / "_em_check.txt").write_text("\n".join(out), encoding="utf-8")
print("done", em.name)
