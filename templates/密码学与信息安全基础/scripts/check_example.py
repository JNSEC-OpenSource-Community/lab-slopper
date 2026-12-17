"""Check the contents of the two independently rendered example PDFs."""
from hashlib import sha256
from pathlib import Path
import re

import pymupdf

ROOT = Path(__file__).resolve().parents[1]


def require(condition, path, message):
    if not condition:
        raise ValueError(f'{path.name}：{message}')


def check_pdf(path):
    with pymupdf.open(path) as pdf:
        text = '\n'.join(page.get_text() for page in pdf)
        compact = re.sub(r'\s+', '', text)
        required = (
            '密码学与信息安全基础', 'SHA-256 摘要', '2026/01/08', '虚构计科 01 班',
            '示例同学', '0012345678', 'PC-07', '实验内容与目标', '实验组网图',
            '实验步骤', '实验结果', '实验体会', '单机摘要计算与核对流程',
            '单字节修改前后的摘要前缀', 'SHA-256（十六进制）', '教师评价', '教师签名',
        )
        for label in required:
            require(re.sub(r'\s+', '', label) in compact, path, f'缺少 {label}')
        for sample in (b'abc', b'abd', b''):
            digest = sha256(sample).hexdigest()
            require(digest in compact, path, f'摘要缺失或不符 {sample!r}')
        require(compact.index('单机摘要计算与核对流程') < compact.index('单字节修改前后的摘要前缀') <
                compact.index('教师评价'), path, '图注与评价格顺序异常')
        images = [image for page in pdf for image in page.get_image_info()]
        require(len(images) == 2, path, f'预期 2 张图，实际 {len(images)} 张')
        for image in images:
            x0, y0, x1, y1 = image['bbox']
            aspect = (x1 - x0) / (y1 - y0)
            require(abs(aspect / (image['width'] / image['height']) - 1) < 0.01, path, '图片比例改变')
        indent = {}
        for page in pdf:
            for block in page.get_text('rawdict')['blocks']:
                for line in block.get('lines', []):
                    chars = [char for span in line['spans'] for char in span['chars']]
                    code = ''.join(char['c'] for char in chars)
                    for snippet in ('def file_digest', 'with path.open', 'return sha256'):
                        if snippet in code:
                            indent[snippet] = chars[code.index(snippet)]['origin'][0]
        require(len(indent) == 3 and indent['def file_digest'] < indent['with path.open'] < indent['return sha256'],
                path, '代码或代码缩进缺失')


def main():
    doc = ROOT / 'example.doc'
    require(doc.read_bytes().startswith(bytes.fromhex('D0CF11E0A1B11AE1')), doc, '输出文件不是二进制 DOC')
    for name in ('example.pdf', 'example-word-preview.pdf'):
        check_pdf(ROOT / name)
    print('示例 DOC 与两份预览检查通过。')


if __name__ == '__main__':
    main()
