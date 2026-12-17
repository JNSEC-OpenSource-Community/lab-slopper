"""Opt-in Git operations for the lab-slopper loader."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import uuid

REPO = 'JNSEC-OpenSource-Community/lab-slopper'
UPSTREAM = f'https://github.com/{REPO}.git'


def run(directory, *args):
    return subprocess.check_output(args, cwd=directory, encoding="utf-8").strip()


def update(root):
    if (not (root / '.git').exists() or
            run(root, 'git', 'branch', '--show-current') != 'main'):
        raise ValueError('请在 lab-slopper 的 Git 克隆中使用 main 分支更新')
    if run(root, 'git', 'status', '--porcelain', '-uno'):
        raise ValueError('本地有未提交的更改，已停止更新')
    run(root, 'git', 'fetch', '--no-tags', UPSTREAM, 'main')
    target = run(root, 'git', 'rev-parse', 'FETCH_HEAD')
    if run(root, 'git', 'ls-tree', '--name-only', target, '--', 'INFO.md', 'reports'):
        raise ValueError('上游包含本地资料或报告路径，已停止更新')
    print(run(root, 'git', 'merge', '--ff-only', '--no-overwrite-ignore', target))


def contribute(template, files, publish):
    course = Path('templates') / template.name
    print(f'{template} → {REPO} main')
    for rel in files:
        print(course / rel)
    if not publish:
        print('仅预览。检查空表、示例、图片及文档元数据，确认可以公开后使用 --publish。')
        return
    title = f'添加课程模板「{template.name}」'
    branch = 'template-' + uuid.uuid4().hex[:12]
    with tempfile.TemporaryDirectory() as temp:
        base = Path(temp)
        clone = base / 'lab-slopper'
        run(base, 'gh', 'repo', 'clone', REPO, clone, '--', '--depth=1', '--branch=main')
        target = clone / course
        if target.parent.is_symlink() or target.is_symlink() or target.exists():
            raise ValueError(f'上游已存在 {course} 或路径异常，停止添加')
        run(clone, 'git', 'switch', '-c', branch)
        for rel in files:
            dest = target / rel
            dest.parent.mkdir(exist_ok=True, parents=True)
            shutil.copy2(template / rel, dest)
        run(clone, 'git', '--literal-pathspecs', 'add', '--', course.as_posix())
        staged = run(clone, 'git', 'diff', '--cached', '--name-only', '-z').rstrip('\0').split('\0')
        if set(staged) != {(course / rel).as_posix() for rel in files}:
            raise ValueError('实际暂存文件与模板清单不同，已停止发布')
        run(clone, 'git', 'commit', '-m', title)
        login = run(clone, 'gh', 'api', 'user', '--jq', '.login')
        run(clone, 'gh', 'repo', 'fork', REPO, '--clone=false', '--remote=false')
        fork = f'{login}/lab-slopper'
        if run(clone, 'gh', 'repo', 'view', fork, '--json', 'parent', '--jq',
               '.parent.owner.login + "/" + .parent.name').casefold() != REPO.casefold():
            raise ValueError('个人仓库的上游不匹配，未推送')
        run(clone, 'git', '-c', 'credential.https://github.com.helper=!gh auth git-credential',
            'push', f'https://github.com/{fork}.git', f'HEAD:refs/heads/{branch}')
        print(f'已推送到 {fork} 的 {branch}', flush=True)
        print(run(clone, 'gh', 'pr', 'create', '--repo', REPO, '--base', 'main',
                  '--head', f'{login}:{branch}', '--title', title,
                  '--body', f'新增 `{course}/`。使用方法与构建步骤见该目录的 SKILL.md。'))
