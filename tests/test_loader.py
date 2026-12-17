"""Offline tests. Git operations use throwaway repositories, never GitHub."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import lab
import upstream


class LoaderTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        # Windows TEMP can use a short path (RUNNER~1) while the CLI resolves it.
        self.base = Path(tmp.name).resolve()
        self.work = self.base / 'work'
        self.work.mkdir()
        self.root = self.base / 'loader'
        shutil.copytree(ROOT / 'scripts', self.root / 'scripts')
        shutil.copy(ROOT / 'INFO.example.md', self.root)
        self.cli = self.root / 'scripts/lab.py'
        self.course = self.root / 'templates/操作系统'
        self.course.mkdir(parents=True)
        (self.course / 'template.json').write_text(json.dumps({'aliases': ['OS']}))
        (self.course / 'SKILL.md').write_text('test')
        (self.course / 'report.typ').write_text('#let student_id = []\n#let major = []\n#let student_name = []\n')
        env = patch.dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1',
                         GIT_AUTHOR_NAME='test', GIT_AUTHOR_EMAIL='test@example.org',
                         GIT_COMMITTER_NAME='test', GIT_COMMITTER_EMAIL='test@example.org')
        env.start()
        self.addCleanup(env.stop)

    def invoke(self, *args, expected=0):
        result = subprocess.run([sys.executable, self.cli, *args], cwd=self.work, capture_output=True, encoding='utf-8')
        self.assertEqual(result.returncode, expected, result.stderr)
        return result.stdout + result.stderr

    def test_lookup_and_fallback(self):
        self.assertEqual(self.course, Path(self.invoke('find', 'ｏｓ').strip()).resolve())
        local = self.work / 'templates/操作系统'
        shutil.copytree(self.course, local)
        self.assertEqual(local, Path(self.invoke('find', 'OS').strip()).resolve())
        (self.course / 'template.json').write_text('invalid fallback')
        self.assertEqual(local, Path(self.invoke('find', 'OS').strip()).resolve())
        (self.course / 'template.json').unlink()
        missing = self.invoke('find', '电路', expected=3)
        self.assertIn(str(self.root / 'lab-template-slopper/SKILL.md'), missing)
        self.assertIn(str(self.root / 'templates/电路'), missing)
        self.assertNotIn(str(self.work / 'templates/电路'), missing)
        shutil.copytree(local, self.work / 'templates/操作系统乙')
        self.assertIn('多个模板', self.invoke('find', 'OS', expected=1))
        self.invoke('find', '../outside', expected=1)

    def test_profile_copy_isolation(self):
        self.invoke('init')
        info = self.root / 'INFO.md'
        info.write_text('- 学号：0012\n- 专业：计算机\n- 姓名：张#[]"\\\n', encoding='utf-8-sig')
        self.invoke('init')
        logs = self.invoke('new', 'OS', '--experiment', '测试')
        out = self.work / 'reports/操作系统/测试'
        source = (out / 'report.typ').read_text(encoding='utf-8')
        self.assertIn('#text("0012")', source)
        self.assertIn('计算机', source)
        self.assertIn(json.dumps('张#[]"\\', ensure_ascii=False), source)
        self.assertNotIn('0012', logs + (self.course / 'report.typ').read_text(encoding='utf-8'))
        self.invoke('new', 'OS', '--experiment', '测试', expected=1)
        self.invoke('new', 'OS', '--no-profile', '--out', 'anonymous')
        self.assertNotIn('0012', (self.work / 'anonymous/report.typ').read_text(encoding='utf-8'))
        self.invoke('new', 'OS', '--out', 'templates/test', expected=1)

    def test_portable_paths(self):
        for bad in ('C:folder', 'con.txt', '名字.', '目录 ', 'A|B', 'ABC*', 'COM2'):
            with self.assertRaises(ValueError):
                lab.component(bad)
        (self.root / 'INFO.md').write_text('- 学号：000123', encoding='utf-16')
        scripts = self.course / 'scripts'
        scripts.mkdir()
        (scripts / 'blank.doc').write_bytes(b'blank')
        (scripts / 'build.py').touch()
        self.invoke('new', 'OS', '--experiment', '调度: 测试', '--out', '报告 副本')
        result = self.work / '报告 副本/scripts'
        self.assertEqual((result / 'blank.doc').read_bytes(), b'blank')
        self.assertTrue((result / 'build.py').exists())
        self.assertIn('000123', (result.parent / 'report.typ').read_text(encoding='utf-8'))

    def test_update_fast_forward(self):
        repo = self.base / 'main'
        repo.mkdir()
        upstream.run(repo, 'git', 'init', '-q', '-b', 'main')
        def commit(name):
            (repo / name).write_text(name)
            upstream.run(repo, 'git', 'add', name)
            upstream.run(repo, 'git', 'commit', '-qm', name)
        commit('README.md')
        upstream.run(self.base, 'git', 'clone', '-q', repo, self.work)
        info = self.work / 'INFO.md'
        info.write_text('private')
        with patch.object(upstream, 'UPSTREAM', str(repo)):
            commit('SKILL.md')
            upstream.update(self.work)
            self.assertTrue((self.work / 'SKILL.md').exists())
            commit('INFO.md')
            with self.assertRaises(ValueError):
                upstream.update(self.work)
            self.assertEqual(info.read_text(encoding='utf-8'), 'private')
            (self.work / 'README.md').write_text('local changes')
            with self.assertRaisesRegex(ValueError, '未提交'):
                upstream.update(self.work)

    def test_pr_scope(self):
        for name in ('INFO.md', 'report.doc', 'example.pdf', 'notes.md', 'private.txt'):
            (self.course / name).write_text('private')
        preview = self.invoke('pr', 'OS')
        self.assertNotIn('INFO.md', preview)
        self.assertNotIn('report.doc', preview)
        self.assertIn('仅预览', preview)
        files = list(lab.package_files(self.course))
        self.assertEqual({str(p) for p in files}, {'SKILL.md', 'template.json', 'report.typ'})
        real = upstream.run
        calls = []
        def offline(directory, *args):
            if args[:3] == ('gh', 'repo', 'clone'):
                real(self.base, 'git', 'init', '-q', '-b', 'main', args[4])
                return real(args[4], 'git', 'commit', '-qm', 'initial', '--allow-empty')
            if args[0] == 'gh':
                calls.append(args)
                return {('api', 'user'): 'student', ('repo', 'view'): upstream.REPO}.get(args[1:3], '')
            if 'push' in args:
                self.assertEqual(set(real(directory, 'git', 'ls-files', '-z').strip('\0').split('\0')),
                                 {f'templates/操作系统/{p.as_posix()}' for p in files})
                return ''
            return real(directory, *args)
        with patch.object(upstream, 'run', offline):
            upstream.contribute(self.course, files, True)
        self.assertEqual(calls[-1][:3], ('gh', 'pr', 'create'))

    @unittest.skipIf(os.name == 'nt', '创建符号链接需要开发者模式或管理员权限')
    def test_reject_links(self):
        (self.course / 'assets').symlink_to(self.work)
        with self.assertRaises(ValueError):
            list(lab.package_files(self.course))
