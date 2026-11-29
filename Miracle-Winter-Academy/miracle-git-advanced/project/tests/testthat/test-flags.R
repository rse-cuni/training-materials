test_that("anc is the neutrophil fraction of white cells", {
  expect_equal(anc(wbc = 6, neut_pct = 50), 3)
})

test_that("anaemia thresholds differ for women and men", {
  expect_true(flag_anaemia(115, "F"))
  expect_false(flag_anaemia(125, "F"))
  expect_true(flag_anaemia(125, "M"))
  expect_false(flag_anaemia(135, "M"))
})

test_that("flag_anaemia rejects unknown sex codes", {
  expect_error(flag_anaemia(125, "male"))
})

test_that("neutropenia is an ANC below 1.5", {
  expect_true(flag_neutropenia(1.4))
  expect_false(flag_neutropenia(1.5))
})
