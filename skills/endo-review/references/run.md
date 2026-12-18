# 运行与交叉核对

只在用户指定的可写项目内新建输出目录。用 Python 3.9 或以上版本，标准库即可。在下面的命令中，SCRIPT 指向本技能 scripts/check_design.py 的绝对路径，DATA 指向本技能 assets 下指定的 CSV，OUT 为项目内新文件的绝对路径，均用引号保护。先核对路径和列名。不要把这些占位符原样交给用户。命令使用项目可用的 Python 解释器。

## 四个独立的虚构练习
- rct.csv，240 人等概率分入两组，arm 为原分配，hours0 与 hours1 为前后每周工时，所有人随访。按组报告前后均值和分配效应。
  python SCRIPT rct DATA --id id --group arm --before hours0 --y hours1 --out OUT
- did.csv，240 个单位，pilot=1 为统一启动的试点，pre 与 post 是同一单位前后两期的指标。仅作变化差计算，没有多期政策前趋势证据。
  python SCRIPT did DATA --id id --group pilot --before pre --y post --out OUT
- iv.csv，2000 名培训申请者中随机抽取一半，offer 表示中签，attend 表示参训，before 与 after 为抽签前和半年后月收入（元）。名额不可转让，未中签不能参加。额外设定抽签仅通过参训影响收入、无干扰，个人能力同时影响参训和收入。这些是模拟设定，不能用数值推出。
  python SCRIPT iv DATA --id id --z offer --d attend --before before --y after --out OUT
- rd.csv，270 个独立申请者，score 达到 60 即享受服务，employment_index 为事后就业指数。取 h=8 个分值，左右三角核局部线性，恰好等于阈值归右。仅核对局部结果跳跃。使用真实数据额外传 --d 二元处理列可检查处理跳跃并算原始比值。
  python SCRIPT rd DATA --id id --score score --cutoff 60 --h 8 --y employment_index --out OUT

## 使用自己的资料
显式指定一个模式，传入与参数相应的真实列名。UTF-8 CSV，每行一个独立单位，ID 唯一，分析列均为有限数字，group、z 和 d 为 0/1。先核对约定的缺失编码，不把 -99 等当真值。宽表只适用同一单位前后记录已对齐的情形。脚本不删除缺失项，不聚类，不加权，不加入控制，遇重复键或无效输入中止。JSON 包含输入摘要、列映射、计数、原始点估计和解释边界，不含逐行数据。若命令失败，不得引用上次结果。

## 正式估计
按需要读取项目已有 do、R 或 Python 程序，生成项目专用的新脚本和日志。核实版本、语法、数据层级、缺失与变量定义，执行后核对退出状态、样本量和诊断。未运行的代码写明未运行。优先沿用项目已有方法，以下为可选路线。
- 简单随机分配或固定效应，按分配层级匹配误差结构。可考虑 Stata regress 或面板 xtreg, fe，面板 ID 唯一且时间列对齐，明确哪些变量无组内变化。
- 分批 DID 可用 R 的 did 包，att_gt 按首次处理期分组，从未实施编码为 0，按有效对照和提前期选择参数。用 aggte 汇总动态效应。确认实际版本、缺年、面板平衡和聚类设定，报告样本变化。
- IV 可用 Stata ivregress 2sls，配合 estat firststage 等适用命令。弱工具稳健推断须先查版本与协方差支持。不能把连续工具离散化来套教学程序。
- RD 可用 rdrobust 与适用的密度检验，模糊设计指定真实处理。记录数据驱动带宽、偏差校正、置信区间和离散取值处理。
- 不能把四份练习的点估计写成顶刊结果或正式显著性结论。
