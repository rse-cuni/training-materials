# Checks the 100-bulbs script step by step. Run from the project folder:
#   Rscript lesson/checks/check.R            (checks work/bulbs.R)
#   Rscript lesson/checks/check.R other.R    (checks another file)
# Prints "SOURCE ..." and then one "STEP <n> <STATUS> ..." line per step.
# Advanced extensions (STEP A, B1, B2) are printed only once their function exists.
local({
  args <- commandArgs(trailingOnly = TRUE)
  path <- if (length(args) >= 1) args[1] else "work/bulbs.R"
  limit <- as.numeric(Sys.getenv("CHECK_TIME_LIMIT", "10"))

  say <- function(...) cat(paste0(...), "\n", sep = "")
  q <- function(x) paste0('"', gsub('"', "'", gsub("[\r\n]+", " ", x)), '"')
  step <- function(n, ...) paste0("STEP ", n, " ", ...)

  # Expected states, computed with a divisor table (not the participants' route).
  state_after <- function(n, k) {
    if (k == 0) return(rep(FALSE, n))
    rowSums(outer(1:n, 1:k, "%%") == 0) %% 2 == 1
  }
  ref_divisors <- function(m) sum(m %% (1:m) == 0)
  final <- state_after(100, 100)

  run_limited <- function(f, secs = limit) {
    setTimeLimit(elapsed = secs, transient = TRUE)
    on.exit(setTimeLimit(elapsed = Inf, transient = FALSE), add = TRUE)
    f()
  }
  call_limited <- function(f, ..., .secs = limit) {
    args <- list(...)
    tryCatch(run_limited(function() {
      r <- NULL
      utils::capture.output(r <- suppressMessages(suppressWarnings(do.call(f, args))))
      r
    }, secs = .secs), error = function(e) e)
  }

  # 1. Parse and evaluate the script, continuing after errors.
  grDevices::pdf(NULL)
  exprs <- tryCatch(parse(path, keep.source = TRUE), error = function(e) e)
  if (inherits(exprs, "error")) {
    say("SOURCE ERROR kind=parse msg=", q(conditionMessage(exprs)))
    return(invisible())
  }
  srcrefs <- attr(exprs, "srcref")
  env <- new.env(parent = globalenv())
  errors <- character(0)
  for (i in seq_along(exprs)) {
    res <- tryCatch(run_limited(function() {
      utils::capture.output(suppressMessages(suppressWarnings(eval(exprs[[i]], envir = env))))
      NULL
    }), error = function(e) e)
    if (inherits(res, "error")) {
      msg <- conditionMessage(res)
      kind <- if (grepl("time limit", msg)) "timeout" else "runtime"
      errors <- c(errors, paste0("ERROR line=", srcrefs[[i]][1], " kind=", kind, " msg=", q(msg)))
    }
  }
  say(if (length(errors)) paste0("SOURCE ERRORS n=", length(errors)) else "SOURCE OK")
  for (e in errors) say(e)

  has <- function(name) exists(name, envir = env, inherits = FALSE)
  obj <- function(name) get(name, envir = env, inherits = FALSE)

  # Any two-state encoding is accepted (TRUE/FALSE, 0/1, -1/1, "off"/"on", ...):
  # the value in `bulbs_start` means "off", any other value means "on".
  repr_note <- function(x) if (is.logical(x)) "" else paste0(" repr=", class(x)[1])

  # An atomic vector of 100 values without NA: returns a FAIL line or NULL.
  vector_problem <- function(n, x) {
    if (is.null(x) || !is.atomic(x)) return(step(n, "FAIL code=not_atomic class=", class(x)[1]))
    if (length(x) != 100) return(step(n, "FAIL code=wrong_length length=", length(x)))
    if (anyNA(x)) return(step(n, "FAIL code=has_na"))
    NULL
  }

  off_value <- function() {
    if (!has("bulbs_start")) return(NULL)
    s <- obj("bulbs_start")
    if (is.null(s) || !is.atomic(s) || length(s) < 1 || anyNA(s) || length(unique(as.vector(s))) != 1) return(NULL)
    as.vector(s)[1]
  }

  # `bulbs` as a logical on/off vector, or a FAIL line (character) for step 2.
  bulbs_on <- function() {
    x <- obj("bulbs")
    p <- vector_problem(2, x); if (!is.null(p)) return(list(fail = p))
    x <- as.vector(x)
    off <- off_value()
    if (is.null(off)) {
      if (!is.logical(x)) return(list(fail = step(2, "FAIL code=no_start")))
      return(list(on = x))
    }
    if (length(unique(x)) > 2) return(list(fail = step(2, "FAIL code=too_many_states n=", length(unique(x)))))
    list(on = x != off)
  }

  check1 <- function() {
    if (!has("bulbs_start")) return(step(1, "NOT_STARTED"))
    x <- obj("bulbs_start")
    p <- vector_problem(1, x); if (!is.null(p)) return(p)
    if (length(unique(as.vector(x))) != 1) return(step(1, "FAIL code=not_all_same"))
    step(1, "PASS", repr_note(x))
  }

  check2 <- function() {
    if (!has("bulbs")) return(step(2, "NOT_STARTED"))
    b <- bulbs_on(); if (!is.null(b$fail)) return(b$fail)
    x <- b$on
    if (identical(x, final)) return(step(2, "PASS", repr_note(obj("bulbs"))))
    if (!any(x)) return(step(2, "FAIL code=no_change"))
    if (all(x)) return(step(2, "FAIL code=all_on"))
    if (identical(x, !final)) return(step(2, "FAIL code=skipped_person_1"))
    if (identical(x, (100 %/% (1:100)) %% 2 == 1)) return(step(2, "FAIL code=swapped_condition"))
    for (k in 99:1) if (identical(x, state_after(100, k))) return(step(2, "FAIL code=partial people=", k))
    step(2, "FAIL code=wrong_state first_wrong=", which(x != final)[1])
  }

  check3 <- function() {
    if (!has("on_bulbs")) return(step(3, "NOT_STARTED"))
    x <- obj("on_bulbs")
    if (is.logical(x)) return(step(3, "FAIL code=logical_not_numbers"))
    if (!is.numeric(x)) return(step(3, "FAIL code=not_numbers class=", class(x)[1]))
    if (isTRUE(all.equal(as.numeric(x), as.numeric(which(final))))) return(step(3, "PASS"))
    if (has("bulbs") && !is.null(b <- bulbs_on()$on) &&
        isTRUE(all.equal(as.numeric(x), as.numeric(which(b)))))
      return(step(3, "FAIL code=follows_wrong_bulbs"))
    step(3, "FAIL code=wrong_values")
  }

  error_line <- function(n_step, input, e) {
    msg <- conditionMessage(e)
    if (grepl("time limit", msg)) return(step(n_step, "FAIL code=timeout input=", input))
    step(n_step, "FAIL code=error input=", input, " msg=", q(msg))
  }

  # A function's bulb vector in any two-state encoding -> logical, or NULL.
  # TRUE/FALSE is read as on/off. Other encodings take "off" from
  # `bulbs_start` when it matches; otherwise bulb 1 (always on) gives "on".
  decode <- function(out, n) {
    if (is.null(out) || !is.atomic(out) || length(out) != n || anyNA(out)) return(NULL)
    out <- as.vector(out)
    if (is.logical(out)) return(out)
    if (length(unique(out)) > 2) return(NULL)
    off <- off_value()
    if (!is.null(off) && identical(class(off), class(out)) && off %in% out) return(out != off)
    out == out[1]
  }

  # Shared by steps 4, 5, B1 and B2: a function n -> bulb vector (any encoding).
  bulb_function_problem <- function(n_step, f, validate, ns = c(10, 100, 1000)) {
    for (n in ns) {
      out <- call_limited(f, n)
      if (inherits(out, "error")) return(error_line(n_step, n, out))
      expected <- state_after(n, n)
      if (is.numeric(out) && length(out) != n && isTRUE(all.equal(as.numeric(out), as.numeric(which(expected)))))
        return(step(n_step, "FAIL code=returns_numbers input=", n))
      on <- decode(out, n)
      if (is.null(on))
        return(step(n_step, "FAIL code=wrong_result input=", n, " length=", length(out)))
      bad <- which(on != expected)
      if (length(bad)) return(step(n_step, "FAIL code=wrong_result input=", n, " first_wrong=", bad[1]))
    }
    d <- call_limited(f)
    if (inherits(d, "error")) return(step(n_step, "FAIL code=no_default"))
    if (!identical(decode(d, 100), final)) return(step(n_step, "FAIL code=wrong_default"))
    if (validate) {
      for (bad_n in list(0, -1, 2.5, "a")) {
        if (!inherits(call_limited(f, bad_n), "error"))
          return(step(n_step, "FAIL code=no_validation input=", q(deparse(bad_n))))
      }
    }
    NULL
  }

  check4 <- function() {
    if (!has("light_bulbs")) return(step(4, "NOT_STARTED"))
    f <- obj("light_bulbs")
    if (!is.function(f)) return(step(4, "FAIL code=not_function"))
    p <- bulb_function_problem(4, f, validate = TRUE); if (!is.null(p)) return(p)
    step(4, "PASS", repr_note(call_limited(f, 10)))
  }

  loop_depth <- function(e) {
    if (!is.call(e)) return(0)
    here <- if (is.name(e[[1]]) && as.character(e[[1]]) %in% c("for", "while", "repeat")) 1 else 0
    inner <- 0
    parts <- as.list(e)[-1]   # may contain empty arguments (x[, 1]): only recurse into calls
    for (i in seq_along(parts)) {
      if (is.call(parts[[i]])) inner <- max(inner, loop_depth(parts[[i]]))
    }
    here + inner
  }

  check5 <- function() {
    if (!has("light_bulbs_fast")) return(step(5, "NOT_STARTED"))
    f <- obj("light_bulbs_fast")
    if (!is.function(f)) return(step(5, "FAIL code=not_function"))
    p <- bulb_function_problem(5, f, validate = FALSE); if (!is.null(p)) return(p)
    if ("light_bulbs" %in% all.names(body(f))) return(step(5, "FAIL code=calls_slow"))
    if (loop_depth(body(f)) >= 2) return(step(5, "FAIL code=still_nested"))
    speed <- ""
    if (has("light_bulbs") && is.function(obj("light_bulbs"))) {
      slow <- system.time(call_limited(obj("light_bulbs"), 1000))[["elapsed"]]
      fast <- system.time(call_limited(f, 1000))[["elapsed"]]
      speed <- paste0(" speedup=", round(slow / max(fast, 0.001)))
    }
    step(5, "PASS", repr_note(call_limited(f, 10)), speed)
  }

  # Step 6: `n_lit(n)` counts the lit bulbs; `fit` is a one-predictor `lm` that follows the data
  # (R^2 >= 0.99 on n = 1..500): the plain line is too poor, a transformation
  # on either side (sqrt, square, log-log) is enough.
  check6 <- function() {
    if (!has("n_lit")) return(step(6, "NOT_STARTED"))
    f <- obj("n_lit")
    if (!is.function(f)) return(step(6, "FAIL code=not_function"))
    for (n in c(1, 10, 100, 1000)) {
      got <- call_limited(f, n)
      if (inherits(got, "error")) return(error_line(6, n, got))
      if (!is.numeric(got) || length(got) != 1 || is.na(got))
        return(step(6, "FAIL code=not_single_number input=", n))
      expected <- sum(state_after(n, n))
      if (got != expected)
        return(step(6, "FAIL code=wrong_value input=", n, " got=", got, " expected=", expected))
    }
    if (!has("fit")) return(step(6, "FAIL code=no_fit"))
    fit <- obj("fit")
    if (!inherits(fit, "lm")) return(step(6, "FAIL code=not_lm class=", class(fit)[1]))
    cf <- tryCatch(coef(fit), error = function(e) NULL)
    if (length(cf) != 2 || anyNA(cf)) return(step(6, "FAIL code=not_simple_fit"))
    r2 <- tryCatch(summary(fit)$r.squared, error = function(e) NA_real_)
    if (is.na(r2) || r2 < 0.99) return(step(6, "FAIL code=fit_poor r2=", round(r2, 3)))
    step(6, "PASS r2=", round(r2, 4))
  }

  check7 <- function() {
    if (!has("n_divisors")) return(step(7, "NOT_STARTED"))
    f <- obj("n_divisors")
    if (!is.function(f)) return(step(7, "FAIL code=not_function"))
    for (m in 1:100) {
      got <- call_limited(f, m)
      if (inherits(got, "error")) return(error_line(7, m, got))
      if (!is.numeric(got) || length(got) != 1 || is.na(got))
        return(step(7, "FAIL code=not_single_number input=", m))
      if (got != ref_divisors(m))
        return(step(7, "FAIL code=wrong_value input=", m, " got=", got, " expected=", ref_divisors(m)))
    }
    step(7, "PASS")
  }

  # --- Advanced extensions --------------------------------------------------
  uses_any <- function(f, names) any(names %in% all.names(body(f)))
  route_functions <- c("light_bulbs", "light_bulbs_fast", "light_bulbs_nm", "n_lit",
                       "n_divisors", "light_bulbs_matrix", "light_bulbs_math")
  input_pair <- function(...) paste(sapply(list(...), deparse), collapse = ",")

  # A: `light_bulbs_nm(n_bulbs = 100, n_people = n_bulbs)`, n bulbs and m people.
  checkA <- function() {
    if (!has("light_bulbs_nm")) return(NULL)
    f <- obj("light_bulbs_nm")
    if (!is.function(f)) return(step("A", "FAIL code=not_function"))
    for (cs in list(c(10, 10), c(100, 60), c(50, 1), c(100, 7), c(12, 30))) {
      n <- cs[1]; m <- cs[2]; input <- input_pair(n, m)
      out <- call_limited(f, n, m)
      if (inherits(out, "error")) return(error_line("A", input, out))
      expected <- state_after(n, m)
      if (is.numeric(out) && length(out) != n && isTRUE(all.equal(as.numeric(out), as.numeric(which(expected)))))
        return(step("A", "FAIL code=returns_numbers input=", input))
      if (is.atomic(out) && length(out) > n)
        return(step("A", "FAIL code=grew_vector input=", input, " length=", length(out)))
      on <- decode(out, n)
      if (is.null(on)) return(step("A", "FAIL code=wrong_result input=", input, " length=", length(out)))
      if (m < n && identical(on, state_after(n, n))) return(step("A", "FAIL code=ignores_people input=", input))
      bad <- which(on != expected)
      if (length(bad)) return(step("A", "FAIL code=wrong_result input=", input, " first_wrong=", bad[1]))
    }
    d <- call_limited(f)
    if (inherits(d, "error")) return(step("A", "FAIL code=no_default"))
    if (!identical(decode(d, 100), final)) return(step("A", "FAIL code=wrong_default"))
    d10 <- call_limited(f, 10)
    if (inherits(d10, "error") || !identical(decode(d10, 10), state_after(10, 10)))
      return(step("A", "FAIL code=people_default"))
    for (bad in list(0, 2.5, "a")) {
      if (!inherits(call_limited(f, bad, 5), "error"))
        return(step("A", "FAIL code=no_validation input=", q(input_pair(bad, 5))))
      if (!inherits(call_limited(f, 10, bad), "error"))
        return(step("A", "FAIL code=no_validation input=", q(input_pair(10, bad))))
    }
    step("A", "PASS", repr_note(call_limited(f, 10, 3)))
  }

  # B1: `light_bulbs_matrix(n = 100)`, no loops: one n x n table of "who touches what".
  checkB1 <- function() {
    if (!has("light_bulbs_matrix")) return(NULL)
    f <- obj("light_bulbs_matrix")
    if (!is.function(f)) return(step("B1", "FAIL code=not_function"))
    if (uses_any(f, setdiff(route_functions, "light_bulbs_matrix"))) return(step("B1", "FAIL code=calls_other"))
    if (loop_depth(body(f)) > 0 || uses_any(f, c("sapply", "lapply", "vapply", "mapply", "Map", "Vectorize")))
      return(step("B1", "FAIL code=has_loop"))
    if (!uses_any(f, c("outer", "matrix", "%o%"))) return(step("B1", "FAIL code=no_matrix"))
    p <- bulb_function_problem("B1", f, validate = FALSE, ns = c(1, 10, 100, 1000)); if (!is.null(p)) return(p)
    step("B1", "PASS", repr_note(call_limited(f, 10)))
  }

  # B2: `light_bulbs_math(n = 100)`, uses the law from steps 6-7; must handle n = 1e6 quickly.
  checkB2 <- function() {
    if (!has("light_bulbs_math")) return(NULL)
    f <- obj("light_bulbs_math")
    if (!is.function(f)) return(step("B2", "FAIL code=not_function"))
    if (uses_any(f, setdiff(route_functions, "light_bulbs_math"))) return(step("B2", "FAIL code=calls_other"))
    if (uses_any(f, c("outer", "matrix", "%o%"))) return(step("B2", "FAIL code=uses_matrix"))
    p <- bulb_function_problem("B2", f, validate = FALSE, ns = c(1, 2, 10, 100, 1000)); if (!is.null(p)) return(p)
    big <- 1e6
    secs <- system.time(out <- call_limited(f, big, .secs = 3))[["elapsed"]]
    if (inherits(out, "error")) {
      if (grepl("time limit", conditionMessage(out))) return(step("B2", "FAIL code=too_slow input=1e6"))
      return(error_line("B2", "1e6", out))
    }
    expected <- rep(FALSE, big)
    expected[(1:floor(sqrt(big)))^2] <- TRUE
    on <- decode(out, big)
    if (is.null(on)) return(step("B2", "FAIL code=wrong_result input=1e6 length=", length(out)))
    bad <- which(on != expected)
    if (length(bad)) return(step("B2", "FAIL code=wrong_result input=1e6 first_wrong=", bad[1]))
    if (secs > 2) return(step("B2", "FAIL code=too_slow input=1e6 seconds=", round(secs, 1)))
    step("B2", "PASS seconds_1e6=", round(secs, 2))
  }

  for (ch in list(check1, check2, check3, check4, check5, check6, check7, checkA, checkB1, checkB2)) {
    line <- ch()
    if (!is.null(line)) say(line)
  }
})
