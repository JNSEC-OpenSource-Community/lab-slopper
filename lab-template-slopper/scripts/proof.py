"""Render PDF evidence, dump geometry in pt, optionally compare a second PDF."""
import argparse
from pathlib import Path

import pymupdf as pdf
from PIL import Image, ImageChops, ImageOps


def render(page, prefix, dpi):
    pix = page.get_pixmap(dpi=dpi, colorspace=pdf.csRGB)
    image = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
    image.save(prefix.with_suffix('.png'))
    with prefix.with_suffix('.txt').open('w', encoding='utf8') as out:
        print(page.rect, file=out)
        for span in page.get_texttrace():
            chars = span['chars']
            if not chars:
                continue
            x, y = chars[0][2]
            text = ''.join(chr(c[0]) for c in chars)
            print(f"{x:.3f} {y:.3f} {span['font']} {span['size']:.3f}pt",
                  'mode', span['type'], 'stroke', span['linewidth'], repr(text), file=out)
        for path in page.get_drawings():
            print(path['width'], path['items'], file=out)
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference')
    parser.add_argument('candidate', nargs='?')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--dpi', type=int, default=144)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    ref = pdf.open(args.reference)
    test = pdf.open(args.candidate) if args.candidate else None
    mismatch = test is not None and len(ref) != len(test)
    for i in range(max(len(ref), len(test) if test else 0)):
        base = args.out / f'ref-{i+1}'
        a = render(ref[i], base, args.dpi) if i < len(ref) else None
        if test is None or i >= len(test):
            continue
        b = render(test[i], args.out / f'test-{i+1}', args.dpi)
        if a is None or a.size != b.size or ref[i].rect != test[i].rect:
            mismatch = True
            print(f'Page {i+1}: check page dimensions')
            if a is None or a.size != b.size:
                continue
        delta = ImageChops.difference(a, b)
        bands = delta.split()
        error = ImageChops.lighter(ImageChops.lighter(*bands[:2]), bands[2])
        pixels = sum(error.histogram()[1:])
        print(f'Page {i+1}: {pixels} differing pixels, bbox={error.getbbox()}')
        ImageOps.invert(error).save(args.out / f'diff-{i+1}.png')
        r, t = a.convert('L'), b.convert('L')
        Image.merge('RGB', (t, ImageChops.darker(r, t), r)).save(args.out / f'overlay-{i+1}.png')
    if mismatch:
        raise SystemExit('Page count or size mismatch')


if __name__ == '__main__':
    main()
