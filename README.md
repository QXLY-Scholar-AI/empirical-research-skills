# 社科之家 · 实证研究 Skills

面向经管和社会科学实证研究的 16 款独立技能，覆盖科研选题、研究设计、估计结果复核和论文写作。前五款提供模拟练习，模糊 DID 使用期刊公开附件，多期 DID 平行趋势使用公开教学数据，Stata 回归表练习使用内置示例。方法选择与文献统计附六条虚构书目。工具变量排他性分析支持表格核算和模拟练习。文本指标构造附虚构年报段落和参考标签。标准误选择附四组 Stata 模拟练习。

[安装指南](docs/installation.md) · [48 条调用提示词](docs/prompts.md) · [全部源码](skills/)

## 按研究任务下载

| 研究任务 | 主要用途 | 安装包 | 源码 |
| --- | --- | --- | --- |
| 内生性处理 | 排查遗漏变量、反向因果和选择偏误，评估识别策略 | [endo-review.zip](packages/endo-review.zip?raw=true) | [查看](skills/endo-review/) |
| 工具变量构造 | 从分配规则、同组留一、分组启动和份额冲击构造候选工具 | [iv-builder.zip](packages/iv-builder.zip?raw=true) | [查看](skills/iv-builder/) |
| 稳健性检验 | 按研究设计挑选 15 类检验，附 8 类分期 DID 检验演示 | [did-robustness.zip](packages/did-robustness.zip?raw=true) | [查看](skills/did-robustness/) |
| 异质性分析 | 比较组间差异、连续交互、多重检验和样本外探索 | [heterogeneity-check.zip](packages/heterogeneity-check.zip?raw=true) | [查看](skills/heterogeneity-check/) |
| 机制检验 | 按理论预测选择交互项、分步检验或多机制互控 | [mechanism-check.zip](packages/mechanism-check.zip?raw=true) | [查看](skills/mechanism-check/) |
| 模糊 DID | 复算《中国工业经济》表 3，核对 2SLS、三种 Wald 估计和两种聚类 | [fuzzy-did.zip](packages/fuzzy-did.zip?raw=true) | [查看](skills/fuzzy-did/) |
| 多期 DID 平行趋势 | 复核事件窗口、事前联合检验、分组安慰剂与 HonestDiD 敏感性 | [did-pretrends.zip](packages/did-pretrends.zip?raw=true) | [查看](skills/did-pretrends/) |
| 从数据到回归表 | 核查共同样本、对比三列回归、导出 Excel 并逐格复核 | [stata-regtable.zip](packages/stata-regtable.zip?raw=true) | [查看](skills/stata-regtable/) |
| 经管实证方法选择与统计 | 选择实证方法，支持经管五刊筛选、逐刊统计和方法共现 | [empirical-method-map.zip](packages/empirical-method-map.zip?raw=true) | [查看](skills/empirical-method-map/) |
| 工具变量排他性敏感性分析 | 复核直接效应范围、置信区间并集及审稿回复 | [conley-uci.zip](packages/conley-uci.zip?raw=true) | [查看](skills/conley-uci/) |
| 经管文本指标构造 | 提取年报证据，区分计划和行动，汇总企业年度指标 | [text-to-panel.zip](packages/text-to-panel.zip?raw=true) | [查看](skills/text-to-panel/) |
| 标准误选择与复核 | 检查组内、时间及空间相关，核对 Stata 推断和表注 | [se-choice.zip](packages/se-choice.zip?raw=true) | [查看](skills/se-choice/) |
| Stata 回归表逐列解读 | 读系数与区间，复核显著性和论文表述 | [stata-readtable.zip](packages/stata-readtable.zip?raw=true) | [查看](skills/stata-readtable/) |
| 经管科研绘图 | 连接 RStudio，绘制并复核分组趋势图，导出彩色和黑白版 | [econ-r-plot.zip](packages/econ-r-plot.zip?raw=true) | [查看](skills/econ-r-plot/) |
| 科研选题四步法 | 从日常观察提炼研究问题，核对替代解释、对照和可用资料 | [research-question.zip](packages/research-question.zip?raw=true) | [查看](skills/research-question/) |
| SCI 论文写作十五步 | 由图表和研究记录提炼主张、复核证据、安排图注和段落 | [paper-in-15.zip](packages/paper-in-15.zip?raw=true) | [查看](skills/paper-in-15/) |

## 快速开始

**WorkBuddy**　从上表下载单个 ZIP，在「专家·技能·连接器」→「技能」→「添加技能」→「上传技能」中导入，在「已安装」中确认启用。

**Codex**　把 `skills/` 下所需的完整技能文件夹复制到项目的 `.agents/skills/` 下。例如，内生性工具的入口应为 `.agents/skills/endo-review/SKILL.md`。新建会话后输入 `$endo-review` 调用。

**首次试跑**　安装内生性工具后，选一个空的练习文件夹，复制下方提示词。

> 调用 endo-review，用自带的 did.csv 和 check_design.py 运行两组两期练习，报告各组人数、前后均值和变化之差。说明这些数据能否检验政策前趋势。无法运行时请说明原因。

## 运行环境与适用范围

| 内置练习 | 本机依赖 |
| --- | --- |
| endo-review、iv-builder | Python 3.9 及以上，仅用标准库 |
| did-robustness | Python 3.10 及以上，NumPy、pandas、SciPy |
| heterogeneity-check | Python 3.10 及以上，NumPy、SciPy |
| mechanism-check | Stata 16 及以上 |
| fuzzy-did | Stata 17 及以上、SSC fuzzydid，逐项核对另需 Python 3.9 及以上 |
| did-pretrends | Stata 17 及以上，基础脚本仅用内置命令，扩展命令见[公开练习](skills/did-pretrends/references/castle.md) |
| stata-regtable | Stata 17 及以上，直接运行无需扩展命令。[连接与运行指南](skills/stata-regtable/references/guide.md) |
| empirical-method-map | Python 3.9 及以上标准库，单篇解读和选方法无需运行脚本。详见[统计步骤](skills/empirical-method-map/references/screen.md) |
| conley-uci | Python 3.10 及以上。表格核算仅需标准库，模拟和数据估计另需 NumPy、SciPy。见[推断口径](skills/conley-uci/references/guide.md) |
| text-to-panel | Python 3.10 及以上标准库。输入为清洗后的段落 CSV，模型负责判读，见[指标口径](skills/text-to-panel/references/guide.md) |
| se-choice | Stata 17 及以上，学校与时间序列基础练习使用内置命令，扩展依赖见[运行指南](skills/se-choice/references/guide.md) |
| stata-readtable | 读表无需额外软件。汽车例子用 Stata 17，单行复算用 Python 3.10+ 和 SciPy。见[解读指南](skills/stata-readtable/references/guide.md) |
| econ-r-plot | 绘图需要支持 Cairo 的 R 和中文字体。连接 RStudio 另需 btw、mcptools、jsonlite、rstudioapi。见[练习步骤](skills/econ-r-plot/references/guide.md) |
| research-question | 选题推演无需额外软件。用浏览器打开[离线练习表](skills/research-question/assets/worksheet.html)，核查外部文献时需联网或提供原文。 |
| paper-in-15 | 写稿无需额外软件。可选复算与结构检查用 Python 3.9 及以上标准库。见[模拟练习](skills/paper-in-15/examples/library.md) |

每个安装包的根目录都有 `SKILL.md`。脚本位于 `scripts/`，方法和运行说明位于 `references/`。机制检验示例在运行时生成数据。复算模糊 DID 须另取[期刊附件](skills/fuzzy-did/references/table3.md)，安装包不含作者数据和程序。

真实项目请先核对变量时间、样本、固定效应和聚类层级。分期 DID 演示仅适用于一次进入且不退出的二元处理，异质性演示采用独立个体样本。请根据实际研究设计调整程序，并在提交前复核日志与估计结果。仅在获准的环境中使用脱敏材料。
