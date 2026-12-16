"""Regenerate the Harvard Residuals figures using Python and macOS Core Text."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ASSETS = ROOT / 'assets/img/blog/control-data-bus'
DATA = ASSETS / 'plot_data/all_plot_data.json'
FIGURES = {
    'architecture': ('fig1_harvard_katex', 'architecture.py'),
    'probe': ('fig1_cka_probe', 'probe.py', DATA),
    'mobile': ('fig1_cka_probe_mobile', 'probe.py', DATA, '--mobile'),
    'feedback': ('harvard_feedback_two_tokens_v2', 'feedback.py'),
}


def fonts():
    candidates = [
        HERE / 'node_modules/katex/dist/fonts',
        ROOT / 'node_modules/katex/dist/fonts',
        Path('/Applications/Visual Studio Code.app/Contents/Resources/app/node_modules/katex/dist/fonts'),
    ]
    if 'KATEX_FONTS' in os.environ:
        candidates = [Path(os.environ['KATEX_FONTS']).expanduser()]
    for folder in candidates:
        if all((folder / f'KaTeX_Main-{face}.ttf').is_file() for face in ('Regular', 'Bold')):
            return folder.resolve()
    sys.exit('Set KATEX_FONTS to the directory containing the KaTeX Main TTFs. See README.md.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--figure', choices=FIGURES, help='Build just one figure')
    parser.add_argument('--check', action='store_true', help='Compare SVGs without writing to the repository')
    parser.add_argument('--output', type=Path, default=ASSETS, help='Output or comparison directory')
    args = parser.parse_args()
    if sys.platform != 'darwin':
        parser.error('The renderer needs macOS Core Text and Core Graphics.')
    font_dir = fonts()
    selected = [args.figure] if args.figure else FIGURES
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        renderer = stage / 'render'
        subprocess.run([
            'clang++', '-std=c++17', '-fobjc-arc', HERE / 'render.mm',
            '-framework', 'Cocoa', '-framework', 'CoreText',
            '-framework', 'CoreGraphics', '-framework', 'ImageIO', '-o', renderer,
        ], check=True)
        outputs = []
        for key in selected:
            stem, script, *extra = FIGURES[key]
            layout = subprocess.check_output([sys.executable, '-B', HERE / script, *extra])
            svg = stage / (stem + '.svg')
            outputs.append(svg)
            command = [renderer, font_dir, svg]
            if key == 'probe' and not args.check:
                png = svg.with_suffix('.png')
                command.append(png)
                outputs.append(png)
            subprocess.run(command, input=layout, check=True)
            ElementTree.parse(svg)
        if args.check:
            errors = 0
            for file in outputs:
                target = args.output / file.name
                ok = target.is_file() and file.read_bytes() == target.read_bytes()
                print('OK' if ok else 'DIFF', target.name)
                errors += not ok
            return int(errors > 0)
        args.output.mkdir(parents=True, exist_ok=True)
        for file in outputs:
            shutil.copyfile(file, args.output / file.name)
            print(args.output / file.name)
    return 0


if __name__ == '__main__':
    sys.exit(main())
