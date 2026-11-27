# ==============================================================================
# BIFURCATION VS. LANGEVIN DYNAMICS - VERSION 2 (MULTI-CLASS GMM SCORE FLUID)
# ==============================================================================
# This R script simulates stochastic trajectories (Langevin diffusion) inside a 
# multi-class Gaussian Mixture Model (GMM) potential landscape. It demonstrates 
# how score-based generative paths bifurcate from high-noise states near the origin
# into distinct, stable "class basins," illustrating the emergence of semantic 
# categories in modern score-based diffusion models.
#
# RUNNING THE SCRIPT:
# Run source("bifurcation_vs_langevin-v2.R") in any standard R console or RStudio.
# It requires zero package dependencies and will output a publication-quality 
# PDF visualization named "gmm_langevin_phase_portrait.pdf" in your directory.
# ==============================================================================

# 1. PARAMETERS & PROBLEM CONFIGURATION
set.seed(42)  # For reproducible stochastic paths

# Define 3 classes (modes) in 2D space symmetrically arranged around the origin
# with slightly asymmetric weights (prior probabilities) to represent real-world bias
modes <- list(
  class_A = list(mu = c(1.0, 0.0),      weight = 0.45, col = "#cc5500", name = "Class A (Leopard)"),
  class_B = list(mu = c(-0.5, 0.866),   weight = 0.30, col = "#0055cc", name = "Class B (Wolf)"),
  class_C = list(mu = c(-0.5, -0.866),  weight = 0.25, col = "#22aa55", name = "Class C (Eagle)")
)
well_sigma <- 0.35  # Width of each class well (local variance)
noise_strength <- 0.15  # Stochastic diffusion coefficient g

# 2. THE MATHEMATICAL GMM POTENTIAL & SCORE FUNCTION
# Gaussian probability density
gaussian_pdf <- function(x, mu, sigma) {
  d <- length(x)
  diff <- x - mu
  exp(-sum(diff^2) / (2 * sigma^2)) / (2 * pi * sigma^2)^(d/2)
}

# The true GMM probability density function p(x)
gmm_density <- function(x) {
  sum(sapply(modes, function(m) m$weight * gaussian_pdf(x, m$mu, well_sigma)))
}

# The Score Function s(x) = grad(log p(x)) = grad(p(x)) / p(x)
# Derived analytically for the GMM:
gmm_score <- function(x) {
  p_tot <- gmm_density(x)
  if (p_tot < 1e-12) return(c(0, 0)) # Numerical stabilizer
  
  grad_p <- c(0, 0)
  for (m in modes) {
    p_i <- m$weight * gaussian_pdf(x, m$mu, well_sigma)
    # Gradient of Gaussian: - (x - mu) / sigma^2 * pdf
    grad_p <- grad_p - (x - m$mu) / (well_sigma^2) * p_i
  }
  return(grad_p / p_tot)
}

# 3. LANGEVIN TRAJECTORY SIMULATOR (EULER-MARUYAMA)
simulate_langevin_path <- function(start_pos, steps = 150, dt = 0.01) {
  path <- matrix(NA, nrow = steps + 1, ncol = 2)
  path[1, ] <- start_pos
  
  for (t in 1:steps) {
    curr <- path[t, ]
    score <- gmm_score(curr)
    
    # SDE: dXt = score(Xt)*dt + g*dWt
    # Euler-Maruyama step: Xt+1 = Xt + score*dt + g * sqrt(dt) * Z
    noise <- rnorm(2, mean = 0, sd = 1)
    next_pos <- curr + score * dt + noise_strength * sqrt(dt) * noise
    
    # Boundary capping to keep visual paths within standard ranges
    if (sum(next_pos^2) > 9) next_pos <- next_pos * (3 / sqrt(sum(next_pos^2)))
    path[t + 1, ] <- next_pos
  }
  return(path)
}

# 4. PLOTTING THE GMM PHASE LANDSCAPE & TRAJECTORIES
pdf_filename <- "gmm_langevin_phase_portrait.pdf"
pdf(pdf_filename, width = 11, height = 5.5)

# Set elegant layout (1 row, 2 columns) with custom academic margins
par(mfrow = c(1, 2), mar = c(4.5, 4.5, 3.5, 1.5), bg = "#fcfaf7")

# --- LEFT SUBPLOT: The Multi-Class GMM Potential & Generative Paths ---
# Create a grid to evaluate potential landscape U(x) = -log p(x)
grid_size <- 100
x_vals <- seq(-2, 2, length.out = grid_size)
y_vals <- seq(-2, 2, length.out = grid_size)
z_vals <- matrix(NA, nrow = grid_size, ncol = grid_size)

for (i in 1:grid_size) {
  for (j in 1:grid_size) {
    z_vals[i, j] <- -log(gmm_density(c(x_vals[i], y_vals[j])))
  }
}

# Plot the free energy landscape contours
contour(x_vals, y_vals, z_vals, nlevels = 25, col = "#e0dad0",
        xlab = "Latent Feature Dimension 1 (x)", ylab = "Latent Feature Dimension 2 (y)",
        main = "GMM Score Field & Denoising Paths",
        cex.lab = 1.1, cex.main = 1.15, font.main = 2)
grid(col = "#e8e3d9", lty = 1)

# Annotate the stable attractor wells (learned clean classes)
for (m in modes) {
  points(m$mu[1], m$mu[2], col = m$col, pch = 19, cex = 1.8)
  text(m$mu[1], m$mu[2], labels = m$name, pos = 3, col = m$col, font = 2, cex = 0.8)
}

# Plot the unstable saddle at the origin (representing high-noise ambiguity)
points(0, 0, col = "#7f8c8d", pch = 13, cex = 1.5, lwd = 2)
text(0, 0, labels = "Unstable Origin\n(Infinite Noise)", pos = 1, col = "#5c6466", font = 3, cex = 0.75)

# Simulate and overlay multiple paths starting near the origin
# Watch how stochastic fluctuations at the origin break symmetry and resolve into clean classes
num_paths <- 10
for (p in 1:num_paths) {
  # Start trajectories with tiny random offsets from the origin (e.g., thermal noise)
  start <- rnorm(2, mean = 0, sd = 0.05)
  trajectory <- simulate_langevin_path(start, steps = 200, dt = 0.01)
  
  # Color-code path segments: they start neutral grey and transition to well color
  lines(trajectory[, 1], trajectory[, 2], col = "#99958f", lwd = 1.2, lty = 2)
  
  # Draw a subtle arrow indicating flow direction
  n_pts <- nrow(trajectory)
  arrows(trajectory[n_pts-15, 1], trajectory[n_pts-15, 2],
         trajectory[n_pts, 1], trajectory[n_pts, 2],
         col = "#6b6762", length = 0.08, lwd = 1.5)
}


# --- RIGHT SUBPLOT: Class Transition Probability vs. Starting Offset ---
# This simulates the critical phase transition. We release particles at varying starting
# distances along a specific cross-section (e.g., from Class A towards Class B)
# and count which well they collapse into. This mimics the transition boundary crossing.

x_start_sweep <- seq(-1.2, 1.2, length.out = 40)
n_reps <- 50  # Monte Carlo paths per starting point
collapse_counts <- matrix(0, nrow = length(x_start_sweep), ncol = 3) # A, B, C counts

for (i in 1:length(x_start_sweep)) {
  for (r in 1:n_reps) {
    # Sweep along the diagonal axis
    start <- c(x_start_sweep[i], 0.2)
    path <- simulate_langevin_path(start, steps = 150, dt = 0.01)
    final_pos <- path[nrow(path), ]
    
    # Calculate distance to each class well center
    dists <- sapply(modes, function(m) sum((final_pos - m$mu)^2))
    closest_well <- which.min(dists)
    
    # Count the collapse event
    collapse_counts[i, closest_well] <- collapse_counts[i, closest_well] + 1
  }
}

# Convert counts to probabilities
prob_A <- collapse_counts[, 1] / n_reps
prob_B <- collapse_counts[, 2] / n_reps
prob_C <- collapse_counts[, 3] / n_reps

# Plot probability transitions showing the sharp decision boundary
plot(x_start_sweep, prob_A, type = "n", ylim = c(0, 1),
     xlab = "Initial Shift along Latent Axis (x_0)", ylab = "Probability of Class Reconstruction",
     main = "Bifurcation & Decision Boundary Transition",
     cex.lab = 1.1, cex.main = 1.15, font.main = 2)
grid(col = "#e8e3d9", lty = 1)

# Plot transition curves for each class
lines(x_start_sweep, prob_A, col = modes$class_A$col, lwd = 3.0)
lines(x_start_sweep, prob_B, col = modes$class_B$col, lwd = 2.5, lty = 2)
lines(x_start_sweep, prob_C, col = modes$class_C$col, lwd = 2.5, lty = 3)

# Highlight critical transition threshold
abline(v = 0, col = "#7f8c8d", lty = 4, lwd = 1.2)
text(0.05, 0.5, "Saddle Point (Origin)\nDecision Boundary", srt = 90, adj = c(0.5, -0.4), col = "#5c6466", cex = 0.8)

# Add Legend
legend("right", legend = c("Class A (Leopard)", "Class B (Wolf)", "Class C (Eagle)"),
       col = c(modes$class_A$col, modes$class_B$col, modes$class_C$col),
       lty = c(1, 2, 3), lwd = 2.5, bg = "white", cex = 0.8)

dev.off()
cat("Simulation complete! PDF generated as 'gmm_langevin_phase_portrait.pdf'\n")
