# did::mpdta | 青少年就业指数。只适用于本练习的平衡面板。
# 本文件用 UTF-8 保存。运行前请将工作目录切到 mpdta.csv 所在文件夹。
local({
  x <- read.csv("mpdta.csv")
  key <- c("year", "countyreal", "first.treat", "lemp")
  stopifnot(all(key %in% names(x)), nrow(x)==2500,
            all(vapply(x[key],is.numeric,logical(1))),
            all(is.finite(as.matrix(x[key]))),
            !anyDuplicated(x[c("countyreal","year")]),
            setequal(x$year,2003:2007),
            all(table(x$countyreal)==5),
            nrow(unique(x[c("countyreal","first.treat")]))==500)
  counties <- with(unique(x[c("countyreal","first.treat")]),table(first.treat))
  print(counties)
  stopifnot(identical(names(counties),c("0","2004","2006","2007")),
            identical(as.integer(counties),c(309L,20L,40L,131L)))

  # 选同一批进入政策的县。按组逐年对各县等权平均。
  d <- subset(x, first.treat %in% c(0,2006))
  a <- aggregate(lemp ~ first.treat + year, d, mean)
  names(a)[3] <- "mean_log"
  a$n <- as.integer(counties[as.character(a$first.treat)])
  base <- subset(a, year==2005)
  baseline <- base$mean_log[match(a$first.treat,base$first.treat)]
  a$index <- 100 * exp(a$mean_log - baseline)
  stopifnot(nrow(d)==1745, nrow(a)==10, all(a$index[a$year==2005]==100))
  out <- "results"
  k <- 1
  while(file.exists(out)) { k <- k+1; out <- paste0("results_",k) }
  stopifnot(dir.create(out))
  csv <- file.path(out,"points.csv")
  write.csv(a,csv,row.names=FALSE)
  pts <- read.csv(csv)
  stopifnot(isTRUE(all.equal(a,pts,check.attributes=FALSE)))
  series <- function(group) {
    z <- pts[pts$first.treat==group,]
    stopifnot(all(z$year==2003:2007))
    z$index
  }
  ref <- series(0)
  study <- series(2006)
  print(data.frame(year=2003:2007, group_2006=round(study,2),
                   comparison=round(ref,2), gap=round(study-ref,2)))
  if(!capabilities("cairo")) stop("This example requires R with Cairo graphics.")
  font <- switch(Sys.info()[["sysname"]],Windows="Microsoft YaHei",
                 Darwin="PingFang SC","Noto Sans CJK SC")
  font <- Sys.getenv("PLOT_FONT",font)
  draw <- function(mono=FALSE) {
    ink <- "#222222"
    muted <- "#555555"
    col1 <- if(mono) ink else "#C55B2F"
    col0 <- if(mono) "#505050" else "#007E83"
    fam <- if (.Platform$OS.type=="windows" && names(dev.cur())=="RStudioGD") "sans" else font
    par(mar=rep(0,4),family=fam,fg=ink,col=ink,ps=max(4,12*min(dev.size("in")/c(9,5.85))))
    plot.new()
    plot.window(c(2002.38,2008.9),c(95.1,111.7),xaxs="i",yaxs="i")
    label <- function(x,y,s,size=1,b=1,c=ink,adj=0) {
      text(x,y,s,adj=c(adj,.5),cex=size,font=b,col=c)
    }
    label(2002.58,110.55,"最低工资上调前后，两组县的青少年就业走势",1.39,2)
    label(2002.58,109.15,"就业指数   /   各组以 2005 年为 100，各县等权",1,1,muted)
    ticks <- seq(98,106,2)
    segments(2003,ticks,2007,ticks,col=ifelse(ticks==100,"#A3A3A3","#E0E0E0"),lwd=1)
    label(2002.87,ticks,ticks,.88,1,muted,1)
    segments(2005.5,97.5,2005.5,106.55,lty=3,lwd=1.6,col="#888888")
    label(2005.58,107.15,"2006 年起上调",.85,1,muted)
    label(2003:2007,96.75,2003:2007,.94,1,muted,.5)
    years <- 2003:2007
    lines(years,ref,col=col0,lwd=3,lty=if(mono) 2 else 1)
    lines(years,study,col=col1,lwd=3)
    points(years,ref,pch=21,cex=1.44,lwd=2,bg="white",col=col0)
    points(years,study,pch=16,cex=1.08,col=col1)
    for(j in 1:2) {
      y <- c(study[5],ref[5])[j]
      label(2007.15,y+.24,sprintf("%.2f",y),1.26,2)
      label(2007.15,y-.85,c("上调组 · 40 县","对照组 · 309 县")[j],.88,1,muted)
    }
    label(2002.58,95.65,"数据来源  did  /  mpdta      ·      2003—2007 年      ·      描述性比较",.76,1,muted)
  }
  export <- function(mono,pdf) {
    file <- file.path(out,paste0(if(mono) "print" else "trend",if(pdf) ".pdf" else ".png"))
    if(pdf) cairo_pdf(file,width=9,height=5.85,family=font)
    else png(file,width=9,height=5.85,units="in",res=300,type="cairo",family=font)
    on.exit(dev.off())
    draw(mono)
  }
  for(m in c(FALSE,TRUE)) for(p in c(FALSE,TRUE)) export(m,p)
  writeLines(c(capture.output(sessionInfo()),font),file.path(out,"session.txt"))
  cat("Saved:",out," / ",nrow(d),"county-years / ",nrow(pts),"points\n")
  if(interactive()) draw()
})
