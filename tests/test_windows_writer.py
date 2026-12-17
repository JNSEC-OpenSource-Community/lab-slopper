"""Exercise Windows discovery without requiring LibreOffice for loader unit tests."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'templates/操作系统/scripts'))
from windows_writer import program_dir


class WindowsWriterTest(unittest.TestCase):
    def test_find_bundled_python(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder) / '安装 测试'
            program = base / 'LibreOffice/program'
            program.mkdir(parents=True)
            for binary in ('soffice.exe', 'python.exe'):
                (program / binary).touch()
            with patch.dict(os.environ, {'ProgramFiles': str(base)}, clear=True):
                self.assertEqual(program_dir(), program.resolve())
            with patch.dict(os.environ, LO_PROGRAM=str(program)):
                self.assertEqual(program_dir(), program.resolve())
                (program / 'python.exe').unlink()
                with self.assertRaisesRegex(FileNotFoundError, 'LO_PROGRAM'):
                    program_dir()
