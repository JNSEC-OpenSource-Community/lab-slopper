"""Fill the original school form. All measurements in XML use twips unless noted."""
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from unicodedata import east_asian_width
from lxml import etree as ET
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BLANK = ROOT / 'scripts/blank.docx'
DOC = 'word/document.xml'
REL = 'word/_rels/document.xml.rels'
TYPES = '[Content_Types].xml'
NS = 'http://schemas.openxmlformats.org/'
W = '{' + NS + 'wordprocessingml/2006/main}'

def node(parent, tag, **attrs):
    return ET.SubElement(parent, W+tag, {W+k: str(v) for k,v in attrs.items()})

def xml(root):
    return ET.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)

def tokens(item):
    kind = item['func']
    if kind == 'sequence':
        for child in item['children']:
            yield from tokens(child)
    elif kind == 'text':
        yield item['text']
    elif kind in ('linebreak','parbreak','space'):
        yield {'linebreak':'\n','parbreak':'\n\n','space':' '}[kind]
    elif kind == 'raw' and item.get('block'):
        yield {'kind':'code','source':item['text']}
    elif kind == 'metadata' and item['value']['kind'] in ('image','table'):
        yield item['value']
    else:
        raise ValueError(f'Word 不支持 {kind}，请使用纯文本、代码块、diagram 或 records')

def blocks(item):
    fragments = []
    for tok in [*tokens(item), None]:
        if isinstance(tok,str):
            fragments.append(tok)
            continue
        for text in ''.join(fragments).split('\n\n'):
            if text.strip():
                yield {'kind':'text','source':'\n'.join(s.strip() for s in text.strip().splitlines())}
        fragments.clear()
        if tok is not None:
            yield tok

def units(s):
    return sum(2 if east_asian_width(c) in ('W','F','A') else 1 for c in s)

def parse(data):
    header = []
    for i,field in enumerate(data['header']):
        parts = list(tokens(field))
        if not all(isinstance(v,str) for v in parts):
            raise ValueError('表头只支持单行纯文本')
        s = ''.join(parts).strip()
        if any(c in s for c in '\t\r\n') or units(s) > (12 if i == 6 else 14):
            raise ValueError(f'第 {i+1} 个表头字段超长或含换行，请缩写并在正文中保留全称')
        header.append(s)
    return header, [list(blocks(s)) for s in data['sections']]

def fill_header(cell, header):
    runs = [r for p in cell.findall(W+'p')[1:3] for r in p.findall(W+'r') if '＿' in r.findtext(W+'t','')]
    for r,s in zip(runs,header,strict=True):
        if not s:
            continue
        t = r.find(W+'t')
        prefix, _, rest = t.text.partition('＿')
        pad = (len(rest)+1)*2-units(s)
        if prefix:
            t.text = prefix
            val = deepcopy(r)
            r.addnext(val)
        else:
            val = r
        t = val.find(W+'t')
        t.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
        t.text = ' '*(pad//2)+s+' '*(pad-pad//2)
        props = val.find(W+'rPr')
        props.find(W+'rFonts').attrib.update({W+k:'宋体' for k in ('ascii','hAnsi','eastAsia')})
        node(props,'u',val='single')

def paragraph(cell, text='', *, size=21, line=14, center=False, code=False, keep=False):
    p = node(cell,'p')
    props = node(p,'pPr')
    if keep:
        node(props,'keepNext')
    node(props,'snapToGrid',val=0)
    if line:
        node(props,'spacing',line=int(line*20),lineRule='exact',before=0,after=0)
    if code:
        node(props,'ind',left=180)
    node(props,'jc',val='center' if center else 'left')
    if text:
        r = node(p,'r')
        fmt = node(r,'rPr')
        font = 'Consolas' if code else '宋体'
        node(fmt,'rFonts',ascii=font,hAnsi=font,eastAsia='宋体')
        node(fmt,'sz',val=size)
        for n,s in enumerate(text.split('\n')):
            if n:
                node(r,'br')
            t = node(r,'t')
            t.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
            t.text = s
    return p

def records(cell,rows):
    if not rows or not rows[0] or any(len(row)!=len(rows[0]) or not all(isinstance(v,str) for v in row) for row in rows):
        raise ValueError('records 需要等长的字符串行')
    tbl = node(cell,'tbl')
    props = node(tbl,'tblPr')
    w = 9000//len(rows[0])
    node(props,'tblW',w=w*len(rows[0]),type='dxa')
    node(props,'jc',val='center')
    borders = node(props,'tblBorders')
    for side in ('top','left','bottom','right','insideH','insideV'):
        node(borders,side,val='single',sz=4,color='444444')
    node(props,'tblLayout',type='fixed')
    grid = node(tbl,'tblGrid')
    for _ in rows[0]:
        node(grid,'gridCol',w=w)
    for i,row in enumerate(rows):
        tr = node(tbl,'tr')
        if not i:
            node(node(tr,'trPr'),'tblHeader')
        for s in row:
            tc = node(tr,'tc')
            pr = node(tc,'tcPr')
            node(pr,'tcW',w=w,type='dxa')
            if not i:
                node(pr,'shd',fill='EEEEEE')
            node(pr,'vAlign',val='center')
            paragraph(tc,s,center=True,line=15)

def picture(cell, item, media, rels, types):
    path = (ROOT/item['file']).resolve()
    if not path.is_relative_to(ROOT/'assets') or path.suffix.lower() not in ('.jpg','.jpeg','.png'):
        raise ValueError('请使用 assets 下的 PNG 或 JPEG 文件')
    with Image.open(path) as img:
        width = item['width']
        height = width*img.height/img.width
        ext = {'JPEG':'jpg','PNG':'png'}[img.format]
        mime = Image.MIME[img.format]
    if not (0 < width <= 450 and height <= 570):
        raise ValueError('图片尺寸超限，请缩小 width 或拆图')
    idx = len(media)+1
    rid = f'rIdFigure{idx}'
    name = f'media/figure{idx}.{ext}'
    media['word/'+name] = path.read_bytes()
    ET.SubElement(rels,rels.tag.rsplit('}',1)[0]+'}Relationship',Id=rid,Type=NS+'officeDocument/2006/relationships/image',Target=name)
    ET.SubElement(types,types.tag.rsplit('}',1)[0]+'}Override',PartName='/word/'+name,ContentType=mime)
    p = paragraph(cell,center=True,line=None,keep=True)
    drawing = node(node(p,'r'),'drawing')
    cx,cy = round(width*12700),round(height*12700)
    drawing.append(ET.fromstring(f'''<wp:inline xmlns:wp="{NS}drawingml/2006/wordprocessingDrawing"
      xmlns:a="{NS}drawingml/2006/main" xmlns:pic="{NS}drawingml/2006/picture"
      xmlns:r="{NS}officeDocument/2006/relationships">
      <wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{idx}" name="Figure {idx}"/>
      <a:graphic><a:graphicData uri="{NS}drawingml/2006/picture"><pic:pic>
        <pic:nvPicPr><pic:cNvPr id="{idx}" name="figure{idx}.{ext}"/><pic:cNvPicPr/></pic:nvPicPr>
        <pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>
        <pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>
        <a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>
      </pic:pic></a:graphicData></a:graphic></wp:inline>'''))
    paragraph(cell,item['caption'],size=18,center=True)

def export(dest, header, sections):
    if not any(header) and not any(sections):
        dest.write_bytes(BLANK.read_bytes())
        return
    with ZipFile(BLANK) as z:
        files = {key:z.read(key) for key in z.namelist()}
    doc,rels,types = (ET.fromstring(files[key]) for key in (DOC,REL,TYPES))
    body = doc.find(W+'body')
    tbl = body.find(W+'tbl')
    first,main,teacher = tbl.findall(W+'tr')
    fill_header(first.find(W+'tc'),header)
    media = {}
    if any(sections):
        # A floating original cannot reliably paginate around nested tables in Writer.
        tbl.find(W+'tblPr').remove(tbl.find('.//'+W+'tblpPr'))
        tbl.find(W+'tblPr').insert(2, ET.Element(W+'tblInd',{W+'w':'-2',W+'type':'dxa'}))
        main.find(W+'trPr').remove(main.find('.//'+W+'trHeight'))
        title = body.find(W+'p')
        body.insert(0,title)
        title.find(W+'pPr').insert(0,ET.Element(W+'spacing',{W+'after':'470'}))
        cell = main.find(W+'tc')
        old = cell.findall(W+'p')
        for p in old:
            cell.remove(p)
        for heading,items in zip(old[::2],sections,strict=True):
            cell.append(heading)
            pp = heading.find(W+'pPr')
            pp.remove(pp.find(W+'spacing'))
            if heading is not old[0]:
                pp.insert(0,ET.Element(W+'keepNext'))
            pp.insert(int(heading is not old[0]),ET.Element(W+'spacing',{W+'before':'75',W+'after':'20',W+'line':'365',W+'lineRule':'exact'}))
            for item in items:
                match item['kind']:
                    case 'text': paragraph(cell,item['source'])
                    case 'code':
                        for line in item['source'].split('\n'):
                            paragraph(cell,line.expandtabs(4),code=True,size=19,line=11.5)
                    case 'image': picture(cell,item,media,rels,types)
                    case 'table': records(cell,item['rows'])
            if not items or cell[-1].tag == W+'tbl' and heading is old[-1]:
                paragraph(cell)
        cell[-1].find(W+'pPr/'+W+'spacing').set(W+'after','70')
        tail = paragraph(body,line=1,size=2)  # Word needs a paragraph after the table
        body.insert(body.index(tbl)+1,tail)
    files[DOC] = xml(doc)
    if media:
        files.update(media)
        files[REL],files[TYPES] = xml(rels),xml(types)
    with ZipFile(dest,'w',ZIP_DEFLATED) as z:
        for key,data in files.items():
            z.writestr(key,data)
