---
name: lab-template-slopper
description: 将用户提供的 DOCX、旧版 DOC 或 PDF 实验报告样表复刻成可编辑的 Typst 课程模板，生成课程 SKILL.md、同格式报告与含图表代码的全字段示例并逐页验收。用于新建或校准模板，已有模板的报告填写交给课程 skill。
---

# 实验报告模板生成

## Windows 与 Linux

生成课程包时提供跨平台 Python 3.10+ 构建入口 `scripts/build.py`，支持 `all`、`pdf`、`example`、`check-example` 及原件格式对应的目标。使用 `pathlib`、UTF-8 和参数列表传递路径，兼容中文和空格。Windows PowerShell 用 `py -3` 或 `python`，无需 Make。文中的 `$work` 指临时目录，Windows 中使用 `$env:TEMP` 下的独立子目录。Word 导出可参考操作系统课程的 `scripts/windows_writer.py`，将依赖脚本复制到新课程包并适配原件。验证 Windows 导出时说明实际使用的平台。

## 取得基准

1. 从封面、表头或用户说明确定课程全名。在指定输出目录下用课程名建文件夹，保留中文。遇到已有成果时先核对用户是否要求更新。原件保持不变，中间转换件和压力测试放临时目录。
2. 有用户指定的打印版 PDF 时以它为视觉基准。否则用 Word 或 LibreOffice 直接把原件导出 PDF，记录引擎和缺字替换。示例命令为 `libreoffice -env:UserInstallation=file:///tmp/独立配置目录 --headless --convert-to pdf --outdir "$work" "$src"`。Windows 可运行 `& "$env:ProgramFiles\LibreOffice\program\soffice.com" --headless --convert-to pdf --outdir "$work" "$src"`。旧 DOC 另转一份 DOCX 供解析，避免用二次转换的 PDF 作基准。
3. 读取 DOCX 压缩包中的 `word/document.xml`、`styles.xml`、页眉页脚、主题和相关媒体。沿样式继承链核对中西文字体、字号（半磅）、加粗、段距、空段、缩进、分页、合并单元格和行高。twip 除以 20 得 pt，自动行距以 240 为单倍。以实际渲染核对字体和表格位置，留意原件本身的不对称。
4. 用 Python 3、PyMuPDF 和 Pillow 执行下列命令。`$skill` 是本文件所在目录。用图像工具打开每一页 PNG，对照 txt 中从左上角起算的基线坐标、字形和线段。PDF 同一位置出现填充和描边通常代表合成粗体。

```sh
python "$skill/scripts/proof.py" "$ref" --out "$work/source"
typst fonts
```

## 编写课程包

- 在 `<课程名>/report.typ` 沿用 JNU 数据结构样例的组织方式。先 `#set page/text/par`，再用 `// 可编辑内容` 集中定义 `#let student_name = []` 等表头和各栏目内容，最后用 `// 版式定义` 封装样式、表头、正文及教师区。栏目和顺序以当前原件为准。重复字段共享变量。空白版保留原件的固定文字，与全字段示例分开输出。
- 用原生文字、表格和线条。仅真实图形可作为资源随附，禁止把页面截图或转曲文字用作底图。固定表单可用 `place` 配合 `text(top-edge: 0pt)` 对齐基线。正文用可分页布局，或给定栏高并在超限时明确报错及提供续写办法。禁止默默裁剪或覆盖下一栏。
- 同目录写 `SKILL.md`，frontmatter 使用唯一的小写英文短横线 name 和含课程名的 description。说明复制哪些文件到工作目录、字段对应关系、缺项处理、素材相对路径、字体依赖、编译命令、长内容处理、教师区保护及检查方法。只引用实际交付的功能。

## 接入 lab-slopper

- 加载器调用时默认在 `lab-slopper` 技能目录的 `templates/<课程全名>/` 生成，用户指定项目专用模板时使用该项目的 `templates/`。在课程包中保留 `report.typ` 和课程 `SKILL.md`。提供 `template.json`，例如 `{"aliases":["计网"],"format":"docx"}`。每个个人资料变量用独立行 `#let student_name = []` 的形式，字段名和可复制资源清单见[贡献指南](../CONTRIBUTING.md)。真实资料只写入用户报告副本。
- 用 `python "$skill/../scripts/lab.py" find "课程全名"` 核对命中目录。执行 `new` 在临时目录创建副本，验证必要文件可以随加载器复制并完成构建。完成后回到加载器继续本次报告。

## 保持原件格式

**主交付必须与原件格式相同**。检查文件签名。DOCX 输出 `report.docx`，Word 97 DOC 输出 `report.doc`，PDF 输出 `report.pdf`。保留 `report.typ` 和课程 `SKILL.md`。Word 输入时另提供 Typst PDF 预览。不要靠改扩展名实现转换。

- 将原始空表随课程包保存，构建时在副本填充。给课程包配可执行的导出脚本和构建命令，在课程说明中写明依赖、可编辑区域、支持的内容和主交付格式。保证其他 agent 只需编辑 Typst 字段，能重新导出同格式的已填报告。可以在模板内用 `#metadata((student_name: student_name, ...)) <word-fields>` 汇总字段，使用 `typst eval 'query(<word-fields>).first().value' --in report.typ --format json` 获取内容树，避免用正则猜测 Typst 源码。未支持的元素要明确报错。
- DOCX 优先用 python-docx 或 OOXML 在原始段落和单元格内替换文字，保留 run 样式、空行、原生表格、页眉、浮动对象和分节。DOC 优先通过 Word 或 LibreOffice UNO 直接编辑原件副本，按 `MS Word 97` 保存。特别检查跨格式转换可能丢失的画线、文本框和表格锚点。空字段时可原样保留原件，试填时必须验证内容确实写入。
- 将实际输出的 Word 重新打开并导出独立的 `word-preview.pdf`。在工作区之外使用本技能时也应随课程包提供所需的全部脚本与空表，不能依赖临时路径或其他课程的文件。

## 生成可复现的全字段示例

1. 每个课程包同时交付空白版和 `example` 示例版。让示例与空白版共用版式和导出脚本，提供独立的示例构建命令，避免覆盖正式报告。在课程 `SKILL.md` 写明示例入口、所需素材、命令和支持范围。
2. 以课程相关的一个小实验贯穿示例。逐一填满可编辑的身份、日期、表头、每个正文栏目，包含中英文、前导零、换行和多行段落。使用显然虚构的示例身份，保留教师评价、签名等教师专用区。说明示例数据的性质，避免混入正式交付的个人报告。
3. 随包提供至少两张本地示意图、带表头和多行数据的原生表格、带语言标记和嵌套缩进的多行代码块。对表单式报告，将全文、图片、原生嵌套表格和代码放在报告表格对应栏目中，不另设附页。按实际内容分配栏高，超长时让表格自身跨页延续。检查浮动外表是否使嵌套表格错位，必要时在填写版将外表改为行内表格。确保图片按比例显示、表格仍可编辑、代码可选择复制。
4. 实际构建 `example.typ` 对应的示例报告，扩展名与原件一致。重新打开最终文件导出预览，与 Typst 示例逐页看图。有独立封面时，检查封面是否混入表头、正文是否从指定页开始。遇到浮动表格，检查保存后的锚点和分页符顺序，优先用用户实际使用的编辑器复核。核对所有字段、图与标题顺序、表格行列和每格内容、代码缩进、分页、评价栏。自动检查可辅助比对字段与几何关系，仍要看图。修复发现的问题后重跑。记录已验证的格式、限制及未通过项。

## 空白版逐页验收

```sh
typst compile "$course/report.typ" "$course/report.pdf"
python "$skill/scripts/proof.py" "$ref" "$course/report.pdf" --out "$work/check"
```

Word 课程还要用 `word-preview.pdf` 作为候选再比一次。每轮使用新的检查目录。用图像工具看每页原图、候选图和 overlay（红为原件独有、蓝为候选独有），放大 diff 的非白区域。先校纸张和分页，再校边框、基线、字形、标点与字距。重复编译和看图直到差异消除或找到具体原因。脚本非零退出表示运行失败或页面几何不符，退出成功仍需检查差异像素和图片。缺图像能力时明确注明未验收。

另用临时副本检查长段落和超限字段，验证换行、续页或明确报错。交付空白版、全字段示例版、两版的同格式文件、源码、图片、课程说明、构建文件及预览。报告基准来源、检查分辨率与残差，只有实际零差异才能声明该分辨率下像素一致。
