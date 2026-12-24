# Stata 练习与复核

每份 do 文件单独在空白 Stata 17 或更高版本会话运行，例如在解压目录运行 `do "scripts/base.do"`。脚本改变当前会话随机数状态，不读写外部数据。每份脚本从零生成模拟数据，均与 NBER 原文数据无关。脚本遇到已有数据会停止。

| 文件 | 任务与本机复核值 | 依赖 |
| --- | --- | --- |
| base.do | 20 所学校，每校 100 人。设定效应 0.35，样本估计值 1.347339。两次标准误 0.1393574、0.4766418。可选检验 p 约 0.0132 | 内置 reg。可选 boottest |
| ts.do | 240 个月，newey 最大滞后 0、3、6，标准误约 0.0607、0.0864、0.0913 | 内置 tsset、newey |
| sp.do | 400 个模拟地点。100 公里内等权、线性递减时标准误分别约 0.0827、0.0745 | ranktest、ivreg2、hdfe、acreg |
| panel.do | 60 城市、40 年，单向、双向及 DK。x 系数约 0.2351。双向估计出现非半正定协方差矩阵警告，reghdfe 做了特征值修正。该例特意保留警告供复核，不能据此认定双向方法更可靠 | ftools、reghdfe、xtscc |

先运行 `which 命令名` 确认本机依赖。仅在有权限时用 `ssc install 命令名` 安装缺项。保留软件和扩展版本。不同版本、数值精度或随机数实现可能影响尾数。

## 旧版 Stata 的可选自助检验

未安装 boottest 时 base.do 保留两次回归，明确跳过自助检验。若装了但出现 r(3499) 且提示 lboottest.mlib 编译版本太新，请用与本机兼容的作者发行版，或按下述做法在单独目录本机编译。此次使用 Stata 17、boottest.ado 4.5.5 及同一 SSC 包的 boottest.mata 4.5.4。本机运行 9,999 次、Rademacher 权重，原假设为处理系数等于零。

1. 在新建空目录中建 ado 子目录。将同一来源的 boottest.ado、boottest_1.ado 和 boottest.mata 复制到该子目录，不改系统安装。
2. 在临时副本中将 boottest.mata 末尾两条 mata mlib 命令的 dir 参数都指向 `dir("ado")`。在全新空白 Stata 会话中，以新目录为当前目录，运行 `do "ado/boottest.mata"`。该源码会清理 Mata 状态，切勿在已有任务中运行。
3. 另开空白会话，在同一目录执行 `adopath ++ "ado"`、`mata: mata mlib index`、`which boottest`，再用完整路径运行 base.do。失败应记录报错，不能用常规 p 值替代。

## 用于自己的研究

- 在原回归后保存 `gen byte used0=e(sample)` 和 `scalar b0=_b[x]`，变更方差估计后核对 `assert used0==e(sample)`、`assert reldif(b0,_b[x])<1e-7`。先确认这些名称没有占用，且命令保存了有效的 e(sample)。未保存时依据唯一键比对。原样本不完整先定位原因。
- 有企业和年份固定效应不等于需要企业与年份双向聚类。按城市实施且组间独立时考虑按城市聚类。企业迁移时核对分配地与相关结构。城市和年份双向聚类允许同城跨年及同年跨城相关，交叉单元聚类只允许同时同城同年相关。
- 报告少簇诊断，包括每组规模的最小值、中位数、最大值，处理与对照组数及识别集中程度。少数处理簇时常规 wild bootstrap 也可能失真。
- newey 用于单条时间序列。lag(3) 给滞后 1、2、3 的协方差权重分别为 3/4、2/4、1/4。需要清楚处理时间缺口，不能把多城市首尾拼接。
- acreg 截面例使用十进制度经纬度，dist 为公里。带 bartlett 时距离权重为 max(1−距离/半径,0)。该命令截面输出的 No HAC Correction 指未额外设时间方向的 HAC，请同时核对 SPATIAL CORRECTION、DistCutoff 与原命令。检查核权重、经纬度顺序和样本是否相同。
- 敏感性检查应先定合理区间。实证表注写清层级、组数、核函数、距离或时间带宽及理由，避免只写“采用稳健标准误”。

## 一手资料

- Cameron & Miller (2026), [Framework and Clustering](https://www.nber.org/papers/w35800) 与 [Spatial Correlation](https://www.nber.org/papers/w35801)。
- [第一篇工作论文附录 B](https://back.nber.org/appendix/w35800/Cameron_Miller_Cluster_Appendix_September_2026.pdf)，第 4 页起。
- [Stata newey 手册](https://www.stata.com/manuals/tsnewey.pdf)、[boottest 源码](https://github.com/droodman/boottest)、[reghdfe 文档](https://scorreia.com/help/reghdfe.html)。
- Colella et al., [acreg 命令论文](https://kclpure.kcl.ac.uk/ws/portalfiles/portal/201681275/StataJournal_CLST_revised_Aug_2022.pdf)。安装后可用 help acreg、help xtscc、help boottest 复核本机选项。
