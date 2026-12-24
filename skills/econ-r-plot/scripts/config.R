# Run once in RStudio. Writes a preview only, never the active configuration.
local({
  packages <- c("jsonlite","btw","mcptools")
  missing <- packages[!vapply(packages, requireNamespace, logical(1), quietly=TRUE)]
  if(length(missing)) stop("Install or update: ", paste(missing,collapse=", "))
  stopifnot(any(vapply(btw::btw_tools("run"),function(x) x@name=="btw_tool_run_r", logical(1))))
  command <- normalizePath(file.path(R.home("bin"), if(.Platform$OS.type=="windows") "Rscript.exe" else "Rscript"),winslash="/",mustWork=TRUE)
  srv <- list(command=command, args=c("--vanilla","-e","btw::btw_mcp_server(btw::btw_tools('run'))"))
  file <- "mcp.example.json"
  if(file.exists(file)) stop("mcp.example.json already exists. Review or move it first.")
  jsonlite::write_json(list(mcpServers=list("r-mcptools"=srv)),file,auto_unbox=TRUE,pretty=TRUE)
  cat(readLines(file),sep="\n")
})
