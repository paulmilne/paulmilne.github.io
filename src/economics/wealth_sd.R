# A small stock-and-flow model of the feedback loops in Wealth Part 3, solved with deSolve.
# Stocks: D firm dominance (share of the market held by the leading firms), V valuation multiple
# (1 = what profits justify), N competitive pressure from entrants, S founders' stake.
# Wealth relative to the economy is proportional to S * V * D.
library(deSolve); library(ggplot2); library(tidyr); library(dplyr); library(patchwork)

sd_model <- function(t, y, p) {
  with(as.list(c(y, p)), {
    R_cap   <- a * V * D * (1 - D)         # R2, R3: valuation buys capital, capital buys dominance (saturates at D = 1)
    B_entry <- b * N * D                   # B1: entrants erode dominance
    dD      <- R_cap - B_entry
    R_sent  <- phi * dD / max(D, 1e-9)     # R2, R3: faster profit growth raises the share price
    B_corr  <- kappa * (V - 1)             # B3: prices drift back to what profits justify
    dV      <- R_sent - B_corr
    dN      <- c_in * max(D - D0, 0) - e * N   # B1: excess profits attract entry, which decays
    dS      <- -delta * S                  # B2: death, heirs, giving and diversification
    list(c(dD, dV, dN, dS), R_cap = R_cap, B_entry = B_entry, R_sent = R_sent, B_corr = B_corr, w = S * V * D)
  })
}
base  <- c(a = 0.3, b = 0.5, phi = 0.5, kappa = 0.2, c_in = 0.3, D0 = 0.1, e = 0.15, delta = 0.02)
y0    <- c(D = 0.1, V = 1.0, N = 0.0, S = 0.3)
times <- seq(0, 60, by = 0.1)
scen  <- list("Reinforcing loops only"           = c(c_in = 0, kappa = 0, delta = 0),
              "Weak entry (moats, network effects)" = c(c_in = 0.08),
              "All loops"                         = c())
runs <- bind_rows(lapply(names(scen), function(nm) {
  p <- base; p[names(scen[[nm]])] <- scen[[nm]]
  out <- as.data.frame(ode(y0, times, sd_model, p, method = "lsoda"))
  out$scenario <- nm; out$w <- out$w / out$w[1]; out
}))
runs$scenario <- factor(runs$scenario, levels = names(scen))
cols <- c("Reinforcing loops only" = "#7b4fa3", "Weak entry (moats, network effects)" = "#d9622b", "All loops" = "#1f5fa8")
th <- theme_minimal(base_size = 11) + theme(legend.position = "bottom", panel.grid.minor = element_blank(), plot.title = element_text(size = 11))

p1 <- ggplot(runs, aes(time, w, colour = scenario)) + geom_line(linewidth = 1) + scale_y_log10() +
  scale_colour_manual(values = cols, name = NULL) + labs(x = "years", y = "wealth relative to the economy (start = 1)",
  title = "Wealth of the leading fortunes") + th
p2 <- ggplot(runs, aes(time, D, colour = scenario)) + geom_line(linewidth = 1) + scale_colour_manual(values = cols, name = NULL) +
  labs(x = "years", y = "share of the market", title = "Firm dominance") + coord_cartesian(ylim = c(0, 1)) + th
fig_sd <- (p1 | p2) + plot_layout(guides = "collect") & theme(legend.position = "bottom")

# loop dominance in the "All loops" run: which loops are winning the tug of war over dominance and price?
al <- runs %>% filter(scenario == "All loops") %>%
  transmute(time, `R: valuation buys dominance (R2, R3)` = R_cap, `B: entry erodes it (B1)` = -B_entry,
            `R: profit growth lifts price (R2, R3)` = R_sent, `B: price corrects (B3)` = -B_corr, D, V) %>%
  mutate(dominant = ifelse(`R: valuation buys dominance (R2, R3)` + `B: entry erodes it (B1)` > 0, "reinforcing", "balancing"))
ld <- al %>% pivot_longer(c(2, 3), names_to = "loop", values_to = "rate")
lv <- al %>% pivot_longer(c(4, 5), names_to = "loop", values_to = "rate")
shade <- al %>% mutate(grp = cumsum(dominant != lag(dominant, default = first(dominant)))) %>%
  group_by(grp, dominant) %>% summarise(t0 = min(time), t1 = max(time), .groups = "drop") %>% filter(dominant == "balancing")
p3 <- ggplot() + geom_rect(data = shade, aes(xmin = t0, xmax = t1, ymin = -Inf, ymax = Inf), fill = "#d9622b", alpha = 0.08) +
  geom_line(data = ld, aes(time, rate, colour = loop), linewidth = 0.9) + geom_hline(yintercept = 0, colour = "grey40") +
  scale_colour_manual(values = c("R: valuation buys dominance (R2, R3)" = "#1f5fa8", "B: entry erodes it (B1)" = "#d9622b"), name = NULL) + guides(colour = guide_legend(ncol = 1)) +
  labs(x = "years", y = "contribution to change in dominance per year", title = "Dominance: shaded where balancing loops win") + th
p4 <- ggplot() + geom_rect(data = shade, aes(xmin = t0, xmax = t1, ymin = -Inf, ymax = Inf), fill = "#d9622b", alpha = 0.08) +
  geom_line(data = lv, aes(time, rate, colour = loop), linewidth = 0.9) + geom_hline(yintercept = 0, colour = "grey40") +
  scale_colour_manual(values = c("R: profit growth lifts price (R2, R3)" = "#1f5fa8", "B: price corrects (B3)" = "#d9622b"), name = NULL) + guides(colour = guide_legend(ncol = 1)) +
  labs(x = "years", y = "contribution to change in price multiple per year", title = "Share price: sentiment against correction") + th
fig_dom <- p3 | p4

if (sys.nframe() == 0) {   # run as a script: save the figures and print a summary
  ggsave("sd_scenarios.png", fig_sd, width = 10, height = 4.2, dpi = 130)
  ggsave("sd_dominance.png", fig_dom, width = 10, height = 4.4, dpi = 130)
  print(runs %>% filter(time %in% c(0, 10, 20, 30, 40, 60)) %>% select(scenario, time, D, V, N, S, w) %>% mutate(across(where(is.numeric), ~round(.x, 2))))
}
