---
name: jnu-operating-systems-lab-report
description: 使用江南大学人工智能与计算机学院的操作系统实验报告 Typst 模板，填写封面、表头、报告表格中的六个正文栏目，导出与原模板同格式的可编辑 Word 97 DOC 和 PDF 预览。
---

# 操作系统实验报告

将本目录的 `report.typ`、`Makefile` 及完整的 `scripts/` 目录复制到报告项目，在副本中修改「可编辑内容」区域。模板使用 Typst 0.15.1 校验。编译前用 `typst fonts` 确认 `SimSun`（宋体）、`Microsoft YaHei`（微软雅黑）和 `Times New Roman` 可用。

- `student_name` 与 `student_id` 同时用于封面和表头。`class_name`、`course_name`、`experiment_name` 和 `experiment_date` 只用于表头。把学号和日期当作文字填，例如 `#let experiment_date = [2026.12.17]`。封面日期分别填 `report_year`、`report_month` 和 `report_day`，单位已印好。
- `experiment_purpose`、`experiment_content`、`flowchart`、`analysis`、`run_status`、`reflection` 依次对应实验目的、实验内容与要求、流程图与模块调用、实验分析、运行情况和实验体会。可根据给定题目与代码撰写目的、要求、流程和原理分析。缺失的个人信息与实测结果留空。正式报告须填写实验体会，有用户心得时优先采用，否则根据本次题目、实现和已有结果撰写，可结合具体策略或边界条件分析。调试经历与实测结论须有材料支持。
- 贴图时把用户提供的文件拷到项目的 `assets/` 目录，例如 `#image("assets/运行结果.png", height: 28pt)`。新制作的图片和表格默认用黑白或灰度，用户或任务书明确要求彩色时按要求制作。原图和实际运行截图保留原色。代码使用带语言名的 Typst 围栏代码块。所有正文、代码、图和数据表都放入六个栏目中，不另设附页。
- 六栏共享正文格的可用高度。表头字段过长时把全称写在正文中。超高时先调整图片和段距，保留代码和数据，复查文字可读性与教师评价区。

## 查看全字段示例

`example.typ` 提供全部 15 个可编辑字段，`report.typ` 是共同的编译入口。示例使用虚构的姓名、学号、日期和进程参数，教师评价区留空。正式报告使用用户提供的资料，示例仅供排版和语法参考。

复制示例时另带上 `example.typ` 与 `assets/`。在课程目录运行 `python scripts/build.py example`，生成 `example.doc`、`example.pdf` 和从 DOC 重新导出的 `example-word-preview.pdf`。示例不会改写 `report.*`。代码使用 `Consolas` 字体。

运行 `python scripts/build.py check-example` 可重建示例并用 PyMuPDF 检查两份预览。它核对两页的字段、图表位置、表格数据、代码文字和缩进。本机有 ONLYOFFICE 转换器及字体缓存时，命令也会从最终 DOC 生成 `example-onlyoffice-preview.pdf` 并检查分页。逐页查看生成的预览，确认封面没有表头，第二页的报告标题在表头上方。第二页表格的第 2 至第 5 栏依次包含 Python 代码、流程图、进程时间轴和等待时间表。修改示例结构时同步更新 `scripts/check_example.py`。

## 构建和验收

**主交付文件为 `report.doc`**，原件是二进制 Word 97 格式。项目中的 `scripts/blank.doc` 保留原始版式，导出脚本从 Typst 的 `<word-fields>` 读取当前值填回原生表格，空白时直接保留原件。构建会重写输出文件，注意保留用户已有的手改 Word 版本。

在报告项目根目录运行 `python scripts/build.py all`。将 `all` 换成 `doc` 可单独导出 DOC，换成 `pdf` 仅编译 Typst 预览。使用 Python 3.10+ 和 Typst 0.15.1，示例检查另需 PyMuPDF。

- Windows PowerShell 中使用 `py -3 .\scripts\build.py all`。DOC 导出需要 Windows 版 LibreOffice Writer，程序会查找它自带的 Python。自定义安装时设置 `$env:LO_PROGRAM = 'D:\LibreOffice\program'`，其中应有 `python.exe`、`soffice.exe`。重新构建前关闭已打开的输出文件。
- Linux 中使用 `python3 scripts/build.py all` 或 `make all`。DOC 导出需要匹配系统 Python 的 `uno` 模块和 LibreOfficeKit。默认库目录为 `/usr/lib/libreoffice/program`，其他路径可通过 `LO_PROGRAM` 指定。
- 自定义 ONLYOFFICE 安装时可设置 `ONLYOFFICE_X2T` 指向转换器可执行文件，`ONLYOFFICE_FONTS` 指向含 `AllFonts.js` 的字体缓存目录。

跨格式内容可使用普通文本、段落、换行、标题、代码块和本地 PNG/JPEG 图片。图片用 pt 单独指定宽或高。将 `#table` 直接放入相应正文栏目，使用等宽列，按行填满纯文本单元格，避免合并单元格。Word 将第一行作为表头，代码按等宽文本显示。脚本拒绝未支持的 Typst 元素，遇到报错时保留信息并改用兼容表达，重新构建。

打开重新读取 DOC 产生的 `word-preview.pdf` 和 Typst 产生的 `report.pdf`，逐页核对日期、表头、六栏、图片、教师评价。Word 会自行换行，填入内容后两种预览的间距可能有差异。检查图片上下沿、数据表边界与代码缩进，确认所有正文都在表格内。交付 `report.doc`，并保留 Typst 源码、构建文件、所用图片和预览。
