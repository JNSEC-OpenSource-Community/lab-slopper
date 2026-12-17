"""Build the blank or filled report, or reproduce the worked example."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target', choices=('all', 'pdf', 'doc', 'example', 'check-example'),
                        default='all', nargs='?')
    target = parser.parse_args().target
    example = target in ('example', 'check-example')
    typst = shutil.which('typst')
    if typst is None:
        parser.error('请安装 Typst 并将 typst 加入 PATH')
    stem = 'example' if example else 'report'
    # Validate Typst layout before a Word-only build as well, without overwriting the PDF.
    if target == 'doc':
        subprocess.run([typst, 'eval', 'query(<word-fields>)', '--in', f'{stem}.typ'],
                       cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    else:
        subprocess.run([typst, 'compile', f'{stem}.typ', f'{stem}.pdf'], cwd=ROOT, check=True)
    if target != 'pdf':
        flags = ['--example'] if example else []
        subprocess.run([sys.executable, 'scripts/export.py', *flags], cwd=ROOT, check=True)
    if target == 'check-example':
        subprocess.run([sys.executable, 'scripts/check_example.py'], cwd=ROOT, check=True)


if __name__ == '__main__':
    main()
