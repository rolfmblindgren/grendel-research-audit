# Reproducible per-segment statcheck runner. Output flags are candidates only.
args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 2) stop("Usage: Rscript R/statcheck_segments.R segments.csv output.csv")
if (!requireNamespace("statcheck", quietly=TRUE)) stop("Install statcheck (recommended version 1.6.1)")
if (as.character(packageVersion("statcheck")) != "1.6.1") stop("Expected statcheck 1.6.1; configure and record a new run for another version")
segments <- read.csv(args[1], colClasses="character", check.names=FALSE, fileEncoding="UTF-8")
stopifnot(all(c("anchor","text","source_type") %in% names(segments)))
results <- list()
for (i in seq_len(nrow(segments))) {
  result <- statcheck::statcheck(segments$text[i])
  if (is.null(result) || nrow(result) == 0) next
  result$source_anchor <- segments$anchor[i]
  result$source_type <- segments$source_type[i]
  result$package_version <- as.character(packageVersion("statcheck"))
  result$review_status <- "requires_manual_review"
  results[[length(results)+1]] <- result
}
if (length(results)) {
  write.csv(do.call(rbind, results), args[2], row.names=FALSE, fileEncoding="UTF-8")
} else {
  write.csv(data.frame(source_anchor=character(),raw=character(),computed_p=numeric(),error=logical(),review_status=character()), args[2], row.names=FALSE)
}
