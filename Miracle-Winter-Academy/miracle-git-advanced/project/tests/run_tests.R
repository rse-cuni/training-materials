# Runs all tests. From the project folder:  Rscript tests/run_tests.R
# Stops with an error (exit status 1) if any test fails.
testthat::test_dir("tests/testthat", stop_on_failure = TRUE)
