# Optional online step for the public did example. No local data is uploaded.
local({
  if (file.exists("mpdta.csv")) stop("mpdta.csv already exists. Check it or use a new folder.")
  url <- "https://raw.githubusercontent.com/bcallaway11/did/master/data/mpdta.rda"
  path <- tempfile(fileext=".rda")
  download.file(url,path,mode="wb",method="libcurl")
  if (!identical(unname(tools::md5sum(path)), "58feb76665fe4a5190cc928da11c30e2"))
    stop("Upstream file changed. Check did documentation before using a different version.")
  box <- new.env(parent=emptyenv())
  stopifnot(identical(load(path,envir=box),"mpdta"))
  write.csv(box$mpdta, "mpdta.csv",row.names=FALSE)
  print(head(box$mpdta))
})
