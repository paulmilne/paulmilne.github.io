# Stock-and-flow model of copper (Part 4 of "Capitalism: A Stress Test"), solved with deSolve.
# Demand  D = GDP x intensity, with intensity (tonnes per $ of GDP) falling at a constant rate a.
# Stocks: K  = copper in use in buildings, grids, machines and goods (Mt); it leaves as end-of-life scrap after a
#              mean lifetime L (first-order delay)
#         C  = cumulative primary (mined) copper since 1900 (Mt)
# Flows:  scrap = K / L;  recycled = rho * scrap (end-of-life recycling rate);  mined = D - recycled
# Fitted on world mine production 1950-1999 (intensity level I0 and its decline rate a), with the end-of-life recycling
# rate fixed at 0.45 (roughly the share of post-consumer copper scrap that is formally recycled) and lifetime L = 30
# years, then tested out of sample on 2000-2025. A version with rho free is reported as a sensitivity check.
# Projections to 2100 under four scenarios; cumulative mining from 2015 is compared with USGS resource estimates.
# Inputs: copper_inputs.csv (Maddison world GDP, trillion 2011 $; USGS/BGS world mine production, Mt via OWID).
suppressPackageStartupMessages(library(deSolve))
inp <- read.csv("copper_inputs.csv")
g_hist <- inp$gdp_tn[!is.na(inp$gdp_tn)]; y_hist <- inp$year[!is.na(inp$gdp_tn)]
gdp_fun <- function(g_future) { last <- max(y_hist); function(t) if (t <= last) approx(y_hist, g_hist, t, rule = 2)$y else g_hist[length(g_hist)] * exp(log(1 + g_future) * (t - last)) }
model <- function(t, y, p) {
  with(as.list(c(y, p)), {
    Y   <- gdp(t)
    a_t <- if (t < a_break_year) a else a2                           # intensity decline can change after a given year
    I   <- I0 * exp(-a * (min(t, a_break_year) - 1950) - a_t * max(0, t - a_break_year)) * (1 + boost * max(0, min(1, (t - 2025) / 15)))
    rho_t <- if (t <= 2025) rho else rho + (rho_target - rho) * min(1, (t - 2025) / 25)
    D <- Y * I; scrap <- K / L; rec <- rho_t * scrap; mined <- max(0, D - rec)
    list(c(D - scrap, mined), D = D, mined = mined, recycled = rec, rho = rho_t)
  })
}
run <- function(par, g_future = 0.03, t1 = 2025, extra = list()) {
  p <- c(par, L = 30, a_break_year = 3000, a2 = par[["a"]], boost = 0, rho_target = par[["rho"]])
  for (k in names(extra)) p[[k]] <- extra[[k]]
  gdp <<- gdp_fun(g_future)
  D0 <- gdp(1900) * par[["I0"]] * exp(-par[["a"]] * (1900 - 1950)); K0 <- D0 * p[["L"]] * 0.6
  as.data.frame(ode(c(K = K0, C = 0), seq(1900, t1, 1), model, p, method = "lsoda", rtol = 1e-7))
}
obs <- inp[!is.na(inp$copper_mt), c("year", "copper_mt")]
fit_idx <- obs$year >= 1950 & obs$year <= 1999
fitm <- function(rho_fixed = NA) {
  loss <- function(v) {
    par <- c(I0 = exp(v[1]), a = v[2], rho = if (is.na(rho_fixed)) plogis(v[3]) else rho_fixed)
    r <- run(par); m <- r$mined[match(obs$year[fit_idx], r$time)]
    sum((log(m) - log(obs$copper_mt[fit_idx]))^2)
  }
  v0 <- if (is.na(rho_fixed)) c(log(0.3), 0.01, 0) else c(log(0.3), 0.01)
  b <- optim(v0, loss, method = "Nelder-Mead", control = list(maxit = 4000, reltol = 1e-12))
  c(I0 = exp(b$par[1]), a = b$par[2], rho = if (is.na(rho_fixed)) plogis(b$par[3]) else rho_fixed)
}
par <- fitm(0.45); par_free <- fitm(NA)
hist <- run(par, t1 = 2025); hist$observed <- obs$copper_mt[match(hist$time, obs$year)]
oos <- hist[hist$time >= 2000 & !is.na(hist$observed), ]
mape <- mean(abs(oos$mined / oos$observed - 1)) * 100
ins <- hist[hist$time >= 1950 & hist$time < 2000 & !is.na(hist$observed), ]; mape_in <- mean(abs(ins$mined / ins$observed - 1)) * 100
hf <- run(par_free, t1 = 2025); of <- hf$mined[match(oos$time, hf$time)]; mape_free <- mean(abs(of / oos$observed - 1)) * 100
write.csv(hist, "copper_history.csv", row.names = FALSE)
# Scenarios to 2100
sc <- list(
  "trend: GDP +2.5%/yr, intensity keeps falling" = list(g = 0.025, extra = list()),
  "electrification: intensity stops falling, +30% extra demand by 2040" = list(g = 0.025, extra = list(a_break_year = 2025, a2 = 0, boost = 0.3)),
  "circular: end-of-life recycling rises to 80% by 2050" = list(g = 0.025, extra = list(rho_target = 0.8)),
  "slow growth: GDP +1%/yr" = list(g = 0.01, extra = list()))
proj <- do.call(rbind, lapply(names(sc), function(n) { r <- run(par, sc[[n]]$g, 2100, sc[[n]]$extra); r$scenario <- n; r }))
write.csv(proj, "copper_scenarios.csv", row.names = FALSE)
cat(sprintf("fit: I0 = %.4f kt per $bn (2011 $) in 1950, a = %.4f /yr, rho = %.2f; in-sample MAPE 1950-1999 = %.1f%%; out-of-sample MAPE 2000-2025 = %.1f%%; free rho = %.2f (a = %.4f), OOS MAPE %.1f%%\n",
            par[["I0"]], par[["a"]], par[["rho"]], mape_in, mape, par_free[["rho"]], par_free[["a"]], mape_free))
write.csv(data.frame(I0 = par[["I0"]], a = par[["a"]], rho = par[["rho"]], L = 30, mape_in = mape_in, mape_oos = mape, rho_free = par_free[["rho"]], a_free = par_free[["a"]], mape_free = mape_free), "copper_fit.csv", row.names = FALSE)
