// 图片和数据表的参数同时用于 Word 和 Typst，宽度以 pt 计。
#let diagram(file, caption, width: 396) = metadata((kind: "image", file: file, caption: caption, width: width))
#let records(rows) = metadata((kind: "table", rows: rows))
#let headings = ("实验目的：", "实验内容：", "程序清单：", "运行情况：", "实验体会：")
#let at(x, y, value, size: 10.5pt) = place(top + left, dx: x * 1pt, dy: y * 1pt,
  text(size: size, top-edge: 0pt, bottom-edge: 0pt, value))
#let rule(x,y,x2,y2) = place(top + left, dx: x * 1pt, dy: y * 1pt,
  line(end: ((x2 - x)*1pt, (y2 - y)*1pt), stroke: 0.5pt))
#let title = at(135.75,94.75075,text(font: "Microsoft YaHei", weight: "bold")[江南大学人工智能与计算机学院实验报告],size:18pt)
#let label(s) = text(size:14pt, stroke:0.46667001pt, s)
#let details(vals) = {
  let labels = ("课程名称", "实验名称", "实验日期", "班    级", "姓    名", "学号", "仪器编号")
  for (i,v) in vals.enumerate() {
    let x = (89.85,210.6,336.6,89.85,210.6,336.6,436.35).at(i)
    let y = if i < 3 {153.00075} else {168.20075}
    let n = if i == 6 {6} else {7}
    at(x, y, labels.at(i))
    let start = x + if i == 5 {21} else {42}
    at(start, y, "＿"*n)
    if v != [] {
      at(start, y - 0.8, box(width:n*10.5pt, align(center, v)))
    }
  }
  at(89.85,181.40075,"实验报告要求",size:9pt)
  for (i,s) in ("实验目的","实验要求","实验步骤","程序清单","运行情况","流程图","实验体会").enumerate() {
    let x = (157.35,213.6,265.35,317.1,368.85,420.6,463.35).at(i)
    at(x,181.40075,text(font:"Times New Roman",str(i+1)+"."),size:9pt)
    at(x+6.75,181.40075,s,size:9pt)
  }
}
#let teacher = {
  for x in (143.7,161.8,179.7,197.8,215.7,233.7,251.8,269.7,287.8,323.7,341.8,377.8,431.8,468) {
    rule(x,691.90075,x,731.30075)
  }
  for (x,s) in ((93.15,"教师评价"),(149.2,"优"),(185.2,"良"),(221.2,"中"),(439.5,"日期")) {
    at(x,718.00075,s)
  }
  for (x,a,b) in ((257.25,"及","格"),(293.25,"不及","格"),(349.35,"教师","签名")) {
    at(x,710.40075,a)
    at(x,725.60075,b)
  }
}
#let form(header, sections) = {
  set text(font: "SimSun", size:10.5pt)
  if sections.all(v => v == []) {
    title
    details(header)
    for y in (126.95075,731.55075) { rule(84.15,y,549.05,y) }
    for y in (194.85075,692.15075) { rule(84.65,y,548.55,y) }
    for x in (84.4,548.8) { rule(x,126.70075,x,731.80075) }
    for (i,s) in headings.enumerate() {
      at(89.85,(221.20075,291.30075,353.60075,420.25075,486.90075).at(i),label(s))
    }
    teacher
  } else {
    set page(margin:(left:84.4pt,right:46.5pt,top:72pt,bottom:72pt))
    place(dx:-84.4pt, dy:-72pt,block(width:595pt,height:120pt,title))
    v(54.95pt)
    let body = {
      show metadata: m => {
        let d = m.value
        if d.kind == "image" {
          block(width:100%,breakable:false,above:5pt,below:5pt)[
            #align(center)[#image("/"+d.file,width:d.width*1pt) #v(3pt) #text(size:9pt,d.caption)]
          ]
        } else if d.kind == "table" {
          table(columns:(1fr,)*d.rows.first().len(),stroke:0.5pt,align:center,
            fill:(_,y)=>if y == 0 {rgb("eeeeee")}, inset:4pt,
            table.header(..d.rows.first()),..d.rows.slice(1).flatten())
        }
      }
      show raw: set text(font:("Consolas","SimSun"),size:9.5pt)
      show raw.where(block:true): set par(leading:3pt)
      for (i,s) in headings.enumerate() {
        block(sticky:true,above:8pt,below:5pt,label(s))
        sections.at(i)
        parbreak()
      }
    }
    table(columns:(464.4pt,),stroke:0.5pt,inset:0pt,
      block(height:67.9pt,width:100%,place(dx:-84.4pt,dy:-126.95pt,block(width:595pt,height:195pt,details(header)))),
      table.cell(breakable:true,inset:(x:5.45pt,y:8pt),body),
      table.cell(breakable:false,block(height:39.4pt,width:100%,place(dx:-84.4pt,dy:-692.15pt,block(width:595pt,height:732pt,teacher)))))
  }
}
