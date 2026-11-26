"""Monta o PDF dos slides: embute as figuras SVG no HTML (para usarem a fonte Inter da página)
e imprime com o Chromium em modo headless."""
import re
import subprocess
from pathlib import Path

PASTA_FONTE = Path(__file__).resolve().parent
html = (PASTA_FONTE / "slides.html").read_text()

def embutir_svg(correspondencia):
    svg = (PASTA_FONTE / correspondencia.group(1)).read_text()
    svg = re.sub(r"^.*?(<svg)", r"\1", svg, flags=re.S)                 # tira o cabeçalho XML
    svg = re.sub(r'(<svg[^>]*?) width="[^"]*" height="[^"]*"', r'\1 width="100%"', svg, count=1)
    return f'<div class="svg-embutido">{svg}</div>'

html_montado = re.sub(r'<img src="(figuras/[^"]+\.svg)"[^>]*>', embutir_svg, html)
caminho_montado = PASTA_FONTE / "slides_montado.html"
caminho_montado.write_text(html_montado)
caminho_pdf = PASTA_FONTE.parent / "ceap_base_de_dados_e_metodos.pdf"
subprocess.run(["chromium", "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                "--virtual-time-budget=15000", f"--print-to-pdf={caminho_pdf}", caminho_montado.as_uri()],
               check=True, capture_output=True)
print("PDF:", caminho_pdf)
