#set page(width: 595.30396pt, height: 841.88977pt, margin: 0pt)
#set text(font: "SimSun", size: 10.5pt, lang: "zh", region: "CN")
#set par(leading: 5pt, spacing: 4pt)
#import "lib/form.typ": form, diagram, records

// 可编辑内容
#let course_name = []
#let experiment_name = []
#let experiment_date = []
#let class_name = []
#let student_name = []
#let student_id = []
#let instrument_id = []

#let purpose = []
#let tasks = []
#let program = []
#let results = []
#let reflection = []

// 版式定义（与 example.typ 共用 lib/form.typ）
#let header = (course_name, experiment_name, experiment_date, class_name,
  student_name, student_id, instrument_id)
#let sections = (purpose, tasks, program, results, reflection)
#metadata((header: header, sections: sections)) <word-fields>
#form(header, sections)
