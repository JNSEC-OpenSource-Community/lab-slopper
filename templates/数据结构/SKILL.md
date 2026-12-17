---
name: jnu-data-structures-lab-report
description: 用江南大学人工智能与计算机学院单页样表编写数据结构实验报告，支持 Word 导出、Typst 预览和含折半查找图表代码的示例。
---

# 数据结构实验报告

## 创建副本

从实验材料所在目录调用 lab-slopper 的 `scripts/lab.py new 数据结构 --experiment 折半查找`。模板位于技能目录的 `templates/数据结构/`，可跨项目复用。无需个人资料时加 `--no-profile`。加载器仍会填课程名和指定的实验名。如需完全空白的表格，直接复制本包 `scripts/blank.docx`。手动创建可编辑工程时复制 `report.typ`、`example.typ`、`SKILL.md`、`template.json`、`requirements.txt` 和完整的 `lib/`、`scripts/`、`assets/`。只在副本内修改个人内容。

## 填写 report.typ

保留变量名、`word-fields` 元数据与版式调用。编辑文件上半部方括号里的内容。

### 报告内容要求

表头填写课程名称、实验名称、实验日期、班级、姓名、学号和仪器编号，分别对应 `course_name`、`experiment_name`、`experiment_date`、`class_name`、`student_name`、`student_id`、`instrument_id`。

原样表要求写明实验目的、实验要求、实验步骤、程序清单、运行情况、流程图和实验体会。沿用正文的五个栏目及原顺序填写。

| 正文栏目 | 字段 | 填写要求 |
| --- | --- | --- |
| 实验目的 | `purpose` | 说明本次实验要掌握的数据结构或算法，以及要实现或验证的目标。 |
| 实验内容 | `tasks` | 写明题目要求、输入输出、所选数据结构和实现步骤。在本栏目放置流程图，标出主要判断、分支和循环。 |
| 程序清单 | `program` | 放入与本次实验对应的源代码，标注编程语言，保留代码原有的缩进和换行。 |
| 运行情况 | `results` | 记录实际测试的输入、预期结果与实际输出。按题目需要覆盖正常情况和边界情况，可附测试表或运行截图。 |
| 实验体会 | `reflection` | 结合实际实现，说明遇到的问题、定位与解决过程，以及对所用数据结构或算法的理解。 |

运行数据、截图和实验体会以实际材料为准。填写报告时，缺失的表头字段留空，缺失的正文内容标为“待补充”，并在交付时列明缺项。空白模板的字段保留 `[]`。教师评价、等级、签名和日期留给教师填写。

### 字段格式与素材

表头使用单行纯文本。仪器编号可放 6 个汉字，其余各 7 个，两个半角英文字符或数字约占一个汉字。保留学号前导零。构建时字段过长会报错，缩写后在正文补全。正文可用空行分段、反斜杠加空格换行，也可用 `#text("纯文本")`。包含特殊符号的程序使用带语言标记的三反引号多行代码块，缩进用空格。

在对应栏目中独立成段调用 `#diagram("assets/search.png", "图 1　查找流程", width: 348)`。支持 PNG、JPEG，宽度以 pt 计，最多 450，等比高度最多 570，超限时调小宽度或分图。数据表用 `#records((("输入", "输出"), ("13", "4"), ("12", "−1")))`，每行使用等量字符串，首行为表头。其他富文本元素可能无法导出，遇到报错时换为以上写法。填写正文后外表改为行内表格，按内容续页，不另附图表或代码。长代码按语法换行，宽表按列拆分。

## 构建与检查

需要 Python 3.10+、Typst CLI、LibreOffice Writer、宋体、微软雅黑、Times New Roman、Consolas。使用 `python3 -m pip install -r requirements.txt` 安装 Python 依赖。Windows PowerShell 将 `python3` 换为 `py -3`，确保 `typst` 以及 `soffice` 可用。以下命令从副本目录运行。

```sh
python3 scripts/build.py all
python3 scripts/build.py docx
python3 scripts/build.py pdf
python3 scripts/build.py example
python3 scripts/build.py check-example
```

`all` 生成可编辑的 `report.docx`、Typst 预览 `report.pdf`、由 LibreOffice 重开 Word 文件导出的 `word-preview.pdf`。`docx` 仅生成 Word 及其预览，`pdf` 仅生成 Typst 预览。无 LibreOffice 时可加 `--no-preview` 跳过 Word 预览。重新构建将覆盖同名产物，保留修改请编辑源码。

`example` 与 `check-example` 单独构建 `example.typ`，使用 `assets/search.png` 和 `assets/trace.png`。示例身份、日期、设备均为虚构，数据来自演示数组。输出为 `example.docx`、`example.pdf`、`example-word-preview.pdf`。后一个命令还检查示例完整性。构建会核对 Word 表头、正文、缩进、表格、图片数量和教师区。交付前逐页查看 Word 预览，检查字形、行尾、图注、代码、分页、教师区，必要时在提交用的编辑器中复核。

## 本次校验

原件直接用 Linux LibreOffice 26.8.2.2 导出基准。空表副本仅清理了文档属性中的作者等信息。标题指定的新宋体-18030 在本机由微软雅黑粗体代显。PyMuPDF 以 144 dpi 对比，空白 Word 预览与基准零像素差，Typst 0.15.1 空表在两个标题笔画边缘各差一级灰度。两版示例均为一页，长段落测试均为三页。填入正文后两个引擎的换行、代码颜色、行距和分页位置可能不同，以最终 Word 渲染为准。未在 Windows 或 Microsoft Word 中实测。
