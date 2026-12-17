# 贡献课程模板

## 准备课程包

将可跨项目复用的课程包放在技能目录的 `templates/<课程全名>/`，或让 `$lab-slopper` 根据空白样表创建。项目专用课程包可放在该项目的 `templates/`。无需手动注册课程。Windows PowerShell 中将下文 `python3` 换成 `py -3`。可参考 [操作系统模板](templates/操作系统/)。

| 文件 | 用途 |
| --- | --- |
| `SKILL.md` | 课程字段、素材用法、依赖、构建和验收方法 |
| `report.typ` | 可编辑字段及版式的共同入口 |
| `template.json` | 声明课程别名和原件格式，缺省时只匹配目录名 |
| `example.typ`、`assets/` | 虚构的全字段示例及可分享的配图 |
| `scripts/`、可选的 `Makefile` | 跨平台 `build.py` 构建入口、导出脚本、`blank.doc`、`blank.docx` 或 `blank.pdf` 等必要原件 |

`template.json` 示例

```json
{"aliases": ["计网", "Computer Networks"], "format": "docx"}
```

加载器识别独占一行的 `#let student_name = []` 形式。只定义原表需要的字段。

| 资料 | Typst 变量 |
| --- | --- |
| 学校、学院、专业、年级 | `school`、`college`、`major`、`grade` |
| 班级、姓名、学号 | `class_name`、`student_name`、`student_id` |
| 指导教师、实验组 | `instructor`、`group_name` |
| 课程、实验 | `course_name`、`experiment_name` |

## 提交前检查

- 使用 `pathlib` 处理含中文及空格的路径。确保 Windows 可直接用 Python 构建，避免依赖 Bash、Make 或固定的 Linux 安装路径。
- 在临时副本中从源码构建空白版与示例版，打开最终文件，比较原表、Typst 和 Word 各页。检查图片比例、表头位置、表格可编辑性、代码缩进、教师区和分页。
- 只提交可公开分发的课程包。检查原始文档的作者、修订、批注、隐藏信息，清理图片和示例数据中的真实身份信息。检查脚本中是否存在本机绝对路径。确认学校样表和素材的分发权限。
- 运行 `python3 scripts/lab.py pr 计算机网络` 查看清单。脚本限定在所选课程内，只包含上表列出的源码和资源、`lib/*.typ`、`requirements.txt` 与课程 `LICENSE.md`。支持 Python 和 Shell 构建脚本及 PNG、JPEG、SVG、WebP 素材。缺少必要文件时请先调整课程包或扩展 `scripts/lab.py` 的 `package_files` 并补充测试。

## 发起 Pull Request

安装 GitHub CLI，配置 Git 提交身份并用 `gh auth login` 登录 GitHub。确认要公开发布后运行下方命令，将课程名替换为实际名称。

```bash
python3 scripts/lab.py pr 计算机网络 --publish
```

命令会临时克隆上游 `main`，创建独立分支并仅提交预览清单里的文件，创建或复用个人 Fork，推送分支并用 `gh pr create` 向上游发起 PR。命令会打印分支和 PR 链接。若分支已推送、创建 PR 失败，可在 GitHub 选择该分支继续。当前目录的分支和暂存区不受影响。

此命令用于新增课程。上游已存在同名课程时会停止，修改现有课程请使用常规 Git 分支与 PR 流程。
