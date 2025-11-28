from pathlib import Path
import sys
try:
    import cairosvg
except Exception as e:
    print('cairosvg import failed:', e, file=sys.stderr)
    sys.exit(2)

SVG = Path(__file__).parent.parent / 'assets' / 'methodology.svg'
PNG = Path(__file__).parent.parent / 'assets' / 'methodology.png'

if not SVG.exists():
    print('SVG not found at', SVG)
    sys.exit(1)

try:
    cairosvg.svg2png(url=str(SVG), write_to=str(PNG))
    print('Wrote', PNG)
except Exception as e:
    print('Conversion failed:', e, file=sys.stderr)
    sys.exit(3)
