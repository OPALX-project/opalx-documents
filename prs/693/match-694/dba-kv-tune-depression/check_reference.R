# Independent matrix eigensolver and step-refinement checks; base R only.
options(digits = 16)
coarse <- read.csv("reference-10mm.csv")
medium <- read.csv("reference-5mm.csv")
fine <- read.csv("reference-2p5mm.csv")
stopifnot(identical(coarse$current_A, fine$current_A),
          identical(medium$current_A, fine$current_A))
columns <- c("Qx", "Qy", "eta_x", "eta_y", "envelope_radius_cell")
refinement <- data.frame(quantity = columns,
                        difference_10_to_5mm = NA_real_,
                        difference_5_to_2p5mm = NA_real_, ratio = NA_real_)
for (i in seq_along(columns)) {
    column <- columns[i]
    first <- max(abs(coarse[[column]] - medium[[column]]))
    second <- max(abs(medium[[column]] - fine[[column]]))
    refinement[i, 2:4] <- c(first, second, first / second)
}
stopifnot(max(refinement$difference_5_to_2p5mm) < 1e-9,
          min(refinement$ratio) > 12, max(refinement$ratio) < 20)
write.csv(refinement, "refinement.csv", row.names = FALSE)

matrices <- read.csv("reference-2p5mm-envelope-matrices.csv")
spectral_radius <- numeric(nrow(matrices))
max_reciprocal_error <- 0
for (i in seq_len(nrow(matrices))) {
    m <- matrix(as.numeric(matrices[i, -1]), 4, 4, byrow = TRUE)
    lambda <- eigen(m, only.values = TRUE)$values
    spectral_radius[i] <- max(Mod(lambda))
    for (z in lambda) {
        max_reciprocal_error <- max(max_reciprocal_error, min(Mod(lambda - 1 / z)))
    }
}
eigen_error <- max(abs(spectral_radius - fine$envelope_radius_cell))
stopifnot(eigen_error < 1e-10, max_reciprocal_error < 1e-10,
          max(fine$periodic_residual_scaled) < 2e-12,
          max(fine$envelope_symplectic_error) < 1e-10)

# Input values and current conversion. These are alternatives, not interchangeable models.
light_speed <- 299792458
rest_energy_eV <- 510998.950
momentum_eV <- 250510478.1131461
beta_gamma <- momentum_eV / rest_energy_eV
beta <- beta_gamma / sqrt(1 + beta_gamma^2)
circumference <- 6 * (2 * pi / 3 + 2.2)
circulating_current <- 1e-15 * beta * light_speed / circumference
gaussian_peak_current <- 1e-15 * beta * light_speed / (sqrt(2 * pi) * 1e-9)
cat("Refinement over all 101 currents, 0 to 10000 A:\n")
print(refinement, row.names = FALSE)
cat("R eigen() vs symplectic-polynomial spectral radius max error:", eigen_error, "\n")
cat("Eigenvalue reciprocal-pair max error:", max_reciprocal_error, "\n")
cat("Max scaled periodic residual:", max(fine$periodic_residual_scaled), "\n")
cat("Max envelope symplectic error:", max(fine$envelope_symplectic_error), "\n")
cat("Uniformly circulating 1 fC current [A]:", circulating_current, "\n")
cat("1 nm Gaussian peak current [A], NOT a coasting-KV current:", gaussian_peak_current, "\n")
cat("Fine-step representative currents:\n")
print(fine[fine$current_A %in% c(0, 100, 1000, 5000, 10000),
           c("current_A", "Qx", "Qy", "eta_x", "eta_y", "envelope_radius_cell")], row.names = FALSE)
unstable <- fine$current_A[spectral_radius > 1 + 1e-6]
cat("Sampled envelope-unstable currents [A]:", unstable, "\n")
cat("No stopband-boundary refinement is performed.\n")
cat("PASS: all independent eigensolver and step-refinement checks.\n")
