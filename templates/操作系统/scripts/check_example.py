"""Check the bundled sample in both renderers without executing the document's code."""

import os
from pathlib import Path
import subprocess
import tempfile
from xml.etree import ElementTree as ET

import pymupdf

from export import ROOT, fields


def compact(text):
    return ''.join(text.split())


def verify_pagination(doc):
    assert len(doc) == 2, (doc.name, len(doc))
    cover, body = doc[0], doc[1]
    title = '江南大学人工智能与计算机学院实验报告'
    for key in (title, '课程名称', '实验名称', '实验日期', '班级', '实验报告要求', '教师评价'):
        assert key not in compact(cover.get_text()), f'{doc.name} 封面出现了{key}'
        assert key in compact(body.get_text()), f'{doc.name} 第二页缺少{key}'
    positions = [body.search_for(s)[-1].y0 for s in (title, '课程名称', '实验报告要求', '1.实验目的', '教师评价')]
    assert positions == sorted(positions) and positions[0] < 120, (doc.name, positions)
    assert '附页' not in body.get_text()


def check_onlyoffice(data):
    if os.name == 'nt':
        install = Path(os.environ['ProgramFiles']) / 'ONLYOFFICE/DesktopEditors'
        converter = install / 'converter/x2t.exe'
        fonts = Path(os.environ['LOCALAPPDATA']) / 'ONLYOFFICE/DesktopEditors/data/fonts'
    else:
        converter = Path('/opt/onlyoffice/desktopeditors/converter/x2t')
        fonts = Path.home() / '.local/share/onlyoffice/desktopeditors/data/fonts'
    converter = Path(os.getenv('ONLYOFFICE_X2T', converter))
    fonts = Path(os.getenv('ONLYOFFICE_FONTS', fonts))
    if not converter.is_file() or not (fonts / 'AllFonts.js').is_file():
        print('未找到 ONLYOFFICE 转换器或字体缓存，跳过 ONLYOFFICE 分页检查')
        return
    with tempfile.TemporaryDirectory() as folder:
        task = Path(folder) / 'task.xml'
        preview = Path(folder) / 'preview.pdf'
        root = ET.Element('TaskQueueDataConvert')
        for key, value in {'m_sFileFrom': ROOT / 'example.doc', 'm_sFileTo': preview,
                           'm_nFormatTo': 513, 'm_sFontDir': fonts,
                           'm_sAllFontsPath': fonts / 'AllFonts.js', 'm_bDontSaveAdditional': 'true'}.items():
            ET.SubElement(root, key).text = str(value)
        ET.ElementTree(root).write(task, encoding='utf-8', xml_declaration=True)
        subprocess.run([converter, task], check=True, timeout=90)
        verify(preview, data, onlyoffice=True)
        (ROOT / 'example-onlyoffice-preview.pdf').write_bytes(preview.read_bytes())
        print('ONLYOFFICE 分页检查通过')


def verify(path, data, onlyoffice=False):
    with pymupdf.open(path) as doc:
        verify_pagination(doc)
        cover, body = doc[0], doc[1]
        for key in ('student_name', 'student_id', 'class_name', 'course_name', 'experiment_name', 'experiment_date'):
            assert data[key] and data[key] in compact(body.get_text()), key
        date = '{year}年{month}月{day}日'.format(**data)
        for text in (data['student_name'], data['student_id'], date):
            assert text in compact(cover.get_text(sort=True)), text
        assert len(data['sections']) == 6
        for parts in data['sections']:
            text = compact(''.join(item for item in parts if isinstance(item, str)))
            assert text and text in compact(body.get_text()), text
        headings = [body.search_for(t)[-1] for t in (
            '1.实验目的', '2.实验内容与要求', '3.流程图与模块调用', '4.实验分析', '5.运行情况', '6.实验体会', '教师评价')]
        assert all(a.y0 < b.y0 for a, b in zip(headings, headings[1:]))
        flow, timeline = sorted(body.get_image_info(), key=lambda im: im['bbox'][1])
        for idx, image in ((2, flow), (3, timeline)):
            assert headings[idx].y0 < image['bbox'][1] < image['bbox'][3] < headings[idx+1].y1
        blocks = {x['func']: x for parts in data['sections'] for x in parts if isinstance(x, dict)}
        tables = body.find_tables().tables
        form, = [t for t in tables if t.col_count == 15]
        table, = [t for t in tables if (t.row_count, t.col_count) == (5, 4)]
        bounds = pymupdf.Rect(form.rows[1].cells[0])
        for item in (flow['bbox'], timeline['bbox'], table.bbox):
            assert bounds.contains(pymupdf.Rect(item)), item
        assert headings[4].y0 < table.bbox[1] < table.bbox[3] < headings[5].y1
        actual = [cell for row in table.extract() for cell in row]
        # ONLYOFFICE extracts CJK and Latin in the same header on separate lines.
        if onlyoffice:
            assert actual[4:] == blocks['table']['cells'][4:]
        else:
            assert actual == blocks['table']['cells']
        assert headings[1].y0 < body.search_for('def mean_wait')[0].y0 < headings[2].y0
        code = [line for line in blocks['raw']['text'].splitlines() if line]
        text = body.get_text()
        if onlyoffice:
            assert compact(''.join(code)) in compact(text)
        else:
            assert '\n'.join(code) in text
        print(f'{path.name} 通过，两页，代码、两张图片、等待时间表均在正文表格内')


if __name__ == '__main__':
    data = fields(True)
    for name in ('example.pdf', 'example-word-preview.pdf'):
        verify(ROOT / name, data)
    check_onlyoffice(data)
