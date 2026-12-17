# lab-slopper

![只输一行，实验报告就生成了！学生输完「$lab-slopper 写数据结构实验报告」，看到屏幕上的成品后震惊瘫坐](assets/readme-banner.webp)

把课程样表、实验要求和运行记录交给 Agent，生成与样表同格式的实验报告。一个 [Skill 入口](SKILL.md) 管理多门课程。当前内置[操作系统](templates/操作系统/SKILL.md)和[数据结构](templates/数据结构/SKILL.md)，其他课程可在首次使用时根据 DOCX、DOC 或 PDF 空表生成模板。

## TL;DR

在你的 Agent 里执行：

**安装**：

```
帮我安装 Skill https://github.com/JNSEC-OpenSource-Community/lab-slopper
```

**生成报告**：
```
使用 lab-slopper Skill 帮我完成这个实验报告 @lab.pdf
```

**使用数据结构任务书和参考代码写报告**

```text
$lab-slopper 写数据结构实验报告，实验名称为「顺序表的基本操作」。任务书见 @task.pdf，参考代码见 @reference.cpp。
请把任务书中“实验内容”一节的正文原样复制到报告的同名栏目，不另画流程图或示意图。补写程序时沿用参考代码的风格。
```

**生成报告模板**：
```
使用 lab-slopper Skill 帮我生成 C 语言实验报告模板 @tempalte.docx
```

**分享、提交模板**

```text
使用 lab-slopper Skill，把我已生成的「C 语言」实验报告模板贡献到 https://github.com/JNSEC-OpenSource-Community/lab-slopper。

请先预览提交清单，验证空白版和示例可以构建，并检查样表和素材是否可以公开分发。只提交课程模板、构建脚本和可公开的示例素材，排除 INFO.md、真实个人信息和生成的报告。

我授权公开发布通过检查的课程模板。请创建 Pull Request，并把 PR 链接发给我。
```

发布前请使用 `gh auth login` 登录，并确认对课程样表和素材拥有公开分发权限。具体流程见 [贡献指南](CONTRIBUTING.md)。

## 安装与第一次使用

需要 Git、Python 3.10+ 和支持 `SKILL.md` 的 Agent。以下示例使用 Codex 用户级安装。已有本地副本时，直接将 `$LAB` 设为仓库根目录，跳过克隆。

### Windows（PowerShell）

使用 ZIP 包时，把 `lab-slopper` 文件夹解压到 `$HOME\.agents\skills`，跳过下方的 `git clone`。ZIP 版可以本地生成报告，`update` 需要 Git 克隆。

安装 [Git for Windows](https://git-scm.com/download/win)、[Python](https://www.python.org/downloads/windows/)、[Typst](https://github.com/typst/typst/releases) 和 [LibreOffice](https://www.libreoffice.org/download/download-libreoffice/)。操作系统模板导出 DOC 需要 LibreOffice Writer 和安装包自带的 Python。无需 Make 或 WSL。安装后重新打开 PowerShell，确认 `py -3 --version` 和 `typst --version` 可以运行。如果没有 `py` 启动器，可以把下文中的 `py -3` 换成 `python`。

```powershell
$LAB = Join-Path $HOME '.agents\skills\lab-slopper'
git clone https://github.com/JNSEC-OpenSource-Community/lab-slopper.git "$LAB"
py -3 "$LAB\scripts\lab.py" init
notepad.exe "$LAB\INFO.md"
```

在实验材料所在目录运行以下命令。示例检查与逐页比对用到了 PyMuPDF 和 Pillow。`new` 会创建报告副本，编辑其中的 `report.typ` 后再运行 `all`。

```powershell
py -3 -m pip install PyMuPDF Pillow
py -3 "$LAB\templates\操作系统\scripts\build.py" check-example
py -3 "$LAB\scripts\lab.py" new OS --experiment 调度
py -3 ".\reports\操作系统\调度\scripts\build.py" all
```

- `all` 生成 `report.doc`、`report.pdf` 和 `word-preview.pdf`。只需 Typst 预览时可改用 `pdf`，该目标无需 LibreOffice。
- 非默认安装路径可设置 `$env:LO_PROGRAM = 'D:\LibreOffice\program'`。该目录需包含 `soffice.exe` 和 `python.exe`。脚本用自带 Python 调用 UNO，不需要通过 pip 安装 `uno`。
- 个人信息文件支持 UTF-8、带 BOM 的 UTF-8 和带 BOM 的 UTF-16。Typst 源码用 UTF-8 保存，图片采用 `assets/图片.png` 形式的相对路径。重新构建前关闭正在编辑的输出文件。
- 使用 `py -3 "$LAB\scripts\lab.py" update` 更新，使用 `py -3 "$LAB\scripts\lab.py" pr 操作系统` 预览贡献清单。
- [Windows 工作流](.github/workflows/windows.yml) 在推送和 PR 时运行加载器测试。手动运行还会安装 LibreOffice 与 Typst 并构建报告和示例。字体取决于运行环境，使用前建议在目标电脑上运行一次 `check-example`。

### Linux

```bash
git clone https://github.com/JNSEC-OpenSource-Community/lab-slopper.git ~/.agents/skills/lab-slopper
LAB="$HOME/.agents/skills/lab-slopper"
python3 "$LAB/scripts/lab.py" init
```

## 模板查找与输出

1. 从发起任务的目录查找 `./templates/<课程名>/`，再查找安装目录的 `templates/`。每个位置先查课程名，再查 `template.json` 中的别名。匹配忽略大小写、空白和全半角差异。
2. 两处均未命中时，Agent 调用[模板生成器](lab-template-slopper/SKILL.md)，默认在技能安装目录的 `templates/<课程名>/` 下保存课程包，以便跨工作目录复用，再继续本次报告。明确指定项目专用模板时，可保存到项目的 `templates/`。缺少原件时会请你提供样表。
3. 默认将报告副本放到当前目录的 `reports/<课程名>/<实验名>/`。填写后交付 `report.doc`、`report.docx` 或 `report.pdf`，保留 Typst 源码、素材和预览。实验代码、图表和数据留在对应栏目内，教师评价区留空。

## 个人信息

`INFO.md` 保存在加载器安装目录里，跨项目复用。格式见 [INFO.example.md](INFO.example.md)。一行一项，空项跳过，学号保留前导零。本次请求指定的值优先，只有模板已有的字段才会自动填写。需要换人时可让 Agent 本次跳过个人资料。

`INFO.md` 和本仓库的 `reports/` 已加入 `.gitignore`。如果从其他 Git 项目启动，记得在该项目忽略 `reports/` 或用 `--out` 指定项目外的目录。报告源码和导出文件都可能含个人信息。

## 命令行

在仓库根目录执行下面的命令。PowerShell 中将 `python3` 换成 `py -3`。在其他目录使用时，把 `scripts/lab.py` 换成安装目录里的绝对路径。查找和准备报告副本只需 Python 标准库。

```bash
python3 scripts/lab.py list
python3 scripts/lab.py find OS
python3 scripts/lab.py new 操作系统 --experiment 调度
python3 scripts/lab.py new OS --experiment 调度 --no-profile --out ./reports/匿名测试
```

`new` 只准备一个新目录并填写匹配字段，已有目录会受到保护。正文由 Agent 或你在副本的 `report.typ` 中填写。单独运行 `find` 或 `new` 时，缺少模板会返回退出码 `3` 并打印生成器位置，后续生成步骤由 Agent 执行。

### 构建与检查

各门课的依赖和命令以对应的 `SKILL.md` 为准。操作系统模板在 Linux 上使用 Typst 0.15.1、LibreOffice Writer 和匹配 Python 的 `uno` 模块。构建入口是 `scripts/build.py`，Make 可选。字体使用 SimSun、Microsoft YaHei、Times New Roman 和 Consolas。示例检查另需 PyMuPDF，叠图检查还需 Pillow。

```bash
# 编辑副本的 report.typ 后构建正式报告
python3 reports/操作系统/调度/scripts/build.py all

# 在课程包里重建全字段示例并检查分页、代码、图片和表格
python3 templates/操作系统/scripts/build.py check-example

# 不联网运行加载器测试
python3 -m unittest discover -s tests -v
```

示例和空白版的构建产物留在本地。操作系统示例输出 `example.doc`、`example.pdf`、`example-word-preview.pdf`，本机有可用的 ONLYOFFICE 转换器与字体缓存时还会生成 `example-onlyoffice-preview.pdf`。

## 更新与贡献

```bash
python3 scripts/lab.py update
python3 scripts/lab.py pr 计算机网络
```

`update` 从 [GitHub 上游](https://github.com/JNSEC-OpenSource-Community/lab-slopper) 的 `main` 快进更新安装目录。请先处理已跟踪文件的本地改动。命令不会自动提交、暂存或重置你的工作。

`pr` 默认只预览文件清单，发布步骤见 [贡献指南](CONTRIBUTING.md)。代码使用 [MIT 许可证](LICENSE.md)。学校表格、标识、字体及第三方素材的使用与分发遵循各自的授权。
