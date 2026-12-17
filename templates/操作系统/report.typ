#set page(width: 595.30396pt, height: 841.8898pt, margin: 0pt)
#set text(font: "SimSun", size: 12pt, lang: "zh", cjk-latin-spacing: none)
#set par(leading: 5pt, justify: false)

// ==================== 可编辑内容 ====================
// 全字段示范及配图、表格、代码见 example.typ，运行 make example 生成。
#let student_name = []
#let student_id = []
#let class_name = []
#let course_name = []
#let experiment_name = []
#let experiment_date = []
#let report_year = []
#let report_month = []
#let report_day = []

#let experiment_purpose = []
#let experiment_content = []
#let flowchart = []
#let analysis = []
#let run_status = []
#let reflection = []

// ==================== 版式定义 ====================
// make example 以示例字段覆盖上方空字段，复用同一份版式。
#let demo = sys.inputs.at("example", default: "0") == "1"
#let values = if demo {
  import "example.typ" as sample
  sample
} else {
  (student_name: student_name, student_id: student_id, class_name: class_name,
   course_name: course_name, experiment_name: experiment_name, experiment_date: experiment_date,
   report_year: report_year, report_month: report_month, report_day: report_day,
   experiment_purpose: experiment_purpose, experiment_content: experiment_content,
   flowchart: flowchart, analysis: analysis, run_status: run_status, reflection: reflection)
}
// 同一份内容也交给 Word 导出脚本。metadata 不占页面空间。
#metadata((
  student_name: values.student_name, student_id: values.student_id, class_name: values.class_name,
  course_name: values.course_name, experiment_name: values.experiment_name, experiment_date: values.experiment_date,
  year: values.report_year, month: values.report_month, day: values.report_day,
  sections: (values.experiment_purpose, values.experiment_content, values.flowchart, values.analysis, values.run_status, values.reflection),
)) <word-fields>

// 坐标单位为 pt，y 指文字基线。宋体按原件的字号 / 30 描边。
#let at(x, y, body) = place(top + left, dx: x * 1pt, dy: y * 1pt, body)
#let label(x, y, body, size: 12, bold: false, tracking: 0pt) = at(x, y, text(
  size: size * 1pt, top-edge: 0pt, tracking: tracking,
  stroke: if bold { size * 1pt / 30 } else { none }, body,
))
#let western(body, bold: false) = text(font: "Times New Roman", weight: if bold { "bold" } else { "regular" }, body)
#let field(x, y, width, body, size: 12) = context {
  if body != [] {
    let value = text(size * 1pt, top-edge: 0pt, body)
    assert(measure(value).width <= width * 1pt, message: "表头或日期字段过长，请精简并在表内正文写明全称：" + repr(body))
    at(x, y, value)
  }
}
#let rule(x, y, w, h, stroke: 0.5pt) = at(x, y, line(end: (w * 1pt, h * 1pt), stroke: stroke))

// 封面
#at(213.75, 119.901, text(font: "Microsoft YaHei", weight: "bold", size: 42pt, top-edge: 0pt)[江南大学])
#label(117.75, 204.451, [人工智能与计算机学院], size: 36, bold: true)
#label(225.75, 344.851, [操作系统], size: 36, bold: true)
#label(225.75, 422.851, [实验报告], size: 36, bold: true)
#for (y, title, value) in ((516.501, [姓名：], values.student_name), (578.901, [学号：], values.student_id)) {
  label(180.1, y, title, size: 18, bold: true)
  field(237, y - 2, 183.05, value, size: 18)
  rule(237, y + 0.4, 183.05, 0.1, stroke: 0.75pt)
}
#label(230.25, 734.901, [年], size: 18, bold: true)
#label(293.25, 734.901, [月], size: 18, bold: true)
#label(347.25, 734.901, [日], size: 18, bold: true)
#field(176.25, 734.901, 54, values.report_year, size: 18)
#field(254.25, 734.901, 39, values.report_month, size: 18)
#field(314.25, 734.901, 33, values.report_day, size: 18)

#pagebreak()
// 报告表头与外框
#label(135.75, 95.301, [江南大学人工智能与计算机学院实验报告], size: 18, bold: true)
#for y in (110.5508, 744.8508) { rule(84.35, y, 464.9, 0) }
#for y in (208.1508, 705.4508) { rule(84.85, y, 463.9, 0) }
#for x in (84.6, 549) { rule(x, 110.3008, 0, 634.8) }
#let shift = if values.course_name == [] { 0 } else { 6 }
#for (x, y, title, start, width, value) in (
  (90.1, 138.551, [课程名称：], 150.1, 48, values.course_name),
  (198.1 + shift, 138.551, [实验名称：], 258.1 + shift, 42, values.experiment_name),
  (300.1 + shift, 138.551, [实验日期#h(6pt)：], 366.1 + shift, 169, western(values.experiment_date)),
  (90.1, 155.901, [班级：], 126.1, 66, values.class_name),
  (192.1, 155.901, [姓名：], 228.1, 48, values.student_name),
  (276.1, 155.901, [学号：], 312.1, 229, western(values.student_id)),
) {
  label(x, y, title, bold: true)
  field(start, y, width, value)
}
#label(90.1, 187.051, [实验报告要求：], tracking: 0.192pt)
#for (x, y, number, title, tracking) in (
  (175.7, 187.051, [1.], [实验目的], 0.192pt),
  (246.3, 187.051, [2.], [实验内容与要求], 0.192pt),
  (359.85, 187.051, [3.], [流程图与模块调用], 0.192pt),
  (485.6, 187.051, [4.], [实验分析], 0.192pt),
  (90.1, 205.301, [5.], [运行情况], 0pt),
  (153.1, 205.301, [6.], [实验体会], 0pt),
) {
  label(x, y, western(number))
  label(x + if tracking == 0pt { 9 } else { 9.2 }, y, title, tracking: tracking)
}

// 空白表沿用原件各标题基线。填写后，各栏按实际内容共享同一个正文格。
#let sections = (
  (231.851, [实验目的], values.experiment_purpose),
  (328.651, [实验内容与要求], values.experiment_content),
  (447.951, [流程图与模块调用], values.flowchart),
  (540.101, [实验分析], values.analysis),
  (589.051, [运行情况], values.run_status),
  (648.701, [实验体会], values.reflection),
)
#context {
  let columns = sections.map(((y, title, body)) => if body == [] { [] } else {
    block(width: 453.4pt, above: 0pt, below: 0pt)[
      #set text(size: 10.5pt)
      #set par(leading: 4pt, spacing: 3pt)
      #set block(above: 2pt, below: 2pt)
      #show raw: set text(font: "Consolas", size: 9pt)
      #show raw: set par(leading: 2.5pt)
      #set table(fill: (_, y) => if y == 0 { rgb("eeeeee") })
      #body
    ]
  })
  let heights = columns.map(c => measure(c).height / 1pt)
  let blank = heights.sum() == 0
  let gap = (701 - 213 - heights.sum()) / 6 - 16
  assert(gap >= 0, message: "正文超过报告表格高度，请调整表内图片尺寸、段距或文字。")
  let top = 213
  for (i, (original, title, body)) in sections.enumerate() {
    let y = if blank { original } else { top + 10 }
    let digit = [#(i+1).]
    if i == 1 {
      label(90.1, y, [#digit#title], bold: true)
    } else {
      label(90.1, y, western(digit, bold: true))
      label(99.1, y, title, bold: true)
    }
    if body != [] { at(90.1, y + 5, columns.at(i)) }
    top += heights.at(i) + 16 + gap
  }
}

// 教师评价区，单元格边框沿用原件坐标。
#for x in (144, 162, 180, 198, 216, 234, 252, 270, 288, 324, 342, 378, 432, 468.3) { rule(x, 705.2008, 0, 39.4) }
#for (x, y, title) in (
  (90.1, 733.251, [教师评价]), (149.5, 731.551, [优]),
  (185.5, 731.551, [良]), (221.5, 731.551, [中]),
  (257.5, 719.451, [及]), (257.5, 734.651, [格]),
  (293.5, 719.451, [不及]), (293.5, 734.651, [格]),
  (347.5, 719.451, [教#h(4.24pt)师]), (347.5, 734.651, [签名]),
  (437.5, 731.551, [日期]),
) { label(x, y, title, size: 10.5) }
