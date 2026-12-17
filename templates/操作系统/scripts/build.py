"""Build from any working directory, with or without GNU Make."""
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
    if not typst:
        parser.error('请安装 Typst 并将 typst 加入 PATH')
    if target != 'doc':
        flags = ['--input', 'example=1'] if example else []
        output = 'example.pdf' if example else 'report.pdf'
        subprocess.run([typst, 'compile', *flags, 'report.typ', output], cwd=ROOT, check=True)
    if target != 'pdf':
        flags = ['--example'] if example else []
        subprocess.run([sys.executable, 'scripts/export.py', *flags], cwd=ROOT, check=True)
    if target == 'check-example':
        subprocess.run([sys.executable, '-B', 'scripts/check_example.py'], cwd=ROOT, check=True)


if __name__ == '__main__':
    main()
