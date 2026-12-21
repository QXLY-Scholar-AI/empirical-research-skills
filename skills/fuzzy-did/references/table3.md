# 复算《中国工业经济》表 3

郑新业、李响、李芳华（2026）《中央企业对口支援的产业链带动效应》，《中国工业经济》第 10 期，第 124–147 页。方法见第 132 页，表 3 见第 137 页。数据及程序等附件来自郑新业等（2026），详见《中国工业经济》网站附件。

- [期刊原文和“查看附件”入口](https://ciejournal.ajcass.com/Magazine/show/?id=123998)
- [期刊公开数据附件](https://ciejournal.ajcass.com/UploadFile/Issue/201606280001/2026/11//20261126091209614WU_FILE_0.zip)
- 仅为论文复现与学术研究使用。技能不含论文 PDF、原始数据或作者程序。代码按论文和期刊附件说明独立编写。附件中的 02_stage2_results.do 用 “Fuzzy DID” 定位，代码注释称表 5，正式发表版对应表 3。不要使用央企—县面板代替行业面板。

## 准备

把技能 scripts 中三个文件复制到空的练习目录，再从期刊附件的“数据”子目录取 ind_county_panel_public.dta 放入。先用新会话把该目录设为 Stata 工作目录。原作者使用 Stata 18，本技能按 Stata 17 编写。运行前用 which fuzzydid 检查。缺少时，在允许安装扩展的环境中执行 ssc install fuzzydid。只做四格核对可省去扩展命令。Python 3.9 以上标准库用于逐项核对，无须安装其他包。

## 执行

在两个全新的 Stata 会话中分别运行以下两条命令。两次都要在同一个练习目录下。若工作目录有同名输出文件夹，为本轮另取新名。

```stata
do check_iv.do "ind_county_panel_public.dta" "check_run"
do table3.do "ind_county_panel_public.dta" "table3_run" 1000
```

检查 check_run/check.log 和 table3_run/table3.log 分别含独立的 CHECK_COMPLETE 和 TABLE3_COMPLETE 行。check.csv 的 y10 表示 G=1、T=0 时结果均值，d01 表示 G=0、T=1 时处理均值，其余类推。N 是观测数，Ncounty 和 Npair 为两种聚类数。estimates.csv 和 estimates.xlsx 各有 24 行，两种聚类重复报告同一个点估计。正式复现使用 1000 次，少量试跑不能用来对照正式标准误。

用终端在练习目录运行以下命令。Windows 若只识别 py，可将 python 换成 py。

```sh
python compare.py table3_run/estimates.csv check_run/check.csv audit.csv
```

audit.csv 中 estimate、se_county、se_county_industry 分别是估计值、按县聚类标准误、按县与行业组合聚类标准误。paper、replication 分别为发表值与复算值。unrounded_minus_paper 采用未四舍五入的复算数减去刊出数。match_4dp 为 1 表示保留四位小数一致。保留全部差异，不反复换随机种子追求一致。

## 复核要点

1. 第 1、2 列考察上下游，第 3、4 列考察本行业。奇数列为经营主体，偶数列为企业。按 sample==1 取样，G、T、D、Y 与聚类变量在列内共同非缺失。保留原始行顺序。ID 是县与行业的组合标识，不能解释成双向聚类。正式程序保持作者的估计顺序，按结果、行业口径、聚类依次切换，以 column 映射回期刊顺序。
2. 论文方程、表 2 的固定效应模型和表 3 的命令口径须区分。表 3 的公开命令没有额外加入固定效应或协变量。按每列有效样本单独计算分母，不能把其他表的系数直接相除。2010 年及以后 post=1。sub_all 是映射到县与行业的子公司存量暴露。newcateg(0 46) 仅对 TC、CIC 的条件分档起作用，按零和 1 至 46 分档。分档不把原始数量改为二元变量。
3. 两个脚本分别检查 Wald 比值与 2SLS、运行三种估计和分块自助法。脚本外部种子 20260826，SSC 20190507 版本内部 bootstrap 还指定 seed(1)。该版本在计算标准误时将 ±10^15 的退化重复记为缺失，但某些百分位区间端点仍可能出现该占位值。不要引用这种区间，也不要宣称所有抽样都有效。记录版本、有效支持和警告。p_normal 是双侧正态近似，表中星号只看 cID。
4. 本地参考运行的四列样本依次为 6069、4119、3360、2269。第一列对照组的平均暴露也有上升，不能把三种估计的一致方向当作稳定对照或排除限制已成立。详见 design.md。
