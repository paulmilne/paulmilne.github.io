# Stock-and-flow model of market concentration (Part 3 of "Capitalism: A Stress Test"), solved with deSolve.
# An illustrative model of mechanisms, not a calibrated forecast.
# Stocks:  S = market share of the leading firms (0-1)
#          M = their "moat": accumulated advantage from data, network effects, scale and IP (dimensionless)
# Loops:   R1  share -> profits -> reinvestment -> moat -> advantage -> more share        (reinforcing)
#          B1  entry and competition pull share back towards its competitive level Sc  (balancing, blunted by the moat)
#          B2  competition policy (A) adds to B1 and limits reinvestment in the moat     (balancing)
#          B3  technological change depreciates the moat (delta)                         (balancing)
# Outputs: CSV files read by part3_figs.py, including a check case for the JavaScript integrator.
suppressPackageStartupMessages(library(deSolve))
model <- function(t, y, p) {
  with(as.list(c(y, p)), {
    adv     <- M^2 / (M^2 + 1)                    # advantage: small until the moat is substantial, then saturating
    capture <- g * adv * S * (1 - S)              # R1: leaders win share from the rest
    erosion <- (eps + A) * (S - Sc) * (1 - adv)   # B1 + B2: entry and policy, blunted by the moat
    profit  <- S * (m0 + m1 * S)                  # margins rise with share (market power)
    invest  <- kappa * profit * (1 - A)           # B2: e.g. merger control limits buying advantage
    list(c(capture - erosion, invest - delta * M), adv = adv, profit = profit)
  })
}
base  <- c(g = 0.5, eps = 0.15, A = 0.10, Sc = 0.2, m0 = 0.02, m1 = 0.3, kappa = 4, delta = 0.3)
times <- seq(0, 60, by = 0.25)
run <- function(p, S0, M0, tt = times) as.data.frame(ode(c(S = S0, M = M0), tt, model, p, method = "lsoda", rtol = 1e-9, atol = 1e-11))
# 1. Four runs: same policy can end in different places depending on the start (path dependence)
cases <- list(
  list(name = "no competition policy (A = 0), start S = 0.35", p = replace(base, "A", 0.00), S0 = 0.35, M0 = 0.8),
  list(name = "moderate policy (A = 0.10), start S = 0.35",    p = base,                     S0 = 0.35, M0 = 0.8),
  list(name = "moderate policy (A = 0.10), start S = 0.30",    p = base,                     S0 = 0.30, M0 = 0.5),
  list(name = "strong policy (A = 0.25), start S = 0.35",      p = replace(base, "A", 0.25), S0 = 0.35, M0 = 0.8))
out <- do.call(rbind, lapply(cases, function(k) cbind(run(k$p, k$S0, k$M0), case = k$name)))
write.csv(out, "concentration_runs.csv", row.names = FALSE)
# 2. Hysteresis in policy strength: sweep A upwards from an entrenched start and downwards from a contestable one,
#    letting the system settle at each step and carrying the state forward
As <- seq(0, 0.40, by = 0.005)
sweep <- function(As, st, p0) { res <- c(); for (a in As) { r <- ode(st, c(0, 400), model, replace(p0, "A", a), method = "lsoda"); st <- r[nrow(r), c("S", "M")]; res <- c(res, st["S"]) }; res }
for (d in c(0.3, 0.45)) {
  p0 <- replace(base, "delta", d)
  hy <- data.frame(A = As, delta = d, S_from_high = sweep(As, c(S = 0.9, M = 3), p0), S_from_low = rev(sweep(rev(As), c(S = 0.2, M = 0.1), p0)))
  write.csv(hy, sprintf("concentration_hysteresis_delta%.2f.csv", d), row.names = FALSE)
}
# 3. Check case for the JavaScript version
chk <- run(base, 0.35, 0.8, c(0, 5, 10, 20, 40, 60)); write.csv(chk, "concentration_check.csv", row.names = FALSE)
cat("done\n")
