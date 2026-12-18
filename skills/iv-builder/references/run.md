# 构造和核对

运行条件为 Python 3.9+，仅标准库。输入 UTF-8 CSV。先确认工作区与技能路径。命令中的脚本和数据改为相对本技能的真实绝对路径并加引号。--out 指向项目内尚不存在的新目录，父目录须存在。不要把占位路径原样交给用户。不能执行时只给命令并标记未运行。示例全部是教学模拟，不是论文复刻。

## 原始分配 offer
python scripts/build_iv.py offer assets/offer.csv --out run_offer

一行一名申请人，id 唯一，block 为原始分配层，offer 是最初获得资格的 0/1 记录，take 是实际接受。脚本原样保留 offer 为 z，both_arms 显示同层是否都有获得与未获得者。不能把未接受者改为未被分配。无分层的真正简单随机设计可给统一层名。若学校匹配需用优先权、志愿与随机号重建资格或录取概率，先单独实现，不用样本录取率替代制度概率。含不同分配概率时另作相应控制与推断。

## 同组留一 loo
python scripts/build_iv.py loo assets/loo.csv --out run_loo

id 为唯一案件，reviewer 为初次分派的经办人，period 是可比较期间，decision 是是否批准的 0/1 值。同一人同一期中，z=(批准总数−本案决定)/(总件数−1)。输出 other_yes、others。查看单例组、极小组、同一申请人多次申请及分派范围。若按法院分案需保证经办人编码跨院唯一并核对实际分配层。应排除整个申请人或只用历史案件时须另写程序。不得把仅使用同期其他案件说成只使用过去案件。

## 分组启动 rollout
python scripts/build_iv.py rollout assets/rollout.csv --out run_rollout

每人每月一行，id 与 month 联合唯一，group 是事先确定的稳定分组，month 为 YYYY-MM，first_date 为本人的首次开通日 YYYY-MM-DD，在所有月份重复填同一日期。确知观察期内未开通者整列对应记录均留空，未知不能留空冒充未开通。脚本按组求最早日期，保留 group_start，以开通当月及以后为 1，早于该月为 0。is_first 标记首批人员，首批可能多人。只有完整覆盖的组可解释无启动，名册缺失、左截断、调岗、撤回、分月不当须另处理。教学构造保留首批本人。排除本人需另算每个人对应的最早其他人日期，不能只剔除同日一人。不是论文代码复刻。

## 份额与冲击 shift
python scripts/build_iv.py shift assets/shift.csv --shocks assets/shocks.csv --out run_shift

主表每地区 region 每行业 sector 一行。base 为统一基年，share 为基期地区行业份额，intensity 为基期全国行业强度，均按 0 至 1 的比例。纯份额乘冲击时明确把强度设为 1。副表每行业每年一行，year 晚于基年，shock 是用户已经处理好的冲击或指数，允许负值。按地区、年份计算各行业 share × intensity × shock 之和。contributions.csv 留分项。演示要求全行业权重和为 1，所有地区明确列齐行业，确认无产业方可填 0。真实研究存在未覆盖行业、行业分类改变、负权重、多个基期或非全国统一强度时须重新设计；不自动归一或补零。合并到企业面板通常按地区与年份多对一，核对地址口径、迁移和匹配率。

## 审计
candidate.csv 仅保留键、必要核对字段和 z。audit.json 包含哈希、缺失数、不同取值数和提示。读取警告。核对所有键，保留原数据和未匹配行，防止电子表格将 ID 转为数值。任何报错先诊断输入，不能引用旧输出。若 z 无变化或被固定效应吸收，停止 IV 估计。
