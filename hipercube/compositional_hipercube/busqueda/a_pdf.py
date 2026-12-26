"""Convierte un .md a PDF con pandoc y Chromium. Uso: python3 busqueda/a_pdf.py entrada.md salida.pdf"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

CSS = """@page{size:A4;margin:15mm 15mm}
body{font:10pt/1.4 'Helvetica Neue',Arial,'Liberation Sans',sans-serif;color:#1c1c1c;max-width:none;margin:0;padding:0}
h1{font-size:18pt;margin:0 0 4pt}h2{font-size:13pt;margin:16pt 0 5pt;border-bottom:1px solid #ccc;padding-bottom:2pt}
h3{font-size:11pt;margin:11pt 0 3pt}h1,h2,h3{break-after:avoid;line-height:1.25}p,ul,ol{margin:5pt 0}li{margin:2.5pt 0}
table{border-collapse:collapse;width:100%;margin:7pt 0;font-size:8.8pt}tr{break-inside:avoid}thead{display:table-header-group}
th,td{border:1px solid #cfcfcf;padding:2pt 5pt;vertical-align:top;text-align:left}th{background:#eef1f5}
code{font:9pt 'DejaVu Sans Mono',monospace;background:#f2f2f2;padding:0 2pt;border-radius:2pt}
td:first-child{white-space:nowrap}.cero{background:#fde2dd}.poco{background:#fff3cd}.algo{background:#d9f2e0}"""


def main():
    md, pdf = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    with tempfile.TemporaryDirectory() as t:
        css, html = Path(t) / "e.html", Path(t) / "d.html"
        css.write_text(f"<style>{CSS}</style>", encoding="utf-8")
        subprocess.run(["pandoc", "-f", "gfm", "-t", "html5", "-s", "--metadata", f"pagetitle={md.stem}", "-M", "lang=es", "-H", str(css), str(md), "-o", str(html)], check=True)
        d = html.read_text(encoding="utf-8")
        html.write_text(re.sub(r'<td([^>]*)>0</td>', r'<td\1 class="cero">0</td>', d), encoding="utf-8")
        js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();"
              f"await p.goto('file://{html}');await p.pdf({{path:{str(pdf)!r},preferCSSPageSize:true,printBackground:true}});await b.close()}})()")
        subprocess.run(["node", "-e", js], check=True)


if __name__ == "__main__":
    main()
