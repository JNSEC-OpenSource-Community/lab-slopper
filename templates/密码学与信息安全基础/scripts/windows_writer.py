"""Run Writer in an isolated profile using the Python shipped with LibreOffice."""
from contextlib import contextmanager
import os
from pathlib import Path
import shutil
import subprocess
import time
import uuid


def program_dir():
    configured = os.environ.get('LO_PROGRAM')
    if configured:
        candidates = [Path(configured)]
    else:
        candidates = [Path(os.environ[key]) / 'LibreOffice' / 'program'
                      for key in ('ProgramW6432', 'ProgramFiles', 'ProgramFiles(x86)') if key in os.environ]
        binary = shutil.which('soffice.exe')
        if binary:
            candidates.append(Path(binary).parent)
    for path in candidates:
        if all((path / name).is_file() for name in ('soffice.exe', 'python.exe')):
            return path.resolve()
    raise FileNotFoundError('请安装 Windows 版 LibreOffice Writer 及自带 Python，或将 LO_PROGRAM 设置为含 soffice.exe 和 python.exe 的 program 目录')


@contextmanager
def writer(folder):
    import uno
    from com.sun.star.beans import PropertyValue
    from com.sun.star.connection import NoConnectException

    local = uno.getComponentContext()
    resolver = local.ServiceManager.createInstanceWithContext('com.sun.star.bridge.UnoUrlResolver', local)
    endpoint = f'pipe,name=lab_slopper_{uuid.uuid4().hex};urp;StarOffice.ComponentContext'
    program = program_dir()
    binary = program / 'soffice.com'
    if not binary.is_file():
        binary = program / 'soffice.exe'
    command = [binary, '-env:UserInstallation=' + (folder / 'profile').as_uri(),
               '--headless', '--norestore', '--nodefault', '--nofirststartwizard', '--accept=' + endpoint]
    process = subprocess.Popen(command)
    desktop = None
    try:
        deadline = time.monotonic() + 45
        while True:
            try:
                ctx = resolver.resolve('uno:' + endpoint)
                break
            except NoConnectException:
                if time.monotonic() >= deadline or process.poll() not in (None, 0):
                    raise RuntimeError('LibreOffice Writer 启动失败，请检查安装目录和 Python 组件')
                time.sleep(0.25)
        desktop = ctx.ServiceManager.createInstanceWithContext('com.sun.star.frame.Desktop', ctx)
        options = (PropertyValue('Hidden', 0, True, 0), PropertyValue('MacroExecutionMode', 0, 0, 0),
                   PropertyValue('UpdateDocMode', 0, 0, 0))
        doc = desktop.loadComponentFromURL((folder / 'source.doc').as_uri(), '_blank', 0, options)
        if doc is None:
            raise RuntimeError('LibreOffice 无法打开 Word 原件')
        try:
            yield doc, ctx
        finally:
            doc.close(True)
    finally:
        try:
            if desktop is not None:
                desktop.terminate()
        finally:
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.terminate()
                process.wait(timeout=10)
