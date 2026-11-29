import subprocess
import os
from pathlib import Path

html = Path(r"C:\Users\vu.hoang\.gemini\antigravity\scratch\Research\authentic_leadership_followership_master_guide.html")
pdf = Path(r"C:\Users\vu.hoang\.gemini\antigravity\scratch\Research\authentic_leadership_followership_master_guide.pdf")
edge = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")

if not edge.exists():
    edge = Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe")

cmd = [
    str(edge),
    "--headless",
    "--disable-gpu",
    "--no-pdf-header-footer",
    f"--print-to-pdf={pdf}",
    str(html)
]

print(f"Exporting PDF using Edge...")
res = subprocess.run(cmd, capture_output=True, text=True)
if pdf.exists():
    print(f"SUCCESS: {pdf.name} generated successfully ({pdf.stat().st_size} bytes)")
else:
    print(f"FAILED: stderr={res.stderr}")
