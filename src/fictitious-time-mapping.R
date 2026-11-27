# ==============================================================================
# FICTITIOUS TIME MAPPING AND LINEARIZATION OF LPPL OSCILLATIONS
# Author: Paul Milne (2022) & Gemini Notebook Synthesis
# Description: This R script simulates a Johansen-Ledoit-Sornette (JLS) 
#              Log-Periodic Power Law (LPPL) trajectory leading up to a 
#              financial crash at critical time t_c. 
#              It demonstrates how transforming physical time 't' into the 
#              logarithmic "fictitious time" coordinate 'u = -log(t_c - t)'
#              regularizes the compressing oscillations into a uniform-frequency
#              wave, revealing the underlying Discrete Scale Invariance (DSI).
# No external package dependencies required. Runs in any standard R environment.
# ==============================================================================

# 1. Parameter Definitions
t_c   <- 100.0   # Critical crash time
t_min <- 0.0     # Start time
t_max <- 99.5     # End time of observation (close to t_c to observe singularity)

# LPPL Model Parameters
A     <- 10.0    # Constant baseline asset value
B     <- -2.0    # Amplitude of the power-law trend (negative for growth/bubble)
beta  <- 0.33    # Power-law critical exponent (typically ~ 0.33 in historical bubbles)
C     <- 0.2     # Amplitude of the log-periodic oscillations
omega <- 6.0     # Angular log-frequency of herding cycles
phi   <- 2.0     # Phase offset

# 2. Generate Time Series Data in Physical Time (t)
t <- seq(t_min, t_max, length.out = 1000)
x <- t_c - t  # Distance to critical point

# Exact JLS LPPL Formula
# I(t) = A + B * x^beta * (1 + C * cos(omega * log(x) + phi))
trend_part <- B * (x^beta)
osc_part   <- 1 + C * cos(omega * log(x) + phi)
I_t        <- A + trend_part * osc_part

# Isolated Oscillatory Component (to demonstrate pure regularized periodicity)
oscillations <- cos(omega * log(x) + phi)

# 3. Transform to Fictitious Logarithmic Time (u)
# u = -log(t_c - t) = -log(x)
# As t -> t_c, x -> 0, and u -> infinity
u <- -log(x)

# 4. Set Up PDF Graphic Output with Elegant Academic Styling
pdf_filename <- "fictitious_time_linearization.pdf"
pdf(pdf_filename, width = 11, height = 8.5)

# Style parameters (Muted Academic Palette)
bg_color   <- "#FAF9F6" # Alabaster / Off-white background
grid_color <- "#E5E5E0" # Light grey grid
line_color <- "#1F3A52" # Dark slate blue for JLS trajectory
osc_color  <- "#C0392B" # Muted crimson for pure oscillations
trend_col  <- "#7F8C8D" # Muted grey for trend
text_color <- "#2C3E50" # Deep charcoal for text

# Set plotting region parameters
par(
  bg = bg_color,
  col.axis = text_color,
  col.lab = text_color,
  col.main = text_color,
  fg = grid_color,
  font.main = 2,
  font.lab = 2,
  mar = c(5, 5, 4, 2),
  mfrow = c(2, 2)
)

# --- PANEL A: Physical JLS Trajectory ---
plot(
  t, I_t, type = "l", col = line_color, lwd = 2.5,
  xlab = "Physical Time (t)", 
  ylab = "Asset Price Index I(t)",
  main = "A: Accelerating LPPL Speculative Bubble",
  cex.main = 1.2, cex.lab = 1.1, cex.axis = 1.0,
  xlim = c(0, 100), ylim = c(2, 11),
  xaxt = "n"
)
axis(1, at = seq(0, 100, by = 20), col = text_color, col.ticks = text_color)
axis(2, col = text_color, col.ticks = text_color)
grid(nx = NULL, ny = NULL, col = grid_color, lty = "dotted", lwd = 1.2)
abline(v = t_c, col = osc_color, lty = "dashed", lwd = 1.5)
text(t_c - 6, 3.5, "Crash Time (t_c)", col = osc_color, pos = 4, font = 2, cex = 0.9)
# Add trend envelope
lines(t, A + trend_part * (1 + C), col = trend_col, lty = "dotted", lwd = 1.2)
lines(t, A + trend_part * (1 - C), col = trend_col, lty = "dotted", lwd = 1.2)

# --- PANEL B: Fictitious Time JLS Trajectory ---
plot(
  u, I_t, type = "l", col = line_color, lwd = 2.5,
  xlab = "Fictitious Logarithmic Time u = -log(t_c - t)", 
  ylab = "Asset Price Index I(u)",
  main = "B: Unfolded Trajectory in Fictitious Time",
  cex.main = 1.2, cex.lab = 1.1, cex.axis = 1.0,
  col.ticks = text_color, xaxt = "n"
)
# We plot u from -log(100) ~ -4.6 to -log(0.5) ~ 0.7
axis(1, col = text_color, col.ticks = text_color)
axis(2, col = text_color, col.ticks = text_color)
grid(nx = NULL, ny = NULL, col = grid_color, lty = "dotted", lwd = 1.2)
# Show trend envelope (which is linear in log-log space)
lines(u, A + B * exp(-beta * u) * (1 + C), col = trend_col, lty = "dotted", lwd = 1.2)
lines(u, A + B * exp(-beta * u) * (1 - C), col = trend_col, lty = "dotted", lwd = 1.2)

# --- PANEL C: Compressing Oscillations in Physical Time ---
plot(
  t, oscillations, type = "l", col = osc_color, lwd = 2,
  xlab = "Physical Time (t)",
  ylab = "Oscillation cos(w log(t_c - t) + phi)",
  main = "C: Compressing Oscillations (Physical Time)",
  cex.main = 1.2, cex.lab = 1.1, cex.axis = 1.0,
  xlim = c(0, 100), xaxt = "n"
)
axis(1, at = seq(0, 100, by = 20), col = text_color, col.ticks = text_color)
axis(2, col = text_color, col.ticks = text_color)
grid(nx = NULL, ny = NULL, col = grid_color, lty = "dotted", lwd = 1.2)
abline(v = t_c, col = osc_color, lty = "dashed", lwd = 1.5)

# --- PANEL D: Uniform Oscillations in Fictitious Time ---
plot(
  u, oscillations, type = "l", col = osc_color, lwd = 2,
  xlab = "Fictitious Logarithmic Time (u)",
  ylab = "Oscillation cos(-w u + phi)",
  main = "D: Uniform Periodicity (Fictitious Time)",
  cex.main = 1.2, cex.lab = 1.1, cex.axis = 1.0,
  xaxt = "n"
)
axis(1, col = text_color, col.ticks = text_color)
axis(2, col = text_color, col.ticks = text_color)
grid(nx = NULL, ny = NULL, col = grid_color, lty = "dotted", lwd = 1.2)

# End PDF capture
dev.off()

cat(paste0("\nSuccess! Simulated LPPL mapping script executed successfully.\n",
           "Visual output saved to: '", pdf_filename, "'\n\n",
           "========================================================================\n",
           "Mathematical Note on Linearization:\n",
           "-----------------------------------\n",
           "In Panel C, as t -> t_c, the physical herding oscillations compress infinitely.\n",
           "In Panel D, mapping the horizontal coordinate to u = -log(t_c - t) stretches\n",
           "the timescale near the critical point. The resulting phase becomes linear:\n",
           "  theta(u) = -omega * u + phi\n",
           "This maps the chaotic-looking herding acceleration into a perfectly periodic\n",
           "sinusoidal wave with a constant frequency 'omega' in log-space.\n",
           "========================================================================\n"))
