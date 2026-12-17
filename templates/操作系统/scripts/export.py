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
            cells.append(''.join(content(cell['body'])))
        if not cols or not cells or len(cells) % cols:
            raise ValueError('请补齐表格的每一行')
        yield {'func': 'table', 'cols': cols, 'cells': cells}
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
                                      '--in', 'report.typ', '--input', f'example={int(example)}', '--format', 'json'], cwd=ROOT)
    data = json.loads(result)
    for name, node in data.items():
        if name == 'sections':
            data[name] = [list(content(item)) for item in node]
        else:
            data[name] = ''.join(content(node)).strip()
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
    def points(name):
        value = item.get(name, '0% + 0pt')
        if not value.startswith('0% + ') or not value.endswith('pt'):
            raise ValueError('图片请用 pt 指定单边尺寸')
        return float(value[5:-2])
    w, h = points('width'), points('height')
    if bool(w) == bool(h):
        raise ValueError('请用 pt 指定图片宽度或高度其中之一')
    size.Width = round((w or h * ratio) * 2540 / 72)
    size.Height = round((h or w / ratio) * 2540 / 72)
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
    cols, cells = item['cols'], item['cells']
    table.initialize(len(cells) // cols, cols)
    cursor.Text.insertTextContent(cursor, table, False)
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
        if item == ' ' and (i == 0 or i == len(items) - 1 or any(isinstance(x, dict) for x in items[i-1:i+2])):
            continue
        kind = item['func'] if isinstance(item, dict) else 'text'
        if kind == 'image':
            add_image(doc, ctx, cursor, item)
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
            if title:
                value += '\n'
            cursor.CharColor = 0
            cursor.CharWeight = cursor.CharWeightAsian = 150.0 if title else 100.0
            cursor.CharHeight = cursor.CharHeightAsian = 12.0 if title else (9.0 if code else 10.5)
            cursor.CharFontNameAsian = '宋体'
            cursor.CharFontName = 'Consolas' if code else 'Times New Roman'
            cursor.Text.insertString(cursor, value.replace('\n', '\r'), False)


def fill(doc, ctx, data):
    from com.sun.star.style.BreakType import PAGE_BEFORE
    cover = list(paragraphs(doc.Text))
    # The original relies on blank lines. Their heights differ between readers.
    cover[19].BreakType = PAGE_BEFORE
    cover[19].ParaBottomMargin = 300
    table = doc.TextTables.getByIndex(0)
    header = list(paragraphs(table.getCellByName('A1')))
    body = table.getCellByName('A2')
    titles = [p.String.strip() for p in paragraphs(body) if p.String.strip()]
    for i, key in ((11, 'student_name'), (13, 'student_id')):
        if data[key]:
            doc.Text.insertString(cover[i].End, ' ' + data[key], False)
            cover[i].CharHeight = cover[i].CharHeightAsian = 18.0
            cover[i].CharFontName = 'SimSun'
            cover[i].ParaFirstLineIndent = 0
            doc.Text.insertString(cover[i].Start, "　" * 5, False)
    if any(data[k] for k in ('year', 'month', 'day')):
        cover[18].String = '{year}年  {month}月  {day}日'.format(**data)
    header[1].String = '课程名称：{course_name}  实验名称：{experiment_name}  实验日期 ：{experiment_date}'.format(**data)
    header[2].String = '班级：{class_name}    姓名：{student_name}    学号：{student_id}'.format(**data)
    # Reflow all six sections inside the original body cell, leaving the header
    # and grading row in place. Inline the form so nested tables do not inherit
    # the floating frame position when the DOC is opened in other readers.
    from com.sun.star.style import LineSpacing
    from com.sun.star.style.ParagraphAdjust import LEFT
    frame = doc.TextFrames.getByIndex(0)
    controller = doc.CurrentController
    selection = table.createCursorByCellName("A1")
    selection.gotoCellByName("O3", True)
    controller.select(selection)
    transfer = controller.getTransferable()
    controller.select(cover[20].Start)
    controller.insertTransferable(transfer)
    frame.dispose()
    table = doc.TextTables.getByIndex(0)
    body = table.getCellByName('A2')
    body.String = ''
    cursor = body.createTextCursor()
    cursor.ParaAdjust = LEFT
    cursor.SnapToGrid = False
    cursor.ParaTopMargin = cursor.ParaBottomMargin = 0
    cursor.ParaLineSpacing = LineSpacing(0, 85)
    for title, items in zip(titles, data['sections'], strict=True):
        if not cursor.isStartOfParagraph():
            body.insertString(cursor, '\r', False)
        insert(doc, ctx, cursor, [{'func': 'heading', 'text': title}, *items])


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
        if any(data['sections']) or any(v for k, v in data.items() if k != 'sections'):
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
