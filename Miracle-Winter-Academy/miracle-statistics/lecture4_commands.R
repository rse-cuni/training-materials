# Selected topics from statistics: the R commands from the slides.
# Run from this folder (setwd() to it, or open it as an RStudio project).

# ---------------------------------------------------------------- part 1: Bayes' theorem

# Prior: live-birth prevalence of Down syndrome by maternal age (Morris et al., J Med Screen 2002;9:2-6)
risk_ds <- function(age)
  1 / (1 + exp(7.330 - 4.211 / (1 + exp(-0.282 * (age - 37.23)))))

# P(D | T): disease given a positive test
posterior <- function(prior, sensitivity, specificity) {
  p_positive <- sensitivity * prior + (1 - specificity) * (1 - prior)
  sensitivity * prior / p_positive
}

1 / risk_ds(c(20, 40))
posterior(risk_ds(20), 0.999, 0.999)
posterior(risk_ds(40), 0.999, 0.999)

# Several tests on the same person: the posterior after each test is the prior for the next
# (test errors assumed independent given the true state). results: TRUE = positive, FALSE = negative.
posterior_seq <- function(prior, results, sensitivity, specificity) {
  for (positive in results) {
    if (positive) { s <- sensitivity * prior; f <- (1 - specificity) * (1 - prior) }
    else { s <- (1 - sensitivity) * prior; f <- specificity * (1 - prior) }
    prior <- s / (s + f)
  }
  prior
}
posterior_seq(risk_ds(20), c(TRUE, TRUE), 0.999, 0.999)
posterior_seq(risk_ds(20), c(TRUE, FALSE), 0.999, 0.999)

# Many different tests on a healthy person: probability of at least one false positive
1 - 0.95^20      # 20 tests with specificity 95 %

# ---------------------------------------------------------------- part 2: confounding and linear regression

d <- read.csv("cohort.csv")    # 300 simulated patients
str(d)
summary(d)
table(d$drug)

boxplot(naive_cd4 ~ drug, data = d)
t.test(naive_cd4 ~ drug, data = d)
summary(lm(naive_cd4 ~ drug, data = d))

plot(naive_cd4 ~ age, data = d, col = drug + 1, pch = 19)

fit <- lm(naive_cd4 ~ drug + age, data = d)
summary(fit)
confint(fit)

fit2 <- lm(naive_cd4 ~ drug + age + diabetes + sex, data = d)
summary(fit2)

par(mfrow = c(2, 2)); plot(fit2); par(mfrow = c(1, 1))   # residuals: check the assumptions

# ---------------------------------------------------------------- a confounder measured with noise

sim <- function(n = 300, noise_sd = 10) {
  age   <- runif(n, 30, 85)
  drug  <- rbinom(n, 1, plogis(-6 + 0.10 * age))   # older: more often on the drug
  naive <- 68 - 0.55 * age + rnorm(n, sd = 7)      # the drug does nothing
  age_measured <- age + rnorm(n, sd = noise_sd)    # the confounder as measured
  fit <- lm(naive ~ drug + age_measured)
  summary(fit)$coefficients["drug", "Pr(>|t|)"]
}
set.seed(1)
mean(replicate(1000, sim(noise_sd = 0))  < 0.05)
mean(replicate(1000, sim(noise_sd = 10)) < 0.05)

# ---------------------------------------------------------------- survival: the Cox model

library(survival)     # comes with R
km <- survfit(Surv(time, death) ~ drug, data = d)
plot(km, col = 1:2, xlab = "years", ylab = "survival")     # Kaplan-Meier
survdiff(Surv(time, death) ~ drug, data = d)               # log-rank test

cox1 <- coxph(Surv(time, death) ~ drug, data = d)
summary(cox1)
boxplot(sbp ~ drug, data = d)
cox2 <- coxph(Surv(time, death) ~ drug + sbp + diabetes + sex, data = d)
summary(cox2)
summary(coxph(Surv(time, death) ~ drug + age + diabetes + sex, data = d))   # adjusted for age instead

# proportional hazards: test and plot the scaled Schoenfeld residuals
zph <- cox.zph(cox2)
zph
plot(zph[3]); abline(h = 0, lty = 2)    # diabetes

# one remedy: stratify by diabetes
cox3 <- coxph(Surv(time, death) ~ drug + sbp + sex + strata(diabetes), data = d)
summary(cox3)
cox.zph(cox3)
