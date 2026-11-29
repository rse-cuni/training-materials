# A small hand-made dataset: the expected numbers can be checked by hand.
cbc <- data.frame(
  patient_id = c("A", "A", "B", "B"),
  sex        = c("M", "M", "F", "F"),
  wbc        = c(6.0, 4.0, 5.0, 2.0),
  neut_pct   = c(50, 50, 50, 50),     # ANC: 3.0, 2.0, 2.5, 1.0
  hgb        = c(125, 140, 125, 110),
  plt        = c(250, 250, 250, 250),
  lymph      = c(2.0, 2.0, 2.0, 2.0)
)

test_that("one row per patient, in patient order", {
  s <- summarise_patients(cbc)
  expect_equal(s$patient_id, c("A", "B"))
  expect_equal(s$visits, c(2, 2))
})

test_that("anaemia uses each patient's own sex", {
  s <- summarise_patients(cbc)
  # A (man): 125 is anaemic, 140 is not. B (woman): 125 is not, 110 is.
  expect_equal(s$anaemic_visits, c(1, 1))
})

test_that("neutropenic visits are counted", {
  s <- summarise_patients(cbc)
  expect_equal(s$neutropenic_visits, c(0, 1))
})

test_that("summary columns", {
  s <- summarise_patients(cbc)
  expect_named(s, c("patient_id", "sex", "visits", "mean_wbc", "min_hgb",
                    "anaemic_visits", "neutropenic_visits"))
})
