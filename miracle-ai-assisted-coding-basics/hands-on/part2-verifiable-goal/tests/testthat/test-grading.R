# Target for the agent: make these tests pass WITHOUT editing anything in tests/.
# Run with:  Rscript -e 'testthat::test_dir("tests/testthat")'

source(file.path("..", "..", "R", "grading.R"))

cases <- read.csv(file.path("..", "expected_grades.csv"), na.strings = "NA")

test_that("ANC is WBC x neutrophil % / 100, rounded to 2 decimals", {
  got <- calc_anc(cases$wbc, cases$neut_pct)
  expect_equal(got, cases$anc)
})

test_that("CTCAE v5.0 neutropenia grades match the hand-checked table", {
  got <- grade_neutropenia(cases$anc)
  for (i in seq_len(nrow(cases))) {
    expect_identical(got[i], as.integer(cases$grade[i]), label = paste("row", i, "-", cases$why[i]))
  }
})

test_that("bad input fails loudly", {
  expect_error(grade_neutropenia(-1))
  expect_error(grade_neutropenia("1.2"))
})
