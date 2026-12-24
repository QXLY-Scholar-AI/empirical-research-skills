# 用 WorkBuddy 连接 RStudio

在本机新建空目录，作为 WorkBuddy 的工作目录和 RStudio 项目根目录。将本技能 scripts 中的 config.R、data.R、plot.R 复制到此目录。以下命令在该目录的 RStudio Console 运行，勿直接在技能目录练习。

## 首次配置

安装 R、RStudio。首次按需安装 CRAN 依赖，建议使用常规用户库。如提示更新正在使用的包，先重启 R 再安装。

```r
install.packages(c("btw","mcptools","jsonlite","rstudioapi"), repos="https://cloud.r-project.org")
source("config.R", encoding="UTF-8")
```

config.R 只生成 mcp.example.json 供检查。WorkBuddy 的「专家·技能·连接器 → 连接器 → 自定义连接器」可管理连接。也可在练习项目根目录的 .workbuddy/mcp.json 配置。新文件用生成的完整 JSON。已有文件只在 mcpServers 对象中合并 r-mcptools 键，保留其余键。如同名先核查，不覆盖。在客户端按提示重新加载并启用，保持逐次确认执行权限。r-mcptools 为自定名称。run 允许执行本机 R 代码，不是只读或隔离环境。不要在有未授权数据的会话中启用。

每次重启 R 后在 RStudio Console 注册本次会话。记录下方的进程号和目录。

```r
btw::btw_mcp_session()
list(interactive(), Sys.getenv("RSTUDIO"), Sys.getpid(), getwd())
```

让 WorkBuddy 列出并选择会话，用 btw_tool_run_r 返回同样四项。工具找不到时先查连接器、Rscript 路径和依赖。Rscript 使用 --vanilla，不读取个人启动配置。若包只在项目库中可用，需要按本机情况为服务端设置 R_LIBS_USER，或在同一 R 版本的常规库中安装。没有注册会话可能启动独立 R，不能单凭运行成功判断。结束后关闭练习会话，不再使用时停用连接器。

## 练习

仅在用户选择公开练习时，联网运行 data.R。它从 did 作者仓库读取 mpdta，校验文件版本，写出 mpdta.csv。已有对应 CSV 时跳过。若无法联网，可在已安装 did 的 R 环境用 data("mpdta",package="did") 取得数据，在空目录运行 write.csv(mpdta,"mpdta.csv",row.names=FALSE)。

```r
source("data.R", encoding="UTF-8")
source("plot.R", encoding="UTF-8")
```

plot.R 使用基础 R 和 Cairo。默认中文字体为 Windows 的 Microsoft YaHei、macOS 的 PingFang SC 或 Linux 的 Noto Sans CJK SC。如出现方框，先用 Sys.setenv(PLOT_FONT="本机已安装的中文字体名") 设置导出字体，再重新运行。图形面板过窄可点 Zoom。

全样本 500 个县，2003—2007 年。按州首次提高最低工资的年份分组，0 表示整个观察期内与联邦最低工资一致。只保留 2006 组和 0 组，分别 40 和 309 个县。逐年对组内各县的 lemp 等权平均，减去本组 2005 年均值后取指数并乘 100。2007 年应得 101.52 和 105.79。仅作描述。

results 或后缀编号目录包含 trend 和 print 两版 PNG、PDF，同一份 points.csv 和 session.txt。数据出处为 Callaway & Sant’Anna (2021) 研究样本的子集。安装包不含原始数据。

- [did 数据字典](https://bcallaway11.github.io/did/reference/mpdta)
- [作者数据文件](https://github.com/bcallaway11/did/blob/master/data/mpdta.rda)
- [btw MCP](https://posit-dev.github.io/btw/reference/mcp.html)
- [WorkBuddy 配置](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/MCP-Guide)
