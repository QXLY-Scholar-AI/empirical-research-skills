# 使用指南

## 准备

示例用 Stata 17 或更高版本的自带命令。需要可用的本机 Stata 和写入权限，包中没有数据、许可证或第三方软件。两个程序只用于课堂练习。在空文件夹内放入两个脚本，将此目录设为工作目录。已有结果请保留，新建文件夹重跑。

- 直接打开 Stata，新会话中按顺序执行 do check.do 和 do wage_table.do。脚本用 sysuse 读取自带数据。也可对照 [Stata Press 的 1988 年调查摘录](https://www.stata-press.com/data/r17/nlsw88.dta)。
- WorkBuddy 把单个 ZIP 导入「专家·技能·连接器」→「技能」→「添加技能」→「上传技能」。在「已安装」里确认启用。Codex 用户则把包内内容解压到项目的 .agents/skills/stata-regtable/，在新会话输入 $stata-regtable。
- 已有本地 Stata 执行方式时可直接使用。以下展示可选的 MCP 连接。安装 Skill 不等于安装 Stata 或配置 MCP。

## WorkBuddy 接入本机 Stata

1. 准备 [uv](https://docs.astral.sh/uv/getting-started/installation/) 和 Stata。在终端运行 uvx --from stata-mcp==1.23.1 stata-mcp doctor。这是本文测试版本。首次使用需要联网取包。若找不到程序，在当前环境指定 STATA_CLI 指向本机实际可执行文件，重新诊断。Windows 下要选实际的 exe。
2. WorkBuddy 的「连接器」中打开「自定义连接器」，或从「插件」→「MCP 服务器」进入配置。按版本选择可用入口。将下方示例的两个路径换成实际值。Windows 的 JSON 路径可使用正斜线。若已有 mcpServers，只合并其中的 stata-mcp 条目，保留其他服务。如需手填，命令为 uvx，参数按数组逐项录入，两个环境变量分别填写。

```json
{
  "mcpServers": {
    "stata-mcp": {
      "command": "uvx",
      "args": [
        "--from",
        "stata-mcp==1.23.1",
        "stata-mcp",
        "server"
      ],
      "env": {
        "STATA_CLI": "<本机 Stata 可执行文件的绝对路径>",
        "STATA_MCP__CWD": "<练习文件夹的绝对路径>"
      }
    }
  }
}
```

3. 用练习目录新建任务并启用该连接。把两份 .do 复制到允许执行的工作目录。请模型向 stata_do 提供脚本绝对路径，再向 read_log 提供返回的日志路径。若客户端启动目录不同，先核对 Stata 的 pwd 与服务的项目目录是否一致。不要关闭安全检查或随意放宽可读目录。命令被拦截时检查脚本，必要时在本机人工运行已审核的 do 文件。
4. 连接成功以 check.do 日志中的 AUTO_OK 为依据。它以 price 为因变量，mpg 和 weight 为解释变量，使用异方差稳健标准误。示例为 74 辆汽车，R² 约 0.29339。变量顺序变化会改变结果。
5. 参考 [WorkBuddy 技能](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)、[连接器](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Connector)、[MCP 配置](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/MCP-Guide)、[MCP-for-Stata](https://github.com/SepineTam/mcp-for-stata)。

## 公开练习的核对值

wage_table.do 使用 nlsw88 中的 idcode、grade、wage 和 tenure，估计 ln(wage) 的三个 OLS 模型，均使用 vce(robust)。以下只用于对照，新任务以实际日志为准。

- 原始样本 2246 人。仅要求工资为正且教育有效时为 2244 人。完整模型的 e(sample) 标记 2229 人。这里教育和现职年限的缺失没有重叠，实际研究不能简单相加。
- 第 1 列使用可用样本。第 2 列仅换成完整模型实际使用的人。第 3 列再控制现职年限和平方项。教育系数约为 0.094821、0.094723、0.086935。第 3 列对应的条件几何均值差异约为 9.08%，不能据此认定教育的因果效应。
- 日志文件为 wage.smcl，可在 Stata 中用 view wage.smcl 打开。wage.xlsx 的 OLS 工作表在 C、E、G 列保存结果。第 5、7、9、11 行为系数，下一行为标准误。第 13 和 14 行是 N 和 R²。显示值与保留精度不同。
- 回读比较 30 个位置，包含 22 个数值和 8 个应空项。仅当末尾实际出现 EXCEL_OK  30/30 cells match 且程序正常结束才算通过。该检查验证数值与空白，不核对研究假设。缺失、错误、残留旧文件或导出中断都需先排查。
