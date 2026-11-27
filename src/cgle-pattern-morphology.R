# ==============================================================================
# CGLE spatial 1D Morphogenesis & Pattern Formation Simulation
# Author: Gemini Notebook (Colleague to Paul Milne)
# Date: September 2026
#
# DESCRIPTION:
# This script simulates the 1D Complex Ginzburg-Landau Equation (CGLE) over space
# and time. It models biological pattern formation, morphogen diffusion, and
# cellular oscillation synchronization (analogous to Turing systems and somite 
# clock segmentation).
#
# MATHEMATICS:
#   dA/dt = A + (1 + i*c1) * d^2A/dx^2 - (1 - i*c3) * |A|^2 * A
#
#   Where:
#     - A(x,t) is the complex amplitude of the morphogen field.
#     - c1 represents linear dispersion (phase diffusion vs amplitude diffusion).
#     - c3 represents non-linear frequency corrections (analogous to the non-linear
#       frequency corrections in the JLS bubble dynamics).
#
# OUTPUT:
# Generates a PDF 'cgle_spatial_morphology.pdf' containing a
# space-time kymograph (heatmap) illustrating the self-organization of traveling
# pigment waves and stripe-like morphological structures from noise.
# ==============================================================================

library(ggplot2)
library(dplyr)
library(tidyr)
library(patchwork)

theme_set(theme_minimal(base_size = 12))

# --- Define Academic Style Color Palettes ---
# Warm editorial-styled color map (Alabaster to Terracotta/Crimson)
col_palette <- colorRampPalette(c("#f7f5f0", "#e8e1d5", "#c5b8a5", "#a38d72", "#bd5d38", "#822c1a"))(100)
# Circular/Periodic color palette for the cyclic phase variable [-pi, pi]
phase_colors <- colorRampPalette(c("#4575b4", "#e0f3f8", "#fee090", "#d73027", "#4575b4"))(100)

# --- Simulation Parameters ---
N   <- 200        # Number of spatial grid points (1D tissue cells)
L   <- 100.0      # Physical length of the tissue boundary
dx  <- L / N      # Spatial step size
dt  <- 0.04       # Time step (respects stability criterion dt < dx^2 / 2)
steps <- 4000     # Total simulation time steps
save_interval <- 8 # Only save every Nth frame to optimize plotting memory

# Model Parameters:
# c1 = -1.0, c3 = 1.5 places the system in the coherent "traveling wave" regime.
# This mimics coordinated waves of pigmentation or developmental clock propagation.
c1  <- -1.0
c3  <- 1.5

# --- Initialization ---
# Start the system near the unstable trivial state A = 0 with tiny random fluctuations
# (representing unstructured biological tissue before cellular differentiation kicks in)
set.seed(42)
A <- (runif(N, -0.05, 0.05) + 1i * runif(N, -0.05, 0.05))

# Prepare matrix to record space-time evolution
n_saves <- steps / save_interval
amplitude_history <- matrix(0, nrow = n_saves, ncol = N)
phase_history     <- matrix(0, nrow = n_saves, ncol = N)

# --- Finite-Difference PDE Solver (Periodic Boundary Conditions) ---
save_idx <- 1
for (t_step in 1:steps) {

  # Calculate spatial 2nd derivative (Laplacian) using periodic boundaries
  # A[i-1] is simulated by rotating vector right; A[i+1] by rotating left.
  left_neighbor  <- c(A[N], A[1:(N-1)])
  right_neighbor <- c(A[2:N], A[1])

  laplacian <- (left_neighbor - 2*A + right_neighbor) / (dx^2)

  # CGLE Evolution Step:
  # Real part of coupling drives diffusion (smoothing).
  # Imaginary part of coupling (c1) drives spatial phase shifts (wave propagation).
  # Cubic term regulates growth and drives localized phase-locking.
  dA <- A + (1 + 1i * c1) * laplacian - (1 - 1i * c3) * (Mod(A)^2) * A

  A <- A + dA * dt

  # Save history at regular intervals
  if (t_step %% save_interval == 0 && save_idx <= n_saves) {
    amplitude_history[save_idx, ] <- Mod(A)
    phase_history[save_idx, ]     <- Arg(A)
    save_idx <- save_idx + 1
  }
}

# --- Tidy the space-time histories into long data frames for ggplot ---
time_axis  <- seq(0, steps * dt, length.out = n_saves)
space_axis <- seq(0, L, length.out = N)

to_long <- function(mat, value_name) {
  mat |>
    as.data.frame() |>
    setNames(space_axis) |>
    mutate(time = time_axis) |>
    pivot_longer(-time, names_to = "space", values_to = value_name) |>
    mutate(space = as.numeric(space))
}

amplitude_df <- to_long(amplitude_history, "amplitude")
phase_df     <- to_long(phase_history, "phase")

# Spatial spread of the amplitude field at each point in time, to make the
# saturation transient (panel A appearing "solid") legible as a decay curve.
amplitude_variance <- amplitude_df |>
  group_by(time) |>
  summarise(sd_amplitude = sd(amplitude), .groups = "drop")

transient_end <- amplitude_variance |>
  filter(sd_amplitude < 0.01) |>
  slice(1) |>
  pull(time)

# ------------------------------------------------------------------------------
# PANEL 1: Space-Time Kymograph (Morphogen Amplitude)
# Shows the self-organization of stripe-like patterns and traveling waves.
# ------------------------------------------------------------------------------
p1 <- ggplot(amplitude_df, aes(space, time, fill = amplitude)) +
  geom_raster() +
  scale_fill_gradientn(colors = col_palette) +
  annotate("label", x = L * 0.5, y = steps * dt * 0.05,
           label = "Uniform state (unstable noise)", color = "#444444", fill = "#f7f5f0",
           fontface = "italic", size = 3) +
  annotate("segment", x = L * 0.5, xend = L * 0.5, y = steps * dt * 0.1, yend = steps * dt * 0.25,
           arrow = arrow(length = unit(0.08, "inches")), color = "#222222", linewidth = 0.7) +
  annotate("label", x = L * 0.5, y = steps * dt * 0.75,
           label = "Amplitude saturates to a\nuniform plane wave, |A| ~ 1", color = "#822c1a", fill = "#f7f5f0",
           fontface = "bold", size = 3, alpha = 0.85) +
  labs(
    x = "Spatial dimension (x) [cell coordinate]",
    y = "Continuous developmental time (t)",
    fill = "|A(x,t)|",
    title = "A: Morphogen amplitude |A(x,t)|"
  )

# ------------------------------------------------------------------------------
# PANEL 2: Space-Time Phase Profile (Topological Features)
# The amplitude field above saturates to a near-constant plane wave once the
# transient dies out; the actual stripe/wave structure lives in the PHASE,
# not the amplitude, so the pattern annotations belong on this panel.
# ------------------------------------------------------------------------------
p2 <- ggplot(phase_df, aes(space, time, fill = phase)) +
  geom_raster() +
  scale_fill_gradientn(colors = phase_colors, limits = c(-pi, pi)) +
  annotate("text", x = L * 0.25, y = steps * dt * 0.75,
           label = "Emergence of\nstable stripes", color = "#1a1a1a", fontface = "bold", size = 3) +
  annotate("text", x = L * 0.75, y = steps * dt * 0.65,
           label = "Symmetry-breaking\nwaves", color = "#1a1a1a", fontface = "bold", size = 3) +
  labs(
    x = "Spatial dimension (x) [cell coordinate]",
    y = "Continuous developmental time (t)",
    fill = "Arg(A)",
    title = "B: Morphological phase Arg(A(x,t))"
  )

# ------------------------------------------------------------------------------
# PANEL 3: Amplitude Variance Over Time (Saturation Transient)
# The spatial standard deviation of |A| collapses from noise-level spread down
# to near zero, quantifying exactly when panel A's field becomes uniform.
# ------------------------------------------------------------------------------
p3 <- ggplot(amplitude_variance, aes(time, sd_amplitude)) +
  geom_line(color = "#822c1a", linewidth = 0.9) +
  { if (length(transient_end) > 0) {
      list(
        geom_vline(xintercept = transient_end, linetype = "dashed", color = "#444444", linewidth = 0.5),
        annotate("text", x = transient_end, y = max(amplitude_variance$sd_amplitude) * 0.9,
                 label = "transient ends", hjust = -0.1, size = 3, color = "#444444")
      )
    } } +
  scale_y_log10() +
  labs(
    x = "Continuous developmental time (t)",
    y = "SD of |A(x,t)| across space (log scale)",
    title = "C: Amplitude saturation transient"
  )

# --- Combine panels and save ---
combined <- (p1 | p2) / p3 +
  plot_layout(heights = c(3, 1)) +
  plot_annotation(
    title = "Self-organization and spatial morphogenesis in the complex Ginzburg-Landau model",
    subtitle = "Continuous-time modeling of biological tissue oscillations and spatial pattern formation via 1D finite differences.",
    caption = "Parameters: N = 200, dt = 0.04, dx = 0.5. Coefficients: c1 = -1.0 (phase dispersion), c3 = 1.5 (non-linear frequency correction)."
  )

combined

pdf_filename <- "cgle_spatial_morphology.pdf"
ggsave(pdf_filename, combined, width = 11, height = 9.5)
