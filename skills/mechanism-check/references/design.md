# 设计与复查

## 事前特征交互项

Z 应为处理前已经确定的特征，核对首次处理时间和提前反应。样本起点前不一定在首次处理前。基准为线性模型时估计 Y 对 X、Z、X×Z 和原控制项的回归。报告被固定效应吸收的主项，不删掉吸收它的固定效应。检查共同支持，给出实际取值范围内的低、高两点及边际斜率 βX+zβXZ、置信区间和二者差值 (高−低)βXZ，使用同一协方差矩阵。不要凭一组显著另一组不显著来判断差异。二元处理下比较组间处理效应。非线性模型使用预测尺度的差异。事前约束强的主体获益更多，不能单独证明约束已经放松。

## 分步检验

先估计 M 对 X 的回归，再报告 Y 与 M 的关系，明确后者有无控制 X。无 X 时两个估计量的乘积通常没有间接效应含义。即便有 X 也需阐明时序、处理混杂、中介与结果混杂、受处理影响的混杂因素与函数形式。不能把显著性、系数缩小或 Bootstrap 当成识别条件。需要估计因果中介效应时先定义目标及成立条件，再选择合适的估计和敏感性分析。检查不同时间窗口、反向因果和指标与结果共享分子或分母导致的机械相关。

## 多机制互控

先看 X 与目标机制 A 的关系。以 Y 对 A 的回归为起点，加入其他渠道的代理变量 B，保持两列中 X 的纳入与否一致并写明理由。按最完整方程的 e(sample) 锁定共同样本，核对实际观测键，报告未加和加 B 后的 A、标准误、95% 区间、N 和聚类数。必要时再列全样本未加 B 结果，区分样本变化和控制项变化。检查高度相关、后处理偏误、共同结果及串联路径。若 X→A→B→Y，控制 B 可能阻断部分作用。联合估计只能描述给定其他指标后的关系，无法证明渠道彼此独立，也不能根据系数大小给不同量纲的机制排贡献名次。

## 调整范例

下列代码仅示范同一组企业的平衡面板。按原模型改写，涉及的变量须真实存在。此处假设企业固定效应吸收 Z，且标准误在企业层面聚类。只挑适用的部分。

```stata
isid firm year
bysort firm (year): assert z==z[1] & !missing(z)
areg y c.x##c.z i.year, absorb(firm) vce(cluster firm)
* 确认 -1 和 1 均有实际支持再计算
lincom x - c.x#c.z
lincom x + c.x#c.z
lincom 2*c.x#c.z

areg m x i.year, absorb(firm) vce(cluster firm)
areg y m i.year, absorb(firm) vce(cluster firm)

areg a x i.year, absorb(firm) vce(cluster firm)
areg y a b i.year, absorb(firm) vce(cluster firm)
tempvar same
generate byte `same'=e(sample)
estimates store with_b
areg y a i.year if `same', absorb(firm) vce(cluster firm)
assert e(sample)==`same'
estimates store without_b
estimates table without_b with_b, b se stats(N)
```

论文案例索引。周念利、廖宁、李建桐（2026）《地方数据跨境治理与服务业FDI流入》，《经济研究》第10期，第97–119页。依据配套文章梳理，成本对应交互项，数字创新对应分步，产业集聚对应加入其他机制指标。本文件代码为教学示意。
