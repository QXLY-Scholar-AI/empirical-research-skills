# 公开课堂练习 · 多期 DID

从 Scott Cunningham 的 [Mixtape 仓库单独下载 castle.dta](https://raw.githubusercontent.com/scunning1975/mixtape/master/castle.dta)。这是美国自卫法教学案例，原研究为 Cheng 与 Hoekstra（2013）。本例重新设计检验，不复现该文的原表。下载时仅使用公开链接，不上传项目数据。运行需 Stata 17 或更高版本。包内没有数据、付费软件或第三方命令。

## 准备

1. 将 castle.dta 和 scripts 中四个 do 文件放在一个新练习目录，打开新的 Stata 会话，将工作目录切换到那里。参考文件 SHA256 为 804633C161827B6C0824F86F239046386D1A8266A866F83BF5DDB2AA762A5F29。源文件变化时先核对变量与记录。
2. 01_window.do 和 support.do 只用内置命令。扩展脚本请先用 which 核查 require、ftools、reghdfe、did_imputation、gtools、did_multiplegt_dyn、honestdid。缺少时在获准的环境对缺项分别使用 ssc install 命令名，重启 Stata 后核验。无需替换已有包。HonestDiD 和 gtools 要有匹配系统的插件。
3. 以下命令只在练习目录中运行。日志文件已存在时改用新文件名，避免覆盖。分段运行便于排查依赖。

```stata
log using "castle_run.log", text
use "castle.dta"
do support.do sid year effyear sid
do 01_window.do
do 02_checks.do
do 03_sensitivity.do
log close
```

## 核对输出

- 2000—2010 年，50 州，550 行。2005—2009 年各有 1、13、4、2、1 个州开始实施，29 州从未实施。l_homicide 为凶杀率的自然对数，采用 popwt 权重、按州聚类。年份为整数，未实施的 effyear 缺失。
- 01_window 用州和年份固定效应。−1 是唯一省略的处理组相对期，−9 至 −2 和 0 至 +5 均入模。−5 至 −2 的联合检验 F(4,49) 约 2.36，p 约 0.0658。全部 8 期 F(8,49) 约 32.35，p 小于 0.001。−9、−8、−7、−6 期分别有 1、3、7、20 个实施州。+5 只剩 1 个州。尾部推断尤其脆弱。两个检验涉及不同的零假设。
- 02_checks 先用尚未处理和从未处理观测检验 −5 至 −1 期，联合 p 约 0.0550。插补当期和后三期的点估计约 0.0176、0.0967、0.0794、0.0747。为展示数值，练习显式使用 minn(0) 关闭默认有效样本量门槛 30，谨慎看待小样本推断。随后分组估计的四项安慰剂联合 p 约 0.0354，各项切换州数为 21、21、20、18。版本不支持 _no_updates 时请核对本地帮助及更新机制后再决定如何运行。
- 03_sensitivity 限定 2006 年实施的 13 州和从未实施的 29 州，取 2001—2007 年。以 2005 年为基期，前四项为 2001—2004 年，后两项为 2006、2007 年。目标向量 (0,1) 选中 2007 年，即 +1。相对幅度下使用 C-LF、95% 区间。原始正态近似区间 [0.101, 0.267]，Mbar 为 0.5、1、1.5、2 时依次约为 [0.029, 0.373]、[−0.091, 0.519]、[−0.234, 0.666]、[−0.378, 0.811]。区间端点受数值网格影响。areg 表格的 t 区间与 HonestDiD 原始正态近似区间略有差异。切勿把这一批次的结果扩展到全部实施州。
- 试跑环境为 Stata MP 17，did_imputation 2023-11-22，did_multiplegt_dyn 2026-06-09，honestdid 1.3.0，ftools 2.50.0，reghdfe 6.14.1，gtools 1.11.8。版本变化时保留日志和返回值。

## 方法与软件

- [Roth（2022），事前检验的检验力与筛选风险](https://www.jonathandroth.com/assets/files/roth_pretrends_testing.pdf)
- [Borusyak、Jaravel、Spiess（2024），第 4.4 节](https://arxiv.org/pdf/2108.12419) · [did_imputation](https://github.com/borusyak/did_imputation)
- [de Chaisemartin、D’Haultfœuille 等的分组估计与安慰剂命令](https://github.com/Credible-Answers/did_multiplegt_dyn)
- [Rambachan 与 Roth（2023），第 2.4.1 节](https://www.jonathandroth.com/assets/files/HonestParallelTrends_Main.pdf) · [HonestDiD 的 Stata 实现](https://github.com/mcaceresb/stata-honestdid)
