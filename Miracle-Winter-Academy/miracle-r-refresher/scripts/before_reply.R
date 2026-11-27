# Run by a hook before each participant message reaches the tutor. If
# work/bulbs.R was saved since the last check, runs the check and prints the
# result; otherwise prints one line saying the script is unchanged.
#   Rscript scripts/before_reply.R [project_dir]
args <- commandArgs(trailingOnly = TRUE)
if (length(args) >= 1) setwd(args[1])
script <- "work/bulbs.R"
stamp <- ".last_check"

saved <- file.mtime(script)
if (is.na(saved)) {
  cat("[script status] work/bulbs.R not found.\n")
  quit(status = 0)
}
last <- if (file.exists(stamp)) suppressWarnings(as.numeric(readLines(stamp, warn = FALSE)[1])) else NA
when <- format(saved, "%H:%M:%S")

if (!is.na(last) && as.numeric(saved) <= last) {
  cat("[script status] work/bulbs.R unchanged since the last check (saved ", when, ").\n", sep = "")
} else {
  out <- suppressWarnings(system2(file.path(R.home("bin"), "Rscript"), "lesson/checks/check.R",
                                  stdout = TRUE, stderr = TRUE))
  writeLines(format(as.numeric(saved), digits = 15), stamp)
  cat("[script status] work/bulbs.R saved ", when, ", changed since the last check. Check result:\n", sep = "")
  cat(out, sep = "\n")
}
