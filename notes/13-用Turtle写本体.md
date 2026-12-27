# 第 13 篇　用 Turtle 写下类、个体和关系

## 这篇要会什么

能读懂教学本体里的一段 Turtle，并按同样格式补上一个度量的类型、所属过程和可分组对象。

## 供应链里的一个场面

**Turtle** 是一种把三元组写成文本的格式。教学本体 [`例子/ontology.ttl`](例子/ontology.ttl) 就是用这种格式写的。

先看文件开头的前缀：

```turtle
@prefix : <http://isc.askdata.local/ontology#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
```

`:实际销量` 是缩写，完整名字是 `http://isc.askdata.local/ontology#实际销量`。前缀只是为了少写长名字。同一个对象在各文件里要用同一个标准名。

再看实际销量怎样登记：

```turtle
:实际销量 a :Measure, owl:NamedIndividual ;
  rdfs:label "实际销量"@zh ;
  skos:definition "客户实际买走、按销售口径确认的数量。它不等于已经出货的数量，也不等于已经开票的数量。"@zh ;
  :measuredIn :交付 ;
  :alignOn :月份, :BU, :客户, :料号, :尺寸 .
```

逐行读：

1. `a :Measure, owl:NamedIndividual`：它是一个度量，也是一个具名个体。少写 `owl:NamedIndividual`，有的登记程序会当它没登记。
2. `rdfs:label`：给人看的标准名。
3. `skos:definition`：给人判断口径的定义。
4. `:measuredIn :交付`：所属过程。
5. `:alignOn ...`：可以按哪些对象分组。

类的写法类似，只是类型写成 `owl:Class`，并用 `rdfs:subClassOf` 挂到上位类下面。例如 `:Customer` 是业务对象的子类。

## 动手步骤

1. 打开教学本体，找到 `:出货数量`。
2. 按实际销量的五行，把出货数量也读一遍。
3. 在纸上为“出货数量”重写这五行。定义要写清：仓库实际发出去的数量。
4. 检查有没有写 `owl:NamedIndividual`。
5. 检查 `:measuredIn` 是否指向 `:交付`，`:alignOn` 是否包含 `:客户` 和 `:料号`。

本篇先要求会读、会照着写。真正改文件前，先在纸上写对。

## 小练习

1. `:交付 a :DeliveryProcess, owl:NamedIndividual` 这句话在说交付是类，还是个体？
2. 为什么度量个体要同时写成 `:Measure` 和 `owl:NamedIndividual`？
3. 如果 `:alignOn` 后面写了 `:客户名称`，而模型规定名称只是客户的属性，错在哪里？

下一篇把定义、标准名和别名分开写，避免三个位置互相顶替。

[第 12 篇](12-三元组.md) · [目录](目录.md) · [第 14 篇](14-定义标准名和别名.md)
