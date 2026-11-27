# Inactivity watcher for the tutor. Prints "IDLE <minutes>" once when the
# script has not been saved for <threshold> seconds, and again only after
# the next save is followed by another quiet spell.
#   Rscript scripts/watch.R [file] [threshold_s] [poll_s]
args <- commandArgs(trailingOnly = TRUE)
file <- if (length(args) >= 1) args[1] else "work/bulbs.R"
threshold <- if (length(args) >= 2) as.numeric(args[2]) else 240
poll <- if (length(args) >= 3) as.numeric(args[3]) else 30

saved_at <- function() {
  t <- file.mtime(file)
  if (is.na(t)) -Inf else as.numeric(t)
}

last_saved <- saved_at()
quiet_since <- Sys.time()
armed <- TRUE
repeat {
  Sys.sleep(poll)
  now_saved <- saved_at()
  if (now_saved != last_saved) {
    last_saved <- now_saved
    quiet_since <- Sys.time()
    armed <- TRUE
    next
  }
  quiet <- as.numeric(difftime(Sys.time(), quiet_since, units = "secs"))
  if (armed && quiet >= threshold) {
    cat(sprintf("IDLE %d\n", round(quiet / 60)))
    flush(stdout())
    armed <- FALSE
  }
}
