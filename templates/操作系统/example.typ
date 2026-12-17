// 用 make example 生成。姓名、学号、日期及进程参数均为排版示例。
#let student_name = [张示例]
#let student_id = [0000123456]
#let class_name = [计科2601]
#let course_name = [操作系统]
#let experiment_name = [调度]
#let experiment_date = [2026.12.16]
#let report_year = [2026]
#let report_month = [12]
#let report_day = [17]

#let experiment_purpose = [比较先来先服务（FCFS）和非抢占式短作业优先（SJF）对等待时间的影响。]
#let experiment_content = [
  设三个进程同时到达，按 P1、P2、P3 入队，分别需要 6、3、1 ms 的 CPU 时间。忽略切换开销，画出两种策略的执行顺序，计算各进程的等待时间及其平均值。
  ```python
  def mean_wait(order):
      elapsed = 0
      total = 0
      for duration in order:
          total += elapsed
          elapsed += duration
      return total / len(order)

  jobs = [6, 3, 1]
  print(f"FCFS = {mean_wait(jobs):.2f} ms")
  print(f"SJF  = {mean_wait(sorted(jobs)):.2f} ms")
  ```
]
#let flowchart = [
  两种策略使用相同的输入和计时方法，只改变进程的执行顺序。 \
  #image("assets/flow.png", width: 350pt)
]
#let analysis = [
  P3 在 FCFS 下等待 9 ms，在 SJF 下立即运行。P1 则多等了 4 ms。 \
  #image("assets/timeline.png", width: 225pt)
]
#let run_status = [
  平均等待时间从 5.00 ms 降至 1.67 ms。两次调度都在第 10 ms 完成。
  #table(
    columns: (1fr, 1fr, 1fr, 1fr), align: center, inset: 2pt, stroke: 0.5pt,
    [进程], [服务时间（ms）], [FCFS（ms）], [SJF（ms）],
    [P1], [6], [0], [4],
    [P2], [3], [6], [1],
    [P3], [1], [9], [0],
    [平均值], [3.33], [5.00], [1.67],
  )
]
#let reflection = [起初我把完成时间当成了等待时间。对照时间轴后，我发现还要减去进程实际占用 CPU 的时间。]
