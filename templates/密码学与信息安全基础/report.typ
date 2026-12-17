#import "lib/form.typ": report

// 可编辑内容
#let course_name = []
#let experiment_name = []
#let experiment_date = []
#let class_name = []
#let student_name = []
#let student_id = []
#let equipment_id = []

#let experiment_content = []
#let topology = []
#let experiment_steps = []
#let experiment_results = []
#let reflection = []

// 版式定义
#show: report.with(
  course_name: course_name,
  experiment_name: experiment_name,
  experiment_date: experiment_date,
  class_name: class_name,
  student_name: student_name,
  student_id: student_id,
  equipment_id: equipment_id,
  sections: (experiment_content, topology, experiment_steps, experiment_results, reflection),
)
