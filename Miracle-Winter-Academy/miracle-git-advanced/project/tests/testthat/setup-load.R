# Load the project's functions before the tests run.
for (f in list.files(testthat::test_path("..", "..", "R"), full.names = TRUE)) source(f)
