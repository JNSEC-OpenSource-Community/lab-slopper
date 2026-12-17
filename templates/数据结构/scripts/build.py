#!/usr/bin/env python3
"""Build in the template directory or in a copy created by lab-slopper."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from lxml import etree as ET
from export import ROOT, BLANK, DOC, W, export, parse


def preview(doc, dest):
    office = shutil.which('libreoffice') or shutil.which('soffice')
    if not office:
        office = Path(os.environ.get('ProgramFiles', 'C:/Program Files'))/'LibreOffice/program/soffice.com'
        if not office.exists():
            raise FileNotFoundError('请安装 LibreOffice 或将 soffice 加入 PATH')
    with TemporaryDirectory() as tmp:
        out = Path(tmp).resolve()
        subprocess.run([office,'-env:UserInstallation='+(out/'profile').as_uri(),
                        '--headless','--convert-to','pdf','--outdir',out,doc],check=True)
        shutil.copyfile(out/(doc.stem+'.pdf'),dest)


def verify(path,header,sections):
    with ZipFile(path) as z, ZipFile(BLANK) as original:
        if z.testzip():
            raise ValueError('DOCX 校验失败')
        doc = ET.fromstring(z.read(DOC))
        rows = doc.find('.//'+W+'tbl').findall(W+'tr')
        teacher = ET.fromstring(original.read(DOC)).find('.//'+W+'tbl').findall(W+'tr')[2]
        if ET.tostring(teacher)!=ET.tostring(rows[2]):
            raise ValueError('教师区已改变')
        content = lambda row: ''.join(t.text or '' for t in row.iter(W+'t'))
        if not all(s in content(rows[0]) for s in header):
            raise ValueError('表头未完整写入')
        items = [i for section in sections for i in section]
        main = rows[1]
        texts = [content(p) for p in main.iter(W+'p')]
        tables = iter(main.iter(W+'tbl'))
        images = 0
        for item in items:
            if item['kind']=='table':
                data = [[content(c) for c in r.findall(W+'tc')] for r in next(tables).findall(W+'tr')]
                if data != item['rows']:
                    raise ValueError('数据表不一致')
            elif item['kind']=='image':
                images += 1
                if item['caption'] not in texts:
                    raise ValueError('缺少图注')
            else:
                lines = item['source'].expandtabs(4).split('\n')
                if item['kind']=='text':
                    lines = [''.join(lines)]
                if not all(s in texts for s in lines):
                    raise ValueError('正文或代码未完整写入')
        if images != len(list(main.iter(W+'drawing'))):
            raise ValueError('图片数量不符')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('target',choices=['all','pdf','docx','example','check-example'],nargs='?',default='all')
    parser.add_argument('--no-preview',action='store_true',help='跳过 LibreOffice 预览')
    args = parser.parse_args()
    sample = args.target in ('example','check-example')
    name = 'example' if sample else 'report'
    src = ROOT/(name+'.typ')
    doc = ROOT/(name+'.docx')
    data = subprocess.check_output(['typst','eval','query(<word-fields>).first().value','--in',src,'--format','json'])
    header, sections = parse(json.loads(data))
    if args.target!='docx':
        subprocess.run(['typst','compile',src,ROOT/(name+'.pdf')],check=True)
    if args.target!='pdf':
        export(doc,header,sections)
        verify(doc,header,sections)
        if not args.no_preview:
            preview(doc,ROOT/('example-word-preview.pdf' if sample else 'word-preview.pdf'))
    if args.target=='check-example':
        kinds = [v['kind'] for group in sections for v in group]
        if not (all(header) and all(sections) and kinds.count('image')>=2 and 'table' in kinds and 'code' in kinds):
            raise ValueError('示例字段或素材缺失')
        print('示例字段、图注、数据格、代码和教师区校验通过')


if __name__=='__main__':
    main()
