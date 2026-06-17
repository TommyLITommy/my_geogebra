"""Quick inspect GeoGebra ggb xml for command patterns."""
import io
import re
import sys
import zipfile
from urllib.request import urlopen

def inspect(url_or_path: str, patterns: list[str]) -> None:
    if url_or_path.startswith("http"):
        raw = urlopen(url_or_path, timeout=30).read()
        z = zipfile.ZipFile(io.BytesIO(raw))
    else:
        z = zipfile.ZipFile(url_or_path)
    x = z.read("geogebra.xml").decode("utf-8")
    print(f"=== {url_or_path} ({len(x)} chars) ===")
    print("files:", z.namelist())
    for pat in patterns:
        print(f"  {pat!r}: {pat in x}")
    for name in ["Spline", "Polyline", "Circle", "CircularArc", "Locus"]:
        m = re.search(
            rf'<command name="{name}">.*?</element>',
            x,
            re.S,
        )
        if m:
            print(f"\n--- sample {name} ---\n{m.group(0)[:2500]}\n")

if __name__ == "__main__":
    patterns = ["Spline", "Polyline", "type=\"curve\"", "type=\"conic\""]
    for arg in sys.argv[1:]:
        inspect(arg, patterns)
