"""Builds ../index.html from page.html, the fonts and the painted sky. Run: python3 src/build.py"""
import base64
from pathlib import Path
S = Path(__file__).parent
b = lambda p: base64.b64encode((S / p).read_bytes()).decode()
fonts = ''.join(f'@font-face{{font-family:"{n}";font-weight:100 900;font-display:swap;src:url(data:font/woff2;base64,{b("fonts/" + f)}) format("woff2")}}\n' for n, f in
    [('Grandstander', 'grandstander-latin-wght-normal.woff2'), ('Albert Sans', 'albert-sans-latin-wght-normal.woff2')])
sky = ':root{' + ''.join(f'--{n}:url(data:image/webp;base64,{b(f"art/{n}.webp")});' for n in ['sky', 'k1', 'k2', 'k3', 'k4', 'hero', 'puff']) + '}\n'
page = (S / 'page.html').read_text().replace('/*FONTS*/', fonts).replace('/*SKY*/', sky)
(S.parent / 'index.html').write_text(page)
