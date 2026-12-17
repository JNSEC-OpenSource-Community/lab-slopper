#let course = [密码学与信息安全基础]
#let section-titles = ([一、#h(7.5pt)实验内容与目标], [二、#h(7.5pt)实验组网图], [三、#h(7.5pt)实验步骤], [四、#h(7.5pt)实验结果], [五、#h(7.5pt)实验体会])
#let border = 0.5pt + black
#let width = 511.9pt
#let inset = 5.5pt
#let main-fonts = ("Times New Roman", "SimSun", "Noto Serif CJK SC")

#let at(x, y, body) = place(top + left, dx: x * 1pt, dy: y * 1pt, body)
#let label(x, y, body, size: 10.5pt, font: main-fonts) = at(x, y, text(font: font, size: size, top-edge: 0pt, body))

#let header(fields) = block(width: width, height: 97.1pt, breakable: false)[
  #label(22.05, 40.5, [江南大学人工智能与计算机学院实验报告], size: 26pt, font: ("Source Han Sans", "Microsoft YaHei", "Noto Sans CJK SC"))
  #for (y, rows) in (
    (61.5, (
      (0, [课程名称], 43, 157.5, fields.course_name),
      (199.5, [实验名称], 242.5, 315.5, fields.experiment_name),
      (351.75, [实验日期], 394.75, 499, fields.experiment_date),
    )),
    (77.55, (
      (0, [班级], 26.25, 152.25, fields.class_name),
      (168, [姓名], 194.25, 273, fields.student_name),
      (288.75, [学号], 315.5, 407, fields.student_id),
      (412.5, [仪器编号], 457, 499, fields.equipment_id),
    )),
  ) {
    for (start, title, left, right, value) in rows {
      label(5.5 + start, y, title)
      context {
        let metrics = measure(box(text(size: 10.5pt, value)))
        assert(metrics.width < (right - left) * 1pt and metrics.height < 14pt,
          message: "表头字段「" + title.text + "」超出一行，请缩写并在正文保留完整内容。")
      }
      label(5.5 + left, y, value)
      at(5.5 + left, y + 1.35, line(length: (right - left) * 1pt, stroke: 0.5pt))
    }
  }
  #label(5.5, 93.6, [实验报告要求])
  #for (i, item) in ([1．实验目的], [2．实验要求], [3．实验步骤], [4．程序清单], [5．运行情况], [5．实验体会]).enumerate() {
    label(84.25 + i * 68.2, 93.6, item)
  }
]

#let blank-body = block(width: width, height: 242.1pt, breakable: false)[
  #for (i, title) in section-titles.enumerate() {
    label(5.5, 19.8 + i * 45.9, title, size: 15pt)
  }
]

#let filled-body(sections) = block(width: width, inset: (x: inset, y: 5pt), breakable: true)[
  #set par(leading: 4pt, spacing: 4pt)
  #set block(above: 4pt, below: 4pt)
  #show raw: set text(font: ("Consolas", "DejaVu Sans Mono"), size: 9pt)
  #show raw.where(block: true): set par(leading: 3pt)
  #set table(inset: 4pt, stroke: 0.5pt, fill: (_, y) => if y == 0 { rgb("eeeeee") })
  #for (title, section) in section-titles.zip(sections) {
    block(above: 9pt, below: 5pt, sticky: true, text(size: 15pt, title))
    if section == [] { v(14pt) } else { section }
  }
]

#let teacher = block(width: width, height: 47.3pt, breakable: false)[
  #for x in (73.1, 91.3, 109.6, 127.8, 146.1, 164.3, 182.6, 200.8, 219.1, 237.3, 255.6, 301.3, 392.6, 420) {
    at(x, 0, line(end: (0pt, 47.3pt), stroke: border))
  }
  #for (x, y, title) in (
    (12.65, 26.95, [教师评价]), (78.55, 26.95, [优]), (115.05, 26.95, [良]),
    (151.55, 26.95, [中]), (188.05, 26.95, [及]), (188.05, 42.55, [格]),
    (224.55, 13.15, [不]), (224.55, 28.75, [及]), (224.55, 44.35, [格]),
    (266.5, 13.15, [教师]), (266.5, 28.75, [签名]), (400.35, 13.15, [日]), (400.35, 28.75, [期]),
  ) { label(x, y, title, size: 12pt) }
]

#let report(course_name: [], experiment_name: [], experiment_date: [], class_name: [], student_name: [], student_id: [], equipment_id: [], sections: ([], [], [], [], []), body) = {
  set page(width: 595.304pt, height: 841.89pt, margin: (left: 41.7pt, right: 41.704pt, top: 75.15pt, bottom: 72pt))
  set text(font: main-fonts, size: 10.5pt, lang: "zh", region: "CN")
  set par(justify: false)
  let fields = (
    course_name: if course_name == [] { course } else { course_name },
    experiment_name: experiment_name, experiment_date: experiment_date,
    class_name: class_name, student_name: student_name, student_id: student_id, equipment_id: equipment_id,
    sections: sections,
  )
  [#metadata(fields) <word-fields>]
  let content = if sections.all(section => section == []) { blank-body } else { filled-body(sections) }
  table(
    columns: (width,), inset: 0pt, stroke: border,
    table.cell(breakable: false, header(fields)),
    table.cell(breakable: true, content),
    table.cell(breakable: false, teacher),
  )
  body
}
