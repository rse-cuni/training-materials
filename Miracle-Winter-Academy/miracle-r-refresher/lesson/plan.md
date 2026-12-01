# Route: the 100 bulbs puzzle (R levelling, Basic and Advanced)

For the tutor (Claude). The human tutor introduces each step on the
whiteboard; this file is your private map. Never paste a rung 5 skeleton
before rungs 1–4 have been given for that step. Filling its blanks is
solution-giving: only on an explicit request and one confirmation (see
CLAUDE.md), for the current step only.

The puzzle: 100 bulbs, all off. 100 people walk past in turn; person k
toggles (on→off, off→on) every bulb whose number is a multiple of k.
Which bulbs are on at the end?

Exit level for tomorrow: read and reason about R code with vectors and
types, indexing, nested `for` loops, `if`, own functions (arguments,
defaults, return value), `sapply`, `stopifnot`, a first plot and a
regression with `lm`, and read an error message.

Both tracks follow steps 1–7. The Advanced track goes faster and then does
the Advanced extensions A and B at the end of this file (see "Tracks" in
CLAUDE.md).

---

## Step 1 — Represent the bulbs (`bulbs`, kept as `bulbs_start`)

Goal: a vector of 100 values, all in the same "off" state. **Any two-state
encoding is correct** — `TRUE`/`FALSE`, 0/1, -1/+1, `"off"`/`"on"` — and the
choice is the participant's own thinking: do not suggest one before they
have tried. The check accepts all of them (`STEP 1 PASS repr=<class>` when
it is not logical).
Concepts: abstraction (a bulb → a value, the row of bulbs → a vector); vector; types; `rep()`; `length()`.

No steering: the participant may keep their encoding for the whole route
(the check accepts any two-state encoding in every step); the human tutor
guides the room. If they ask which encoding is best, discuss trade-offs
openly once they are in step 2 or later (before that, only "any of them
works — you'll see in step 2") — how flipping looks (`!x`, `1 - x`, `-x`), and that `which()`
wants TRUE/FALSE (`which(bulbs == 1)` works for 0/1).

Hint ladder:
1. "What can a single bulb be? How could you write one bulb's state as a value in R — and then all 100 of them?"
2. A vector holds many values of the same type; R has numbers, text and the logical type (`TRUE`/`FALSE`). Any of them can stand for on/off — what matters is that you can flip it easily.
3. By example: `rep("a", times = 3)` gives `"a" "a" "a"`, and `length(c(5, 6, 7))` is 3.
4. Different example: `coins <- rep("heads", 5)` makes five coins showing heads.
5. Skeleton: `bulbs <- rep(___, ___)`

Common mistakes (check code → what to ask):
- `PASS repr=numeric` / `repr=character` → not a mistake; praise the idea.
- `wrong_length` → "How many bulbs are there? Check with `length(bulbs)`."
- `not_all_same` → "How do the bulbs start? Are they all in the same state? Is `bulbs_start` right after your vector?"
- `not_atomic` (a list, a data frame) → "What is the simplest structure that holds 100 values of one kind?"
- Error `object 'bulbs' not found` at the `bulbs_start` line → step 1 is simply not written yet.

## Step 2 — Nested loops + `if` (`bulbs` after all 100 people)

Goal: `bulbs` holds the final state, computed with a loop over people, a
loop over bulbs inside it, and an `if` that decides whether to toggle.
Concepts: `for`; nesting; `if`; `%%` (remainder); `==` vs `=`; toggling (`!` for TRUE/FALSE, `1 - x` for 0/1, `-x` for ±1); assigning into one element `bulbs[i] <- …`.
This is the hardest step and the heart of the session. Scaffold inside it:
first only person 2 (one loop + `if`); then "what changes for person 3 —
and for every person?" → the outer loop. Suggest `print()` inside the loop
with 10 bulbs to watch what happens.

Hint ladder:
1. "Forget the other people — what exactly does person 2 do? Which bulbs do they touch, and how do you decide for one bulb whether person 2 touches it?"
2. Concepts: a `for` loop repeats code for each value; `if` runs code only when a condition is `TRUE`; `a %% b` is the remainder, so `a %% b == 0` means "a is a multiple of b"; `!x` flips `TRUE`/`FALSE`; `bulbs[5]` is bulb 5. A loop can sit inside another loop.
3. Show it by example: `7 %% 2` is 1 and `8 %% 2` is 0 — the remainder after dividing. Ask what that says about 8.
4. Different example — print the pairs whose product is even:
   ```r
   for (i in 1:3) {
     for (j in 1:3) {
       if ((i * j) %% 2 == 0) print(c(i, j))
     }
   }
   ```
5. Skeleton:
   ```r
   for (___ in ___) {
     for (___ in ___) {
       if (___) {
         bulbs[___] <- ___
       }
     }
   }
   ```

Common mistakes:
- `partial people=k` → "Your inner part works for people 1–k. What changes for the next person — and how do you get *every* person?"
- `all_on` → "Look at what you put into `bulbs[...]`. Does it *switch* the bulb, or always turn it on? What does `!` do?"
- `swapped_condition` → "Read your `if` aloud: which number must be a multiple of which? Try it by hand for person 3 and bulb 6."
- `skipped_person_1` → "Who is the first person to walk past? Does your loop include them?"
- `too_many_states n=k` → "Your bulbs have k different values. Did you count the toggles instead of flipping? Which counts would mean 'on'?" (A good bridge to step 7.)
- `no_start` → "The check needs the `bulbs_start` line right after step 1 — is it still there?"
- Step 2 passed earlier and fails now (often `wrong_length`) → look for a later line that changes `bulbs`, e.g. a test like `bulbs <- light_bulbs(10)` or a pasted example.
- `no_change` → "Is the `if` ever `TRUE`? Put a `print()` inside it."
- `wrong_state first_wrong=b` → "Follow bulb b by hand: who touches it? Now `print()` inside your loop and compare."
- Parse error `unexpected '='` → "In R, `=` assigns; how do you *compare* two numbers?"
- Error `missing value where TRUE/FALSE needed` → "Print the condition just before the `if` — what value does it have?"
- Timeout → "Does your loop ever end? Check the `while`/the sequence you loop over."

## Step 3 — Read the result (`on_bulbs`)

Goal: the numbers of the bulbs that are on.
Concepts: `which()` turns a TRUE/FALSE vector into the positions of the `TRUE`s; `sum()` of a logical vector counts the `TRUE`s.
Remember: this `which()` comes back in step 5.

Hint ladder:
1. "`bulbs` says on/off for each position. How would you ask R *which positions* are on?"
2. Logical vectors can be turned into positions, and counted, because `TRUE` counts as 1.
3. By example: `which(c(FALSE, TRUE, TRUE))` gives `2 3`, and `sum(c(TRUE, TRUE, FALSE))` gives 2.
4. Different example: `x <- c(3, 8, 1, 9); which(x > 5); sum(x > 5)`.
5. Skeleton: `on_bulbs <- ___(___)`

Common mistakes:
- Encoding other than TRUE/FALSE: `which()` needs a TRUE/FALSE condition — "How do you ask R, for each bulb, *is it on*?" (e.g. `bulbs == 1`).
- `logical_not_numbers` → "That is still on/off per bulb. Which function gives you the bulb *numbers*?"
- `follows_wrong_bulbs` → "This step is right — but `bulbs` from step 2 isn't yet. Go back there."
- After PASS, ask: "What do these numbers have in common?" (they are squares).

## Step 4 — Any number of bulbs (`light_bulbs(n = 100)`)

Goal: wrap step 2 into a function of `n` (n bulbs, n people) returning the
bulb vector in their own encoding; default `n = 100`; stop with an error unless `n` is a
whole number ≥ 1.
Concepts: arguments and defaults; local variables; return value; `stopifnot()`.

Hint ladder:
1. "Which numbers in your step-2 code are really 'the number of bulbs'? What if there were 1000?"
2. Replace fixed numbers by an argument; a default (`n = 100`) is used when the caller gives nothing; `stopifnot(cond1, cond2)` stops with an error when any condition is `FALSE`.
3. By example: `stopifnot(2 + 2 == 4)` is silent, `stopifnot(2 + 2 == 5)` stops with an error; `function(x, n = 10)` gives `n` a default.
4. Different example:
   ```r
   area <- function(width, height = 1) {
     stopifnot(is.numeric(width), width > 0)
     width * height
   }
   area(3); area(3, 2)
   ```
5. Skeleton:
   ```r
   light_bulbs <- function(n = ___) {
     stopifnot(___)
     bulbs <- ___
     # your step-2 loops, using n
     ___
   }
   ```

Common mistakes:
- `timeout input=n` → "Any `print()` left inside the loops? The check runs n = 1000 — that is a million prints. Remove them from the function."
- `no_default` → "What happens when you call `light_bulbs()` with nothing?"
- `returns_numbers` → "Return the on/off vector itself; the numbers come from `which()` afterwards."
- `wrong_result input=n` → "Is there still a 100 hidden in your code?"
- `no_validation input="2.5"` → "What should `light_bulbs(2.5)` do? Which conditions must `n` meet?"

## Step 5 — The R way (`light_bulbs_fast(n = 100)`)

Goal: same output as `light_bulbs`, but the inner loop and its `if` are
replaced by one vectorised line: `which()` from step 3 applied to a
vectorised version of the step-2 condition gives all bulbs person k touches.
Concepts: vectorised conditions (`1:n %% k == 0` is a whole TRUE/FALSE vector); indexing with a vector of positions; `!` on many elements at once; `identical()`; `system.time()`.

Hint ladder:
1. "In step 3 you already have a function that turns a TRUE/FALSE condition into bulb numbers. Could one line give you *all* bulbs person k touches?"
2. Arithmetic and comparisons work on whole vectors at once: `1:10 %% 3 == 0` is ten TRUE/FALSE values. You can index with several positions: `bulbs[c(2, 4)] <- !bulbs[c(2, 4)]`.
3. Try `1:12 %% 4 == 0` and `which(1:12 %% 4 == 0)` — compare the two results.
4. Different example: `x <- 1:20; idx <- which(x %% 3 == 0); x[idx] <- 0; x`
5. Skeleton:
   ```r
   light_bulbs_fast <- function(n = 100) {
     bulbs <- ___
     for (person in ___) {
       idx <- ___
       bulbs[idx] <- ___
     }
     bulbs
   }
   ```

Common mistakes:
- `calls_slow` → "Your fast function calls `light_bulbs` — so it is exactly as slow. Can it do the work itself?"
- `timeout` → as in step 4: remove `print()` from the function.
- `still_nested` → "Your result is right, but there is still a loop inside the loop. Which line could do the work of the inner loop at once?"
- After PASS: "Compare `system.time(light_bulbs(2000))` and `system.time(light_bulbs_fast(2000))`." (The check reports `speedup=`.)

## Step 6 — Find the law (`n_lit`, `fit`)

Goal: `n_lit(n)` returns *how many* bulbs are lit after n people on n bulbs
(built on `light_bulbs_fast`). Collect it for many n (use `1:500` or more,
with `sapply`), **plot it first**, then go through three stages — the
tutor leads the room through them, you support:
1. a plain straight line: `lm(lit ~ n)`, `abline(fit)` — it follows the
   points badly;
2. **play with a function on either side** of the formula (`sqrt(n)`,
   `lit^2`, `log(...)`), re-plot, and see which makes the points fall on a
   line — someone may recognise the parabola in the plot, and then
   `sqrt(n)` or squaring the count is a legitimate route;
3. the log-log fit `lm(log(lit) ~ log(n))`, where the slope is the
   exponent of the law (about 0.5) — a power law becomes a straight line.
`fit` is the participant's best model: the check accepts any one-predictor
`lm` that follows the data (R² ≥ 0.99), so a transformed fit or the log-log
fit passes and the plain line does not.
Concepts: `data.frame`, `plot()`, `lm()`, `coef()`, `summary()` (R²),
`abline()`, `sqrt()`, `log()`, formulas with a function on either side
(`I(x^2)` for arithmetic inside a formula); reading a regression: does the
line follow the points, what does the slope mean.
Do not name the transformation or the exact answer (`floor(sqrt(n))`): the
choice and the law are theirs to discover; step 7 explains why.

Hint ladder:
1. "What does the plot of lit bulbs against n look like? Does a straight line describe it? What shape is it?"
2. `plot(x, y)` draws points; `lm(y ~ x)` fits a line; `abline(fit)` draws it; `summary(fit)$r.squared` says how well. You can apply a function to either side — `lm(y ~ sqrt(x))`, `lm(log(y) ~ log(x))` — and a curve can turn into a line.
3. By example: `x <- 1:50; y <- x^2; plot(x, y); plot(x, sqrt(y)); plot(log(x), log(y))`, and ask what changes in each plot.
4. Different example:
   ```r
   d <- data.frame(mass = c(1, 2, 4, 8, 16), rate = c(2, 3.4, 5.7, 9.5, 16))
   plot(d$mass, d$rate)
   fit_m <- lm(log(rate) ~ log(mass), data = d)
   coef(fit_m)
   ```
5. Skeleton:
   ```r
   n_lit <- function(n) ___
   d <- data.frame(n = 1:500, lit = sapply(___, n_lit))
   plot(d$n, d$lit)
   fit <- lm(___ ~ ___, data = d)
   summary(fit)$r.squared
   ```

Common mistakes:
- `no_fit` → "You can count the lit bulbs. Now: which line describes how the count depends on n? Fit one with `lm()` and save it as `fit`."
- `not_lm` → "`fit` should be what `lm()` returns. What did you store?"
- `fit_poor r2=r` → "Draw the line on the plot (`abline(fit)`): does it follow the points? What could you do to one side or both of the formula? Did you use enough values of n (try 500)?"
- `not_simple_fit` → "Use one predictor: a single `y ~ x` with a function on either side."
- `wrong_value input=m got=g expected=e` → "Count the lit bulbs for n = m by hand with `which()` from step 3. What does your function return?"
- `not_single_number` → "`n_lit` should return one number. What is the last line of your function?"
- `timeout` → remove `print()` from functions; use `light_bulbs_fast`, not `light_bulbs`, for large n.
- After PASS: "Which function did you apply, and what does it tell you about how the count grows? If n grows 100 times, how many times more lit bulbs?" (then step 7 explains why.)

## Step 7 — Why these bulbs? The exact solution (`n_divisors`) — a discussion

Goal: this is the closing discussion, led by the human tutor with the whole
room; the audience are biologists, so the point is the *argument*, not the
code. Coding `n_divisors` is optional in the Basic track and expected in the
Advanced track (it leads into extension B): a function
counting how many divisors `n` has, built from the step-2 ideas (a loop and
an `if`); then check the link: `identical(which(sapply(1:100, n_divisors) %% 2 == 1), on_bulbs)` (works for any encoding).
Concepts: writing a function (`function(n) { … }`); a counter variable; the last value is returned; `sapply()` applies a function to each element; `identical()`.
The idea to discuss: bulb b is toggled once by every divisor of b; it ends on
when that count is odd. Divisors come in pairs (d and b/d) — except when
d = b/d, i.e. b is a square. Close the loop with step 6: the lit bulbs are
the squares up to n, so there are floor(√n) of them — the slope 0.5 the
regression found. Regression suggested the law; the divisor argument proves it.

Hint ladder:
1. "Who toggles bulb 12? How many times? Will it be on or off?"
2. A function packages code: `name <- function(arg) { … }`; the last value computed is the result. To count, start `count <- 0` and add 1 when something holds.
3. By example: `sq <- function(x) x * x`, then `sq(4)` is 16, and `sapply(1:3, sq)` is `1 4 9`.
4. Different example — count the even numbers in a vector:
   ```r
   count_even <- function(v) {
     count <- 0
     for (x in v) {
       if (x %% 2 == 0) count <- count + 1
     }
     count
   }
   sapply(list(1:4, 1:9), count_even)
   ```
5. Skeleton:
   ```r
   n_divisors <- function(n) {
     count <- ___
     for (___ in ___) {
       if (___) count <- ___
     }
     ___
   }
   ```

Common mistakes:
- `error input=1 msg=missing value…` → "What do you get for `1 %% 0`? Where does your loop start?"
- `wrong_value input=m got= expected=` → "List the divisors of m by hand. Which does your function miss or add?"
- `timeout input=m` → "Is there a `print()` inside your function, or a loop that never ends? The check calls it many times — remove the prints."
- `not_single_number` → "What is the last line of your function? That is what it returns."

## Extensions (only after step 7 has been discussed)

Not covered by the check — read and run their code with them.
- `seq(person, n, by = person)` gives the same indices as the `which()` line. Let them verify with `identical()`: it says **FALSE**, because `seq()` returns doubles and `which()` integers (`typeof()` shows it). `all.equal()` is TRUE, and so is `identical(as.integer(...), ...)`. A good lesson in what "the same" means in R; don't reveal it before they see the FALSE.
- Rule variants: only odd-numbered people act; person k only switches bulbs *on*; count how many times each bulb was toggled (compare with `n_divisors`).
- Structure: move the functions into `R/bulbs_functions.R` and load them with `source("R/bulbs_functions.R")` at the top of `work/bulbs.R`; the check must still pass.

---

# Advanced extensions (Advanced track, after step 7)

Offer A first, then B. Basic-track participants may do them too, but only
when they ask for more after the extensions above. The check covers them
(`STEP A`, `STEP B1`, `STEP B2`); their lines appear only once the function
exists, so a missing line simply means "not started". Same rules as the
route: hint ladder, no solutions without the explicit request, notes only
for what has passed.

## A — N bulbs, M people (`light_bulbs_nm(n_bulbs = 100, n_people = n_bulbs)`)

Goal: generalise `light_bulbs` so the number of people can differ from the
number of bulbs. Returns the bulb vector (their encoding) for `n_bulbs`
bulbs after `n_people` people; `n_people` defaults to `n_bulbs` (so
`light_bulbs_nm()` gives the familiar 100 bulbs); stops with an error
unless both are whole numbers ≥ 1. More people than bulbs must work: people
beyond the last bulb touch nothing, and the vector stays `n_bulbs` long.
Concepts: two arguments, a default that refers to another argument
(lazy evaluation), validating several inputs, `seq_len()` / `min()`,
**R silently grows a vector when you assign past its end**
(`x <- 1:3; x[6] <- 9` gives length 6 with `NA`s), `seq(a, b)` errors when
`a > b` with `by > 0`.

Predict before running (the core of this extension — tomorrow they check
AI code the same way): ask them to *predict* the result first, then run it
and compare.
- 100 bulbs, 1 person → all on. 2 people → the odd bulbs.
- 100 bulbs, 60 people → the squares up to 60 (1 4 9 … 49), and from 61 on
  every bulb that is **not** a square (61–100 except 64, 81, 100).
  Why: a bulb b > 60 has all its divisors except b itself ≤ b/2 ≤ 50, so
  it misses exactly one toggle (its own person) and ends flipped compared
  with the full run. This holds for any m with n/2 ≤ m < n.
- m ≥ n → exactly the squares again (extra people touch nothing).
- Small m (e.g. 7): no neat formula — bulb b is on when the number of its
  divisors ≤ m is odd. A good place to let them write that rule and verify
  it with `identical()` against `light_bulbs_nm(100, 7)`.
Do not give these answers before they have predicted; after PASS, discuss
the 60-people case: the explanation is the reward.

Hint ladder:
1. "Which numbers in `light_bulbs` mean 'bulbs' and which mean 'people'? Right now they are the same `n` — which loop runs over which?"
2. Give each its own argument. A default may use an earlier argument: `function(a, b = a)`. `stopifnot()` can check several conditions at once.
3. By example: `f <- function(a, b = a) a + b; f(2); f(2, 5)` — what does each call return?
4. Different example — a grid of seats, rows and columns may differ:
   ```r
   seats <- function(rows = 10, cols = rows) {
     stopifnot(rows >= 1, cols >= 1)
     matrix(FALSE, nrow = rows, ncol = cols)
   }
   dim(seats(3)); dim(seats(3, 5))
   ```
5. Skeleton:
   ```r
   light_bulbs_nm <- function(n_bulbs = 100, n_people = ___) {
     stopifnot(___)
     bulbs <- ___
     for (person in ___) {
       idx <- ___          # only bulbs 1..n_bulbs
       bulbs[idx] <- ___
     }
     bulbs
   }
   ```

Common mistakes:
- `grew_vector input=n,m length=l` → "How long is your result for 12 bulbs and 30 people? Which bulb numbers does person 20 try to touch? What does R do when you assign to `x[20]` and `x` has 12 elements?"
- `error input=12,30 msg="wrong sign in 'by' argument"` → "What does `seq(20, 12, by = 20)` do? Which people can touch a bulb at all when there are only 12?"
- `ignores_people input=n,m` → "Your result is the same as with n people. Where in your code is `n_people` used?"
- `wrong_result input=n,m first_wrong=b` → "Follow bulb b by hand for m people: who touches it?" (common: looping people over `1:n_bulbs`, or bulbs over `1:n_people`).
- `returns_numbers` → as in step 4: return the on/off vector.
- `no_default` / `wrong_default` → "What should `light_bulbs_nm()` return with no arguments?"
- `people_default` → "What should `light_bulbs_nm(10)` do — how many people walk past?"
- `no_validation input="…"` → "What should happen for that input? Check *both* arguments."

## B — Speed and memory (`light_bulbs_matrix`, `light_bulbs_math`, benchmark)

Goal: two more versions of `light_bulbs(n = 100)` and a comparison.
- **B1 `light_bulbs_matrix(n = 100)`** — no loops and no `sapply` at all:
  build an n × n table of "person k touches bulb b" (`outer()` with `%%`),
  then count each bulb's toggles (`rowSums()`), odd → on.
- **B2 `light_bulbs_math(n = 100)`** — uses the law from steps 6–7 (the lit
  bulbs are the squares) and no matrix; the check runs it with n = 1e6 and
  wants it under 2 s.
- **Benchmark (discussion, not checked)**: time all versions for growing n
  and explain the differences, including memory. With `bench` installed
  (a course package): `bench::mark(light_bulbs_fast(2000), light_bulbs_matrix(2000), light_bulbs_math(2000))`
  — the `mem_alloc` column shows memory. Without it: `system.time()`, and
  `object.size()` for memory.
Concepts: `outer()`, matrices, `rowSums()`/`colSums()`, `%in%`, `sqrt()`,
`floor()`, time vs memory, how cost grows with n (loops and matrix ≈ n²,
math ≈ n), predicting memory instead of crashing the laptop.

**Safety: warn before they time large n.** An n × n matrix takes about
4 bytes per cell, and `outer(...) == 0` keeps two of them: n = 10 000 is
about 0.8 GB, n = 50 000 about 20 GB, which can freeze a laptop. Have them
measure `object.size(matrix(TRUE, 1000, 1000))` (≈ 3.8 MB) and *predict*
the size for bigger n instead of running it.

What to discuss after the timings:
- `bench::mark()` complains that results differ → their versions use
  different encodings (e.g. 0/1 vs TRUE/FALSE): a real finding, not a bug
  in `bench`. `check = FALSE` hides it; better make the encodings agree.
- Measured on a laptop (n = 1000 → 2000 → 4000): `light_bulbs` ≈ 40 ms at
  1000; `light_bulbs_fast` ≈ 6 → 14 → 56 ms; `light_bulbs_matrix` ≈ 9 → 29 →
  110 ms; `light_bulbs_math` ≈ 10–40 µs. All but math grow ≈ 4× per doubling
  (n² work). So the matrix version is *not* faster than step 5.
- `mem_alloc` is the total allocated during the run, including garbage:
  fast and matrix both show ≈ 15 → 60 → 245 MB. The difference is the
  **peak**: fast allocates one person's vector at a time and R reuses the
  memory (peak stays ≈ 60 MB), while the matrix needs all n² values at once
  (peak ≈ 185 MB at n = 4000, ≈ 4.6 GB at n = 20 000). `object.size()` on the
  matrix shows the peak; `mem_alloc` alone does not. Let them find this:
  "Both allocate the same — so why does only the matrix version crash?"
- The math version wins by thinking, not by code.
- Which version would they trust if an AI wrote it? (The one they can check
  against the others with `identical()`.)

Hint ladder for B1:
1. "Could you write down, for *every* person and *every* bulb at once, whether that person touches that bulb? What shape would that table have?"
2. `outer(x, y, f)` applies `f` to every pair from `x` and `y` and returns a matrix; `rowSums()` adds up each row (TRUE counts as 1).
3. By example: `outer(1:3, 1:4, "+")` — rows are `x`, columns are `y`.
4. Different example — the multiplication table and how many even entries each row has:
   ```r
   m <- outer(1:5, 1:5, "*")
   rowSums(m %% 2 == 0)
   ```
5. Skeleton:
   ```r
   light_bulbs_matrix <- function(n = 100) {
     touches <- outer(___, ___, "%%") == ___
     ___(touches) %% 2 == ___
   }
   ```

Hint ladder for B2:
1. "From step 7: which bulbs are on after n people? How could you produce that vector without simulating anybody?"
2. `%in%` asks for each element whether it is in another vector; `floor(sqrt(n))` is the largest whole number whose square is ≤ n.
3. By example: `(1:10) %in% c(2, 5)` gives TRUE at positions 2 and 5.
4. Different example: `x <- 1:30; x %in% (1:5)^3` marks the cubes up to 30 (only 1, 8 and 27).
5. Skeleton: `light_bulbs_math <- function(n = 100) (1:n) %in% (___)^2`

Common mistakes:
- B1 `has_loop` → "Your result is right, but there is still a loop (or `sapply`). Can one matrix hold all the decisions at once?"
- B1 `no_matrix` → "This is the idea for `light_bulbs_math` — keep it for B2. For B1, build the full person × bulb table."
- B1 `wrong_result input=1` → "Try `n = 1`. What does your matrix look like, and what does `rowSums()` get?"
- B1/B2 `calls_other` → "Your function uses another bulb function, so it inherits its speed. Can it do the work itself?"
- B2 `uses_matrix` → "A matrix is n² cells: for n = 1e6 that is 4 TB. Which bulbs are on — can you produce them directly?"
- B2 `too_slow input=1e6` → "It is still simulating the people. What did step 7 tell you about which bulbs end on?"
- B2 `returns_numbers` → "That is the list of lit bulbs; return the on/off vector of length n (`%in%` helps)."
- B1/B2 `wrong_result input=n first_wrong=b` → "Is b a square? Compare `light_bulbs_fast(n)` and your function with `which(a != b)`."
