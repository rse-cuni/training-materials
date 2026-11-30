# R levelling — the 100 bulbs puzzle
#
# How to work:
#   - Write your code in this file and save often (Cmd/Ctrl + S).
#   - Your tutor: the Terminal (RStudio: Terminal tab; Positron: Terminal panel)
#     -> type  claude  -> then type  start basic  or  start advanced
#   - Ask it for a hint any time, or type  check  to have your work checked.
#   - Keep the object names below: the check looks for them.

# --- Step 1: represent the bulbs ----------------------------------------
# How can R hold the state of all 100 bulbs at the start? Store it as `bulbs`.


bulbs_start <- bulbs  # keep this line: it saves the starting state

# --- Step 2: everyone acts ---------------------------------------------
# Person k toggles every bulb whose number is a multiple of k.
# Change `bulbs` so that it holds the state after all 100 people.


# --- Step 3: read the result --------------------------------------------
# `on_bulbs`: the numbers of the bulbs that are on.


# --- Step 4: any number of bulbs ----------------------------------------
# `light_bulbs(n = 100)`: returns the state of the bulbs after n people
# have acted on n bulbs. Stops with an error unless n is a whole number >= 1.


# --- Step 5: the R way --------------------------------------------------
# `light_bulbs_fast(n = 100)`: the same result, but faster.


# --- Step 6: the law ----------------------------------------------------
# `n_lit(n)`: how many bulbs are lit after n people on n bulbs.
# Collect it for many n, plot it, then fit a line: `fit`.
# Which law connects the number of lit bulbs with n?


# --- Step 7: why these bulbs? -------------------------------------------
# `n_divisors(n)`: how many divisors the number n has.


# ======================================================================
# Advanced extensions: only after step 7 (your tutor will offer them)
# ======================================================================

# --- A: N bulbs, M people -------------------------------------------------
# `light_bulbs_nm(n_bulbs = 100, n_people = n_bulbs)`: the state of n_bulbs
# bulbs after n_people people. Stops with an error unless both are whole
# numbers >= 1. Predict first: 100 bulbs and 60 people - which are on?


# --- B: speed and memory --------------------------------------------------
# `light_bulbs_matrix(n = 100)`: the same result with no loops at all.
# `light_bulbs_math(n = 100)`: the same result using what step 7 showed.
# Then time all versions for growing n. Careful: ask your tutor before
# trying large n with the matrix version - it can fill your memory.

