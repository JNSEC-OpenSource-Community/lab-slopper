#import "lib/form.typ": report

#let experiment_content = [
  本示例使用虚构身份和测试数据。用 `hashlib` 计算 SHA-256 摘要，比较单字节修改前后的结果。

  核对测试向量时，比较完整的 64 位十六进制字符串。
]
#let topology = [
  本地单机实验。Python 从文件读取字节，计算摘要后与参考值比较。

  #image("assets/hash-flow.png", width: 320pt)
  图 1　单机摘要计算与核对流程
]
#let experiment_steps = [
  保存下列程序并运行 `python digest_demo.py`，记录各文件的摘要。

  ```python
  from hashlib import sha256
  from pathlib import Path

  def file_digest(path):
      with path.open("rb") as file:
          return sha256(file.read()).hexdigest()

  for name, sample in (("01", b"abc"), ("02", b"abd"), ("03", b"")):
      path = Path(f"sample-{name}.bin")
      path.write_bytes(sample)
      print(name, file_digest(path))
  ```
]
#let experiment_results = [
  #table(
    columns: (50pt, 96pt, 347pt),
    [编号], [输入字节], [SHA-256（十六进制）],
    [01], [abc], [ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad],
    [02], [abd], [a52d159f262b2c6ddb724a61840befc36eb30c88877a4030b65cbe86298449c9],
    [03], [空输入], [e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855],
  )

  #image("assets/digest-compare.png", width: 320pt)
  图 2　单字节修改前后的摘要前缀
]
#let reflection = [
  摘要比较依赖原始字节和可信参考值。记录测试样本时应写明编码和换行方式。

  `abc` 与 `abd` 只差一个字节，得到的摘要仍明显不同。对更大的文件可以分块调用
  `update()`，所得摘要应与一次读入相同。
]

#show: report.with(
  course_name: [密码学与信息安全基础],
  experiment_name: [SHA-256 摘要],
  experiment_date: [2026/01/08],
  class_name: [虚构计科 01 班],
  student_name: [示例同学],
  student_id: [0012345678],
  equipment_id: [PC-07],
  sections: (experiment_content, topology, experiment_steps, experiment_results, reflection),
)
