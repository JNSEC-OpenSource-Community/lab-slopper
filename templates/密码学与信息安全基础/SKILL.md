---
name: jnu-cryptography-and-information-security-lab-report
description: 使用江南大学密码学与信息安全基础课程模板，编辑 Typst 字段并导出 Word 97 DOC 实验报告。
---

# 密码学与信息安全基础实验报告

由课程《实验报告模板.doc》清理得到。样表内含一份已填的 VLAN 实验。空白版沿用原表的学院标题、课程名称、报告要求、五个正文标题和教师评价行。日期、班级、姓名、学号、仪器编号和实验正文留空。原表要求中的两个「5」保留。空白表使用行内表格，可随填写的正文跨页。

使用 `lab.py new "密码学与信息安全基础" --experiment "实验名称"` 建立报告副本，或在独立目录中复制 `report.typ`、`lib/` 和 `scripts/`。运行示例另需复制 `example.typ` 与 `assets/`。手工填写 Word 时可直接另存 `report.doc`。需要从源码重建时，应在副本里编辑 `report.typ` 的变量。

| 变量 | 填写内容 |
| --- | --- |
| `course_name`、`experiment_name`、`experiment_date` | 课程名称默认填本课程。实验名称及日期用单行文字 |
| `class_name`、`student_name`、`student_id`、`equipment_id` | 班级、姓名、学号、仪器编号。学号和编号使用文字以保留前导零 |
| `experiment_content` | 实验内容、目的与要求 |
| `topology` | 实验组网图。单机实验可放运行环境与数据流程图 |
| `experiment_steps` | 实验步骤和程序清单 |
| `experiment_results` | 运行情况、实测数据、结果表和配图 |
| `reflection` | 实验体会。正式报告须填写，优先采用用户心得，缺少时结合本次题目、实现和已有结果，说明具体操作、适用条件或收获。调试经历与实测结论须有材料支持 |

缺少身份信息或实测结果时保留对应空位。预览报表头超宽时，在表头缩写并在「实验内容与目标」里写全称。教师评价、评级勾选、签名及日期均留给教师填写。

新制作的图片和表格默认用黑白或灰度，用户或任务书明确要求彩色时按要求制作。原图和实际运行截图保留原色。

正文支持普通文字、空行、`#linebreak()`、带语言标记的围栏代码块、相对路径图片和按行排列的原生 `#table`。`#image("assets/figure.png", width: 320pt)` 指定宽或高中的一项，Word 导出保持纵横比，图片实际尺寸上限为宽 500 pt、高 630 pt。表格首行为表头，单元格使用纯文本。用绝对 `pt` 值为每一列指定宽度时，Word 按该比例分列，其余列宽写法在 Word 中等宽。需要续写时直接在相应变量中增加段落，预览中检查正文、图片题注和教师区的分页。

## 构建

依赖 Python 3.10+、Typst 0.14+ 和 LibreOffice Writer。Linux 需要同版本 LibreOfficeKit 和 Python UNO，Python 应能 `import uno`。Windows 可用 PowerShell，将命令中的 `python3` 换成 `py -3`，并安装带自带 Python 的 LibreOffice。可以用 `LO_PROGRAM` 指定 LibreOffice 的 `program` 目录。预览使用宋体、Times New Roman、思源黑体和 Consolas，Typst 源码提供 CJK 和等宽后备字体。

```sh
python3 scripts/build.py all
python3 scripts/build.py pdf
python3 scripts/build.py doc
python3 scripts/build.py example
python3 scripts/build.py check-example
```

- `all` 生成主交付 `report.doc`、重开的 Word 预览 `word-preview.pdf` 和 Typst 预览 `report.pdf`。
- `pdf` 单独构建 Typst 预览。`doc` 生成主交付与 Word 预览。
- `example` 使用 `example.typ` 单独生成 `example.doc`、`example-word-preview.pdf` 和 `example.pdf`。示例使用虚构身份、自制示意图及 SHA‑256 测试向量。
- `check-example` 构建示例并通过 PyMuPDF 检查字段、代码缩进、摘要、两张图和教师区。可用 `python3 -m pip install PyMuPDF` 安装该检查依赖。

## 版式验收

基准为 LibreOffice 26.8 在 Linux 中直接打开并导出原 DOC。原件标题在该环境使用思源黑体替代黑体。清理原件示例正文后，空白 DOC 和 Typst 均为一页 A4。按 144 dpi 检查了空白重开预览与 Typst 预览，两份预览的主体边框和表头基线接近。在 1191 × 1684 像素的渲染图中有 2,905 个差异像素，集中在下划线、若干字形和线段端点。两种 PDF 引擎记录的 A4 纸张尺寸另有小于 0.001 pt 的数值差。按页查看填写版时，以重开 DOC 生成的 `word-preview.pdf` 为 Word 版式参考。Windows 和 Microsoft Word 的渲染尚未实测。
