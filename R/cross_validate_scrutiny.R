# Compare unbounded means/SDs with R scrutiny, preserving printed precision.
args <- commandArgs(trailingOnly=TRUE)
if (length(args) != 2) stop("usage: Rscript R/cross_validate_scrutiny.R input.csv output.csv")
if (!requireNamespace("scrutiny", quietly=TRUE)) stop("scrutiny required")
if (as.character(packageVersion("scrutiny")) != "1.0.0") stop("Expected scrutiny 1.0.0")
d <- read.csv(args[1],colClasses="character",na.strings="",check.names=FALSE)
stopifnot(nrow(d)==400, !anyDuplicated(d$case_id))
d$scrutiny_consistent <- NA
g <- which(d$rule=="GRIM")
m <- which(d$rule=="GRIMMER")
stopifnot(length(g)==200,length(m)==200)
d$scrutiny_consistent[g] <- scrutiny::grim(x=as.numeric(d$mean[g]),n=as.integer(d$n[g]),
 digits_x=as.integer(d$digits_x[g]),items_averaged=as.integer(d$items[g]),data_type="integer")
d$scrutiny_consistent[m] <- scrutiny::grimmer(x=as.numeric(d$mean[m]),sd=as.numeric(d$sd[m]),n=as.integer(d$n[m]),
 digits_x=as.integer(d$digits_x[m]),digits_sd=as.integer(d$digits_sd[m]),items_averaged=1L,data_type="integer",sd_meaning="sd_sample")
d$scrutiny_status <- ifelse(is.na(d$scrutiny_consistent),"not_checkable",ifelse(d$scrutiny_consistent,"consistent_under_assumptions","candidate_inconsistency"))
d$scrutiny_version <- as.character(packageVersion("scrutiny"))
d$agreement <- d$scrutiny_status==d$python_status
print(with(d,table(rule,agreement)))
write.csv(d,args[2],row.names=FALSE)
if (!all(d$agreement)) stop("Differences require investigation; inspect exported cases")
