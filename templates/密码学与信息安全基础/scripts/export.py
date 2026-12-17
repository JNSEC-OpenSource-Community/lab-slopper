"""Fill the original Word 97 table from Typst metadata using LibreOffice Writer."""
from contextlib import contextmanager
import ctypes as ct
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import traceback

ROOT = Path(__file__).resolve().parents[1]
BLANK = ROOT / 'scripts/blank.doc'
INNER_WIDTH = 500


def is_points(value):
    return isinstance(value, str) and value.startswith('0% + ') and value.endswith('pt')


def points(value):
    if not is_points(value):
        raise ValueError('请使用 pt 指定绝对尺寸')
    return float(value[5:-2])


def content(node):
    """Yield editable text and structured blocks. Reject unhandled markup rather than dropping it."""
    kind = node['func']
    if kind == 'sequence':
        for item in node['children']:
            yield from content(item)
    elif kind == 'table':
        cols = len(node.get('columns', ['auto']))
        cells = []
        for cell in node['children']:
            if cell['func'] != 'cell' or any(k in cell for k in ('rowspan', 'colspan', 'x', 'y')):
                raise ValueError('请使用无合并、按行排列的普通表格')
            parts = list(content(cell['body']))
            if any(not isinstance(part, str) for part in parts):
                raise ValueError('表格单元格只支持文字')
            cells.append(''.join(parts))
        if not cols or not cells or len(cells) % cols:
            raise ValueError('请补齐表格的每一行')
        yield {'func': 'table', 'columns': node.get('columns', ['auto']), 'cells': cells}
    elif kind == 'raw' and node.get('block'):
        yield node
    elif kind in ('text', 'raw'):
        yield node['text']
    elif kind in ('space', 'parbreak', 'linebreak'):
        yield {'space': ' ', 'parbreak': '\n\n', 'linebreak': '\n'}[kind]
    elif kind == 'heading':
        yield {'func': 'heading', 'text': ''.join(content(node['body']))}
    elif kind == 'image':
        yield node
    else:
        raise ValueError(f'Word 导出暂不支持 {kind}，请改用普通文本或图片')


def fields(example):
    result = subprocess.check_output(['typst', 'eval', 'query(<word-fields>).first().value',
                                      '--in', 'example.typ' if example else 'report.typ', '--format', 'json'], cwd=ROOT)
    data = json.loads(result)
    for name, node in data.items():
        if name == 'sections':
            data[name] = [list(content(item)) for item in node]
        else:
            parts = list(content(node))
            if any(not isinstance(part, str) for part in parts):
                raise ValueError(f'{name} 只支持单行文字')
            data[name] = ''.join(parts).strip()
            if any(char in data[name] for char in '\r\n\t'):
                raise ValueError(f'{name} 只支持单行文字')
    return data


@contextmanager
def linux_writer(folder):
    # Load in a dedicated worker with a private profile. No shared listener or GUI.
    os.environ['SAL_USE_VCLPLUGIN'] = 'svp'
    program = Path(os.getenv('LO_PROGRAM', '/usr/lib/libreoffice/program'))
    library = next((program / name for name in ('libsofficeapp.so', 'libmergedlo.so')
                    if (program / name).exists()), None)
    if not library:
        raise RuntimeError('找不到 LibreOfficeKit，请将 LO_PROGRAM 设为 LibreOffice program 目录')
    lib = ct.CDLL(str(library), mode=ct.RTLD_GLOBAL)
    ptr, string = ct.c_void_p, ct.c_char_p
    init = lib.libreofficekit_hook_2
    init.argtypes, init.restype = (string, string), ptr
    office = init(bytes(program), (folder / 'profile').as_uri().encode())
    if not office:
        raise RuntimeError('LibreOfficeKit 初始化失败')
    # Stable LibreOfficeKitClass prefix from LibreOfficeKit.h.
    class KitClass(ct.Structure):
        _fields_ = [('nSize', ct.c_size_t), ('destroy', ptr),
                    ('documentLoad', ct.CFUNCTYPE(ptr, ptr, string))]
    kit = ct.cast(office, ct.POINTER(ct.POINTER(KitClass)))[0].contents
    import uno
    ctx = uno.getComponentContext()
    desktop = ctx.ServiceManager.createInstanceWithContext('com.sun.star.frame.Desktop', ctx)
    if not kit.documentLoad(office, (folder / 'source.doc').as_uri().encode()):
        raise RuntimeError('打不开 Word 原件')
    doc = desktop.Components.createEnumeration().nextElement()
    try:
        yield doc, ctx
    finally:
        doc.close(True)


def paragraphs(text):
    enum = text.createEnumeration()
    while enum.hasMoreElements():
        yield enum.nextElement()


def add_image(doc, ctx, cursor, item):
    from com.sun.star.beans import PropertyValue
    from com.sun.star.text.TextContentAnchorType import AS_CHARACTER
    path = (ROOT / item['source']).resolve(strict=True)
    if not path.is_relative_to(ROOT):
        raise ValueError('请使用项目内的图片')
    provider = ctx.ServiceManager.createInstanceWithContext('com.sun.star.graphic.GraphicProvider', ctx)
    graphic = provider.queryGraphic((PropertyValue('URL', 0, path.as_uri(), 0),))
    image = doc.createInstance('com.sun.star.text.TextGraphicObject')
    image.Graphic = graphic
    ratio = graphic.SizePixel.Width / graphic.SizePixel.Height
    size = image.Size
    w, h = (points(item.get(key, '0% + 0pt')) for key in ('width', 'height'))
    if (w > 0) == (h > 0) or min(w, h) < 0:
        raise ValueError('请用正的 pt 数值指定图片宽度或高度其中之一')
    width, height = w or h * ratio, h or w / ratio
    if width > INNER_WIDTH or height > 630:
        raise ValueError('图片超出正文可用空间，请缩至宽 500 pt、高 630 pt 以内')
    size.Width = round(width * 2540 / 72)
    size.Height = round(height * 2540 / 72)
    image.Size = size
    cursor.Text.insertTextContent(cursor, image, False)
    # Set after insertion: Writer can reset the anchor when attaching a new graphic.
    image.AnchorType = AS_CHARACTER
    from com.sun.star.style import LineSpacing
    image.Anchor.ParaLineSpacing = LineSpacing(0, 100)
    cursor.gotoEnd(False)


def add_table(doc, cursor, item):
    from com.sun.star.style.ParagraphAdjust import CENTER
    table = doc.createInstance('com.sun.star.text.TextTable')
    columns, cells = item['columns'], item['cells']
    cols = len(columns)
    widths = [points(value) for value in columns] if all(is_points(value) for value in columns) else []
    if widths and (min(widths) <= 0 or sum(widths) > INNER_WIDTH):
        raise ValueError('结果表列宽需为正值，合计不能超过 500 pt')
    table.initialize(len(cells) // cols, cols)
    cursor.Text.insertTextContent(cursor, table, False)
    if widths and cols > 1:
        separators = table.TableColumnSeparators
        for i, separator in enumerate(separators, start=1):
            separator.Position = round(table.TableColumnRelativeSum * sum(widths[:i]) / sum(widths))
        table.TableColumnSeparators = separators
    table.RepeatHeadline = True
    for i, value in enumerate(cells):
        cell = table.getCellByPosition(i % cols, i // cols)
        cell.String = value
        if i < cols:
            cell.BackColor = 0xEEEEEE
        c = cell.createTextCursor()
        c.gotoEnd(True)
        c.ParaAdjust = CENTER
        c.SnapToGrid = False
        c.ParaTopMargin = c.ParaBottomMargin = 0
        c.CharFontNameAsian = '宋体'
        c.CharFontName = 'Times New Roman'
        c.CharHeight = c.CharHeightAsian = 9.0
        c.CharWeight = c.CharWeightAsian = 150.0 if i < cols else 100.0
    cursor.gotoEnd(False)


def insert(doc, ctx, cursor, items):
    for i, item in enumerate(items):
        if isinstance(item, str) and item in (' ', '\n\n') and (i == 0 or i == len(items) - 1 or
                any(isinstance(x, dict) and x['func'] in ('image', 'table') for x in items[i-1:i+2])):
            continue
        kind = item['func'] if isinstance(item, dict) else 'text'
        if kind == 'image':
            if not cursor.isStartOfParagraph():
                cursor.Text.insertString(cursor, '\r', False)
            add_image(doc, ctx, cursor, item)
            cursor.Text.insertString(cursor, '\r', False)
        elif kind == 'table':
            if not cursor.isStartOfParagraph():
                cursor.Text.insertString(cursor, '\r', False)
            add_table(doc, cursor, item)
        else:
            title = kind == 'heading'
            code = kind == 'raw'
            if (code or title) and not cursor.isStartOfParagraph():
                cursor.Text.insertString(cursor, '\r', False)
            value = item if kind == 'text' else item['text']
            cursor.CharColor = 0
            cursor.CharWeight = cursor.CharWeightAsian = 100.0
            cursor.CharHeight = cursor.CharHeightAsian = 15.0 if title else (9.0 if code else 10.5)
            cursor.CharFontNameAsian = '宋体'
            cursor.CharFontName = 'Consolas' if code else ('宋体' if title else 'Times New Roman')
            cursor.Text.insertString(cursor, value.replace('\n', '\r'), False)
            if title:
                cursor.Text.insertString(cursor, '\r', False)


COURSE = '密码学与信息安全基础'
SECTION_TITLES = ('一、 实验内容与目标', '二、 实验组网图', '三、 实验步骤', '四、 实验结果', '五、 实验体会')
HEADER_ROWS = (
    ((0, '课程名称', 43, 157.5, 'course_name'),
     (199.5, '实验名称', 242.5, 315.5, 'experiment_name'),
     (351.75, '实验日期', 394.75, 499, 'experiment_date')),
    ((0, '班级', 26.25, 152.25, 'class_name'),
     (168, '姓名', 194.25, 273, 'student_name'),
     (288.75, '学号', 315.5, 407, 'student_id'),
     (412.5, '仪器编号', 457, 499, 'equipment_id')),
)


def replace_header(cell, data):
    from com.sun.star.style import TabStop, LineSpacing
    from com.sun.star.style.TabAlign import LEFT
    from com.sun.star.awt.FontUnderline import NONE, SINGLE

    title, *lines, instructions = list(paragraphs(cell))
    title.SnapToGrid = False
    title.ParaTopMargin = 0
    title.ParaBottomMargin = 25
    for line in (*lines, instructions):
        line.SnapToGrid = False
        line.ParaLineSpacing = LineSpacing(3, 566)
    for row, paragraph in zip(HEADER_ROWS, lines, strict=True):
        paragraph.String = ''
        # Explicit stops keep labels aligned as field values change.
        positions = sorted({x for start, _, left, right, _ in row for x in (start, left, right) if x})
        paragraph.ParaTabStops = tuple(TabStop(round(x * 2540 / 72), LEFT, '.', ' ') for x in positions)
        paragraph.CharFontName = 'Times New Roman'
        paragraph.CharFontNameAsian = '宋体;SimSun'
        paragraph.CharHeight = paragraph.CharHeightAsian = 10.5
        cursor = cell.createTextCursorByRange(paragraph.Start)
        for i, (_, label, _, _, key) in enumerate(row):
            value = data.get(key, COURSE if key == 'course_name' else '')
            cursor.CharUnderline = NONE
            cell.insertString(cursor, ('\t' if i else '') + label + '\t', False)
            cursor.CharUnderline = SINGLE
            cell.insertString(cursor, value + '\t', False)


def replace_body(doc, ctx, cell, sections):
    from com.sun.star.style import LineSpacing
    from com.sun.star.style.ParagraphAdjust import LEFT

    cell.String = ''
    cursor = cell.createTextCursor()
    for title, items in zip(SECTION_TITLES, sections, strict=True):
        if not cursor.isStartOfParagraph():
            cell.insertString(cursor, '\r', False)
        cursor.ParaAdjust = LEFT
        cursor.SnapToGrid = False
        cursor.ParaTopMargin = 0
        cursor.ParaBottomMargin = 0
        cursor.ParaLineSpacing = LineSpacing(0, 90)
        insert(doc, ctx, cursor, [{'func': 'heading', 'text': title}, *items])
        if not items:
            cell.insertString(cursor, '\r\r', False)


def fill(doc, ctx, data):
    table = doc.TextTables.getByIndex(0)
    replace_header(table.getCellByName('A1'), data)
    replace_body(doc, ctx, table.getCellByName('A2'), data['sections'])


def worker(folder):
    if os.name == 'nt':
        from windows_writer import writer
    else:
        writer = linux_writer
    with writer(folder) as (doc, ctx):
        from com.sun.star.beans import PropertyValue
        data = json.loads((folder / 'data.json').read_text(encoding='utf-8'))
        if data:
            fill(doc, ctx, data)
            output, fmt = 'report.doc', 'MS Word 97'
        else:
            output, fmt = 'word-preview.pdf', 'writer_pdf_Export'
        doc.storeToURL((folder / output).as_uri(), (PropertyValue('FilterName', 0, fmt, 0),))


def run_worker(folder, data):
    (folder / 'data.json').write_text(json.dumps(data), encoding='utf-8')
    python = sys.executable
    env = os.environ.copy()
    if os.name == 'nt':
        from windows_writer import program_dir
        program = program_dir()
        python = program / 'python.exe'
        # Avoid loading the user's virtualenv into LibreOffice's bundled interpreter.
        for key in ('PYTHONHOME', 'PYTHONPATH', 'VIRTUAL_ENV'):
            env.pop(key, None)
        env['LO_PROGRAM'] = str(program)
        env['PATH'] = str(program) + os.pathsep + env.get('PATH', '')
    subprocess.run([python, str(Path(__file__).resolve()), str(folder)], env=env, check=True)


def main(example):
    data = fields(example)
    name = 'example' if example else 'report'
    preview = 'example-word-preview.pdf' if example else 'word-preview.pdf'
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        source = folder / 'source.doc'
        shutil.copyfile(BLANK, source)
        if any(data['sections']) or any(v for k, v in data.items() if k not in ('sections', 'course_name')) or data['course_name'] != COURSE:
            run_worker(folder, data)
            (folder / 'report.doc').replace(source)
        if not source.read_bytes().startswith(bytes.fromhex('D0CF11E0A1B11AE1')):
            raise ValueError('输出不是二进制 DOC')
        # Open the actual saved Word document again to check the export.
        run_worker(folder, {})
        shutil.copyfile(source, ROOT / f'{name}.doc')
        shutil.copyfile(folder / 'word-preview.pdf', ROOT / preview)


if __name__ == '__main__':
    if sys.argv[1:] in ([], ['--example']):
        main('--example' in sys.argv)
    elif os.name == 'nt':
        worker(Path(sys.argv[1]))
    else:
        # LibreOfficeKit owns process-global state that must not outlive pyuno.
        try:
            worker(Path(sys.argv[1]))
        except BaseException:
            traceback.print_exc()
            os._exit(1)
        os._exit(0)
