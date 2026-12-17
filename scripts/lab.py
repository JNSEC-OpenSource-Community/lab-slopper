#!/usr/bin/env python3
"""Local course discovery and report preparation. The agent authors the report."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
PROFILE = {'学校': 'school', '学院': 'college', '专业': 'major', '年级': 'grade',
           '班级': 'class_name', '姓名': 'student_name', '学号': 'student_id',
           '指导教师': 'instructor', '实验组': 'group_name'}


def component(name):
    if (not name.strip() or name.startswith('.') or name.endswith((' ', '.')) or
            any(c in '/\\:*?"<>|' or not c.isprintable() for c in name) or
            re.fullmatch(r'(?:CON|PRN|AUX|NUL|(?:COM|LPT)[1-9¹²³])', name.split('.')[0].rstrip(), re.I)):
        raise ValueError('请输入可用作 Windows 文件夹名称的课程名或实验名。实验标题包含特殊字符时请用 --out 指定目录')
    return name


def normalize(name):
    return ''.join(unicodedata.normalize('NFKC', name).casefold().split())


def libraries():
    for base in dict.fromkeys([Path.cwd() / 'templates', ROOT / 'templates']):
        if base.is_dir():
            yield [p for p in sorted(base.iterdir()) if p.is_dir() and not p.name.startswith('.')]


def metadata(path):
    meta = path / 'template.json'
    if not meta.exists():
        return {}
    data = json.loads(meta.read_text(encoding='utf-8-sig'))
    aliases = data.get('aliases', []) if isinstance(data, dict) else None
    if not isinstance(aliases, list) or not all(isinstance(a, str) for a in aliases):
        raise ValueError(f'{meta} 的 aliases 应为字符串数组')
    return data


def lookup(name):
    key = normalize(component(name))
    for library in libraries():
        matches = [p for p in library if key == normalize(p.name)]
        if not matches:
            matches = [p for p in library if key in map(normalize, metadata(p).get('aliases', []))]
        if matches:
            break
    else:
        return None
    if len(matches) != 1:
        raise ValueError('匹配到多个模板，请指定完整课程名：' + '、'.join(p.name for p in matches))
    path = matches[0]
    for required in ('SKILL.md', 'report.typ'):
        if not (path / required).is_file():
            raise ValueError(f'{path} 缺少 {required}，请先修复，避免覆盖已有模板')
    return path


def read_profile(path):
    result = {}
    if path.is_file():
        raw = path.read_bytes()
        encoding = 'utf-16' if raw.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig'
        for line in raw.decode(encoding).splitlines():
            match = re.fullmatch(r'\s*[-*]?\s*([^：:]+?)\s*[:：]\s*(.+?)\s*', line)
            if match and match[1] in PROFILE and match[2].strip():
                result[PROFILE[match[1]]] = match[2].strip()
    return result


def package_files(path):
    """Allow only reusable template inputs, never a generated report or personal profile."""
    component(path.name)
    if path.is_symlink() or path.parent.is_symlink():
        raise ValueError(f'请使用实际模板目录：{path}')
    for file in sorted(path.rglob('*')):
        rel = file.relative_to(path)
        if file.is_symlink():
            raise ValueError(f'模板含符号链接：{rel}')
        if (not file.is_file() or file.name == 'INFO.md' or
                any(x.startswith('.') or x == '__pycache__' for x in rel.parts)):
            continue
        if (rel.as_posix() in {'SKILL.md', 'template.json', 'Makefile', 'report.typ', 'example.typ',
                         'requirements.txt', 'LICENSE.md', 'scripts/blank.doc', 'scripts/blank.docx',
                         'scripts/blank.pdf'} or
                (rel.parts[0] == 'scripts' and file.suffix in ('.py', '.sh')) or
                (rel.parts[0] == 'assets' and file.suffix.lower() in ('.png', '.jpg', '.jpeg', '.svg', '.webp')) or
                (file.suffix == '.typ' and rel.parts[0] == 'lib')):
            yield rel


def prepare(path, out, experiment, profile):
    files = list(package_files(path))
    # Use a Typst string literal so user-provided punctuation cannot change markup.
    values = {**profile, 'course_name': path.name, 'experiment_name': experiment}
    source = (path / 'report.typ').read_text(encoding='utf-8-sig')
    filled = []
    for key, value in values.items():
        if not value:
            continue
        literal = json.dumps(value, ensure_ascii=False)
        source, count = re.subn(rf'(?m)^#let {key}[ \t]*=[ \t]*\[\]',
                                lambda _: f'#let {key} = [#text({literal})]', source, count=1)
        if count:
            filled.append(key)
    out = out.resolve()
    if any(out.is_relative_to((base / 'templates').resolve()) for base in (Path.cwd(), ROOT)):
        raise ValueError('请将个人报告保存到 templates 之外')
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    for rel in files:
        dest = out / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if rel.name == 'report.typ' and len(rel.parts) == 1:
            dest.write_text(source, encoding='utf8')
        else:
            shutil.copy2(path / rel, dest)
    print(f'已创建 {out}\n已填字段：' + ', '.join(filled))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    commands.add_parser('list', help='列出课程模板与别名')
    commands.add_parser('init', help='在加载器根目录创建本地 INFO.md')
    commands.add_parser('update', help='从上游 main 快进更新')
    pr = commands.add_parser('pr', help='预览课程贡献清单，--publish 发布至 GitHub')
    pr.add_argument('course')
    pr.add_argument('--publish', action='store_true')
    commands.add_parser('find', help='定位课程或返回生成器路径').add_argument('course')
    new = commands.add_parser('new', help='在新目录准备报告，交给 Agent 填写并构建')
    new.add_argument('course')
    new.add_argument('--experiment', default='')
    new.add_argument('--out', type=Path)
    new.add_argument('--no-profile', action='store_true')
    args = parser.parse_args()
    if args.action == 'list':
        for library in libraries():
            for path in library:
                print(path.name, ', '.join(metadata(path).get('aliases', [])), path, sep='\t')
    elif args.action == 'init':
        info = ROOT / 'INFO.md'
        if not info.exists():
            with info.open('x', encoding='utf8') as f:
                f.write((ROOT / 'INFO.example.md').read_text(encoding='utf-8-sig'))
            info.chmod(0o600)
        print(info)
    elif args.action == 'update':
        from upstream import update
        update(ROOT)
    else:
        path = lookup(args.course)
        if path is None:
            print(f'未找到模板。请按 {ROOT / "lab-template-slopper/SKILL.md"} 生成到 '
                  f'{ROOT / "templates" / args.course} 后重试。', file=sys.stderr)
            return 3
        if args.action == 'find':
            print(path)
        elif args.action == 'pr':
            from upstream import contribute
            contribute(path, list(package_files(path)), args.publish)
        else:
            profile = {} if args.no_profile else read_profile(ROOT / 'INFO.md')
            out = args.out or Path('reports') / path.name / component(args.experiment or 'report')
            prepare(path, out, args.experiment, profile)
    return 0


if __name__ == '__main__':
    for stream in (sys.stdout, sys.stderr):
        if not stream.isatty():
            stream.reconfigure(encoding='utf-8')
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
