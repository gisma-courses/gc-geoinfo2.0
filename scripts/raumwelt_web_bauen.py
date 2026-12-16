#!/usr/bin/env python3
"""Build standalone NetLogo Web pages from the checked-in offline runtime.

No website access is required. The exported Hill Climbing page supplies the
NetLogo Web runtime/compiler, with its original third-party license notices.
Only the embedded native model, title and optional analytics are replaced.
Run raumwelt_bauen.py first if code, widgets or Info text have changed.
"""
from pathlib import Path
import re

FOLDER = Path(__file__).resolve().parents[1] / "content/raumkonstruktion/modelle"


def build():
    template = (FOLDER / "hill-climbing.html").read_text()
    pattern = r'(<script\b[^>]*id="nlogo-code"[^>]*>).*?(</script>)'
    if len(re.findall(pattern, template, re.S)) != 1:
        raise ValueError("Expected one native NetLogo model in the offline template")
    files = [
        "hill-climbing.nlogox", "segregation.nlogox", "raumwelt.nlogox",
        "Fire-Simulation-1.nlogo", "Fire2.nlogo", "sugarscape-vermoegensverteilung.nlogo",
    ]
    for filename in files:
        native_model = FOLDER / filename
        name = native_model.stem
        source = native_model.read_text()
        if "</script" in source.lower():
            raise ValueError("Native model contains a script terminator")

        def replace_model(match):
            opening = re.sub(r'data-filename="[^"]*"', 'data-filename="' + name + '"', match[1])
            return opening + source + match[2]

        output = re.sub(pattern, replace_model, template, flags=re.S)
        output = re.sub(r'<script>\s*const params = new URLSearchParams.*?</script>', "", output, count=1, flags=re.S)
        output = re.sub(r"<title>.*?</title>", "<title>NetLogo: " + name + "</title>", output, count=1)
        (FOLDER / (name + ".html")).write_text(output)
        print("Erzeugt:", name + ".html")


if __name__ == "__main__":
    build()
