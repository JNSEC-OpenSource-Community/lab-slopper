#set page(width: 595.30396pt, height: 841.88977pt, margin: 0pt)
#set text(font: "SimSun", size: 10.5pt, lang: "zh", region: "CN")
#set par(leading: 5pt, spacing: 4pt)
#import "lib/form.typ": form, records

// 可编辑内容
#let course_name = [数据结构]
#let experiment_name = [折半查找]
#let experiment_date = [2026-03-12]
#let class_name = [示例班01]
#let student_name = [示例甲]
#let student_id = [0000000123]
#let instrument_id = [PC-007]

#let purpose = [在升序数组中查找目标值，记录每次比较后留下的区间，检查端点是否会被漏掉。]
// 模拟任务书“实验内容”节原文。正式报告替换为本次任务书原文。
#let tasks = [
  （1）在升序数组中实现折半查找。下标从 0 开始，找到目标值时返回其下标，未找到时返回 −1。

  （2）分别查找数组的首元素、尾元素、中间位置的元素和不存在的值，记录返回值和比较次数。
]
#let program = [
```python
def search(a, target):
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if a[mid] == target:
            return mid
        if a[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1
```
]
#let results = [
  在数组 2、4、7、9、13、17、21 中查找 13，依次比较 9、17、13，返回下标 4。

  #records((("目标值", "预期下标", "返回值", "比较次数"),
    ("13", "4", "4", "3"), ("2", "0", "0", "3"),
    ("21", "6", "6", "3"), ("12", "−1", "−1", "3")))
]
#let reflection = [查找 13 时，第三轮只剩下标 4。若循环条件写成 lo < hi，这一轮就会被跳过。闭区间的两个端点相等时，仍须比较最后一个元素。]

// 版式定义（与 example.typ 共用 lib/form.typ）
#let header = (course_name, experiment_name, experiment_date, class_name,
  student_name, student_id, instrument_id)
#let sections = (purpose, tasks, program, results, reflection)
#metadata((header: header, sections: sections)) <word-fields>
#form(header, sections)
