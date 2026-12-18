# 试跑与真实资料

Python 3.10+、NumPy、SciPy。脚本和模拟数据位于本技能目录，输出写入用户工作区中已存在的目录，使用未占用的新文件名。把命令中的相对路径换成对应的绝对路径并加引号。未安装依赖时先报告，用户要求只审设计时不运行。

教学模拟为 1000 名独立客服，每人一行，id 唯一。access 表示随机分配开通权限，0 未开通，1 开通。score 为基线评分，months 为基线任职月数，band 为初始评分低于 60 分的 low 和其余 high，quintile 按基线得分升序等分为五组，solved 为随访时平均每小时解决的问题数。数据特意用于演示显著性误读，不是论文数据。

## 四条命令

1. 两组。默认试跑，比较低分组减高分组。
python scripts/analyze.py group assets/demo.csv --id id --treatment access --outcome solved --by band --reference high --out two.json

2. 五组。以最高组为参照，先查 joint_equal_effects，再查各组 minus_reference.p_holm。
python scripts/analyze.py group assets/demo.csv --id id --treatment access --outcome solved --by quintile --reference 5 --out five.json

3. 连续交互。原单位斜率，报告评分每上升 1 分两组平均差的变化。四分位位置的局部估计仅在两臂范围重叠时给出。
python scripts/analyze.py slope assets/demo.csv --id id --treatment access --outcome solved --by score --out slope.json

4. 探索性样本外比较。仅限简单个体随机试验，每人获分配概率相同、独立且无干扰。用固定种子分为训练集和验证集。仅用训练集，分别在处理和对照中对基线特征做线性拟合，两种预测之差为得分。取训练集得分中位数作阈值，在验证集中比较高低预测效应组。预先固定特征、种子和模型，禁止挑选分割结果。此为单次分样教学程序，并非论文的多次分样与聚合推断。
python scripts/analyze.py learn assets/demo.csv --id id --treatment access --outcome solved --features score months --seed 42 --out learn.json

## 限制

UTF-8 CSV，输入列名由参数指定。需一个独立单位一行、处理为 0/1、结果为数值。group 使用原有组别标签，2 至 20 组，每侧至少两人仅是计算下限。脚本采用组别截距与组别处理斜率，等价于饱和交互。异方差稳健 HC3，使用残差自由度的双侧 t 检验及近似 Wald F。ci95 是逐项区间。Holm 只覆盖本轮各组相对参考组的比较，不覆盖其他结局与规格。small_cell 为任一格小于 20 的提醒，无通用阈值。斜率模式假设线性并包含两项主效应。检查缺失编码、重叠与高杠杆，不得忽略报错。

仅适用于无控制、无权重、无聚类的简单线性设定。观察数据的组内均值差只能写成描述性结果。严禁用行号掩盖重复单位。多期面板、聚类试验、DID、IV、复杂权重或有控制模型均需另写程序。结果 JSON 包含输入哈希、样本和估计，不会生成图表。
