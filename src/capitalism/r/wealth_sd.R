# Wealth-to-income stock-and-flow model for Part 6b.
# Stock: private wealth W. Inflows: saving s*Y and real capital gains q*W. Income Y grows at the observed rate g(t).
# In ratio form, beta = W/Y obeys d(beta)/dt = s + (q - g(t)) * beta, with steady state beta* = s / (g - q) when g > q.
library(deSolve)
d <- read.csv("wealth_inputs.csv")
model <- function(t, y, p) {
  g <- p$gfun(t)
  list(c(beta = p$s + (p$q - g) * y[["beta"]]))
}
run <- function(dc, s, q, y0, y1, beta0, gover = NULL) {
  gg <- dc$g; if (!is.null(gover)) gg[dc$year >= gover$from] <- gover$g
  gfun <- approxfun(dc$year, gg, method = "constant", rule = 2)
  out <- ode(c(beta = beta0), seq(y0, y1, 1), model, list(s = s, q = q, gfun = gfun), method = "rk4", hmax = 0.05)
  data.frame(year = out[, 1], beta = out[, 2])
}
# s and q are not separately identified from the wealth ratio alone (more saving and more capital gains look alike),
# so the saving rate is fixed at a value typical of rich countries (Piketty and Zucman 2014: roughly 7-13% of national income)
# and only the real capital-gains rate q is fitted. S_FIX is varied as a sensitivity check.
S_FIX <- as.numeric(Sys.getenv("S_FIX", "0.10"))
fit <- function(dc, y0, y1) {
  b0 <- dc$beta[dc$year == y0]
  obs <- dc[dc$year >= y0 & dc$year <= y1, ]
  f <- function(q) { r <- run(dc, S_FIX, q, y0, y1, b0); sum((log(r$beta) - log(obs$beta))^2) }
  o <- optimize(f, c(-0.05, 0.06))
  list(s = S_FIX, q = o$minimum, sse = o$objective)
}
res <- list(); paths <- list()
for (iso in unique(d$iso)) {
  dc <- d[d$iso == iso, ]
  dc$g[is.na(dc$g)] <- mean(dc$g, na.rm = TRUE)
  full <- fit(dc, 1980, 2024)
  ins <- fit(dc, 1980, 2007)
  b80 <- dc$beta[dc$year == 1980]
  p_full <- run(dc, full$s, full$q, 1980, 2024, b80)
  p_oos <- run(dc, ins$s, ins$q, 1980, 2024, b80)
  g7090 <- mean(dc$g[dc$year >= 1971 & dc$year <= 1990])
  p_cf_g <- run(dc, full$s, full$q, 1980, 2024, b80, list(from = 1991, g = g7090))
  p_cf_q <- run(dc, full$s, 0, 1980, 2024, b80)
  obs <- dc[dc$year >= 1980 & dc$year <= 2024, ]
  m_in <- obs$year <= 2007; m_out <- obs$year >= 2008
  mape <- function(a, b) 100 * mean(abs(a / b - 1))
  res[[iso]] <- data.frame(iso = iso, s = full$s, q = full$q, s_in = ins$s, q_in = ins$q,
    err_full = mape(p_full$beta, obs$beta), err_in = mape(p_oos$beta[m_in], obs$beta[m_in]), err_out = mape(p_oos$beta[m_out], obs$beta[m_out]),
    beta80 = b80, beta24 = obs$beta[obs$year == 2024], fit24 = tail(p_full$beta, 1), cf_g24 = tail(p_cf_g$beta, 1), cf_q24 = tail(p_cf_q$beta, 1),
    g7090 = g7090, g0824 = mean(dc$g[dc$year >= 2008]), bstar_now = ifelse(mean(dc$g[dc$year >= 2008]) > full$q, full$s / (mean(dc$g[dc$year >= 2008]) - full$q), NA))
  paths[[iso]] <- data.frame(iso = iso, year = p_full$year, obs = obs$beta, fit = p_full$beta, oos = p_oos$beta, cf_g = p_cf_g$beta, cf_q = p_cf_q$beta)
}
R <- do.call(rbind, res); P <- do.call(rbind, paths)
sfx <- ifelse(S_FIX == 0.10, "", paste0("_s", S_FIX))
write.csv(R, paste0("wealth_fit", sfx, ".csv"), row.names = FALSE); write.csv(P, paste0("wealth_paths", sfx, ".csv"), row.names = FALSE)
# check values for the JS widget: constant g, s, q from beta0 = 3 over 50 years
chk <- data.frame(); for (pp in list(c(0.03, 0.10, 0.01), c(0.01, 0.10, 0.01), c(0.015, 0.08, 0.02))) {
  dc <- data.frame(year = 0:50, g = pp[1]); r <- run(dc, pp[2], pp[3], 0, 50, 3)
  chk <- rbind(chk, data.frame(g = pp[1], s = pp[2], q = pp[3], year = r$year, beta = r$beta)) }
write.csv(chk, "wealth_check.csv", row.names = FALSE)
print(format(R, digits = 3))
