# 社科之家｜实证分析 16 款 Skill
安装与使用说明

在仓库的 packages 目录中选择需要的安装包。按需选一个就能用，16 款之间没有安装顺序要求。

## 一、按研究问题选包

### 01  内生性处理  ·  endo-review.zip
适合刚写完研究设计、需要排查内生性风险的同学。梳理遗漏变量、反向因果、选择偏误和测量误差，评估随机试验、固定效应、DID、工具变量和断点回归的适用性。附 4 组模拟练习。

### 02  工具变量构造  ·  iv-builder.zip
适合已经有候选工具或制度材料的同学。支持随机分配、同组留一法、分组启动、份额与冲击 4 种构造方式。可核对计算明细和替代影响渠道，排除限制仍需研究者提供依据。

### 03  稳健性检验  ·  did-robustness.zip
适合已有基准回归、需要检查结果对设定是否敏感的同学。覆盖 15 类方法。内置脚本可演示前 8 类分期 DID 检验，适用于处理一次发生且不退出的二元面板。另 7 类根据具体研究另写代码。

### 04  异质性分析  ·  heterogeneity-check.zip
适合比较政策对不同群体的影响。支持两组比较、多组联合检验、连续交互和样本外探索。重点报告组间差值及其区间。随包脚本演示独立个体样本，复杂面板须沿用原识别设计。

### 05  机制检验  ·  mechanism-check.zip
适合研究政策通过什么渠道发挥作用。根据事前特征、可观测的中间环节及渠道重叠情况，选择交互项、分步检验或多机制互控。附 Stata 模拟练习。

### 06  模糊 DID  ·  fuzzy-did.zip
适用于政策暴露和实际处理程度不一致的场景。可复算郑新业等（2026）表 3，逐列核对四格样本、2SLS、Wald-DID、Wald-TC 和 Wald-CIC。参阅[数据入口与执行步骤](../skills/fuzzy-did/references/table3.md)。

### 07  多期 DID 平行趋势  ·  did-pretrends.zip
检查各期有多少实施单位和批次，比较窗口内外的事前联合检验，按需运行插补、分组安慰剂和敏感性分析。详见[公开数据与脚本说明](../skills/did-pretrends/references/castle.md)。

### 08  从数据到回归表  ·  stata-regtable.zip
比较加入控制变量前后的样本与系数。用 Stata 导出 Excel，再回读检查数值及空白位置。见[操作与连接指南](../skills/stata-regtable/references/guide.md)。

### 09  经管实证方法选择与统计  ·  empirical-method-map.zip

按结果类型与识别条件选方法。批量统计先用 scan 标记候选，人工复核后用 count 汇总。需限定经管五刊时，两步均加 --five。包内只附虚构练习，见 references/screen.md。

### 10  工具变量排他性敏感性分析  ·  conley-uci.zip

只有报告的系数时核算点估计，使用模拟数据或符合要求的脱敏样本时计算 95% 置信区间并集。见 references/guide.md，不用单向聚类替代原研究的行业冲击推断。

### 11  经管文本指标构造  ·  text-to-panel.zip

从中文段落中检索主题句，保留证据，区分行动和计划，汇总企业年度指标。运行 demo 可核对分母及缺失值。

### 12  标准误选择与复核  ·  se-choice.zip

用学校、月度序列、城市面板和模拟坐标练习选择标准误。核对组数、样本、带宽、推断警告与论文表注。详见 references/guide.md。

### 13  Stata 回归表逐列解读  ·  stata-readtable.zip

逐列解释回归表，核对单位、p 值与区间，检查结果段的措辞。

### 14  经管科研绘图  ·  econ-r-plot.zip

用公开的县级就业数据练习分组、基期换算和黑白改图。安装包不含数据。

### 15  科研选题四步法  ·  research-question.zip

从一个观察或开题草稿出发，区分事实与猜测，查找不同解释，识别关键对照，按手头条件写出能回答的研究问题。课堂和退货例子见 references/examples.md。解压后可直接用浏览器打开 assets/worksheet.html，切换至自己的选题并保存文本。

### 16  SCI 论文写作十五步  ·  paper-in-15.zip
适合已有分析结果、准备起草或重排论文的作者。先核对方法、结果与解释，再安排图表、引言和段落。附图书馆模拟练习及证据表模板。

## 二、安装方法

### WorkBuddy
打开「专家·技能·连接器」→「技能」→「添加技能」→「上传技能」，选择对应的单个 ZIP。在「已安装」中确认启用，再新建任务。请勿上传整个合集。要装多款，逐个导入即可。

### Codex
在项目根目录创建 .agents/skills 文件夹。以 iv-builder.zip 为例，把压缩包的内容解压到 .agents/skills/iv-builder/ 中。确认最终路径是 .agents/skills/iv-builder/SKILL.md。其他技能同理，文件夹名就是 ZIP 去掉扩展名后的英文名。遇到已有同名目录先核对版本，避免覆盖。新建会话后输入 $iv-builder 调用，若没有识别可重启 Codex。

## 三、第一次使用

打开 docs/prompts.md，找到对应技能，复制第一条到新任务。只想选方法或审阅论文时，直接从第二条开始。先把【】内的内容替换为自己的变量和研究问题。

试跑请用空文件夹。前五款使用模拟材料，第六款须另取期刊公开的匿名数据，第七款须另取公开教学文件 castle.dta，第八款使用 Stata 自带的 auto 和 nlsw88，第九款使用六条虚构书目，第十款提供固定种子模拟练习，第十一款使用虚构段落，第十三款使用 Stata 内置的 auto 数据。示例需要以下本机环境，软件和依赖不含在压缩包里。

- endo-review、iv-builder    Python 3.9 及以上，使用标准库
- did-robustness    Python 3.10 及以上，另需 NumPy、pandas、SciPy
- heterogeneity-check    Python 3.10 及以上，另需 NumPy、SciPy
- mechanism-check    Stata 16 及以上
- fuzzy-did    Stata 17 及以上和 SSC fuzzydid，逐项核对另需 Python 3.9 及以上标准库
- did-pretrends    Stata 17 及以上，扩展练习另需 did_imputation、did_multiplegt_dyn、honestdid 及其依赖

- stata-regtable    Stata 17 及以上。可选用 MCP-for-Stata 连接本机 Stata。
- empirical-method-map    Python 3.9 及以上标准库，仅批量计数需要。
- conley-uci    Python 3.10 及以上，points 只用标准库，demo 和 data 另需 NumPy、SciPy。
- text-to-panel    Python 3.10 及以上标准库。PDF 识别与段落整理需另行完成。
- se-choice    Stata 17 及以上。自助检验可选 boottest，面板练习使用 ftools、reghdfe、xtscc，空间练习使用 ranktest、ivreg2、hdfe、acreg。
- stata-readtable    读表无需额外软件。练习用 Stata 17，单行复算脚本用 Python 3.10 及以上和 SciPy。
- econ-r-plot    R、Cairo 和中文字体。连接 RStudio 的依赖和会话检查见[说明](../skills/econ-r-plot/references/guide.md)。
- research-question    无需统计软件。查文献时需联网或提供原文。
- paper-in-15    可直接阅读练习材料。复算模拟数据及检查 CSV 结构可选用 Python 3.9 及以上标准库。

只做方法建议或审稿，可先提供研究假设、变量说明和已有结果。涉及实际估计时，再准备脱敏数据、基准代码和结果表，核对软件权限、识别假设及运行日志。不得将教学数据的结果作为论文结论。
