# 脚本与推断口径

在解压后的技能目录运行。Python 3.10 以上。points 仅用标准库，demo 和 data 另需 NumPy、SciPy。输出路径须为新目录。脚本离线运行，不改源数据。

## 用三个数字核算点估计

```sh
python scripts/conley.py points --beta 0.0946 --first 0.2127 --sd 0.7232 --bounds 0.005 0.010 --out point_check
```

以四舍五入的示例参数计算，第一档系数约为 0.0621 至 0.1271，第二档约为 0.0296 至 0.1596。未使用原始数据，不能重建论文区间。

## 模拟练习

```sh
python scripts/conley.py demo --out demo_check
```

固定随机种子，2400 行模拟观测、120 个聚类。检查 summary.csv 中 0、0.04、0.08 三档，比较点估计范围与区间并集。grid.csv 保留每个 γ 的结果。模拟参数不适用于真实研究。

## 脱敏 CSV

```sh
python scripts/conley.py data --csv analysis.csv --y ln_y --x policy --z iv --controls size age --fe city year --cluster city --bounds 0.002 0.005 0.01 --grid 201 --out my_uci
```

示例列名需替换。CSV 为 UTF-8，每行一条基准估计样本观测。Y、X、Z 及控制项必须是数值列。分类固定效应逐列给出，交互固定效应须事先准备好类别列。省略 --controls 或 --fe 表示不加相应项。始终含截距。显式生成虚拟变量，仅适合小规模满秩设计。数据中的数值型缺失码须自行清理。统一样本和单例处理后再运行。

--bounds 给 |γ| 上限，自动包含零基准。默认双向，--direction positive 对应 [0,b]，negative 对应 [−b,0]。默认每档 201 个等距点，含端点与零。可改 1001 点检查稳定性。扫描区间有方向依据时才限单边。示例界限只为演示。

## 计算与假设

控制矩阵 W 包含截距，令 z、x、y 表示剔除同一 W 后的残差，s 是 z 的样本标准差（分母 n−1），π=z′x/z′z。每次固定 γ，令 y* = y − γ z/s。恰好识别时

β(γ) = z′y*/z′x = β(0) − γ/(π s)。

若 γ 以原始工具一个单位计，需先乘 s 转成这里的单位。Y 为自然对数时，直接作用对应 100×[exp(γ)−1]%。非对数结果如二元变量的线性概率模型要按结果单位解释。不要将百分比套到所有量纲。

条件于给定的工具和控制矩阵，每个 γ 重新计算 IV 残差 u=y*−β(γ)x。单向聚类方差为 Σ_g(Σ_i∈g z_i u_i)²/(z′x)² 乘 G/(G−1) 与 (n−1)/(n−k)，G 是聚类数，k 为控制矩阵含截距的秩加一。双侧 95% 区间使用 G−1 自由度 t 临界值，样本标准差按给定设计量处理。其他软件可能对嵌套固定效应、自由度与标准化有不同处理。第一阶段的聚类 t² 仅作诊断，不等同所有软件中的 KP 统计量。聚类少或工具偏弱时，常规 Wald 推断可能失效，脚本报警不是充分诊断。

按下界排序，逐个合并相交区间，保留不相交的分段。summary.csv 的 union95 是有限网格近似，contains_zero 按实际分段判断。连续范围的精确置信集不能只凭外端点断定。该分析只对设定的偏离模型和给定范围有解释力。

方法出处见 Conley, T. G., Hansen, C. B., & Rossi, P. E. (2012). Plausibly Exogenous. The Review of Economics and Statistics, 94(1), 260–272. https://doi.org/10.1162/REST_a_00139
