---
department_id: mathematics
title: "Mathematics and Engineering"
target_tools: 1500
registered_tools: 55
verified_tools: 55
tags: [department, mathematics]
---

# Mathematics and Engineering (`mathematics`)

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

- **Target Allocation:** 1,500
- **Currently Registered:** 55
- **Verified Countable:** 55
- **Module Directory:** `capabilities/mathematics`

## Taxonomy Subcategories & Families

### Symbolic Algebra, Calculus & Equations (`symbolic_calculus` — Target: 550)
Families: `symbolic_solve`, `symbolic_diff_int`, `expression_simplify`, `matrix_eigen`

### Numerical Methods, Geometry & Signal Math (`numerical_geometry` — Target: 550)
Families: `root_finding`, `fft_spectrum`, `polygon_area_centroid`, `numerical_ode`

### Electrical, Mechanical & Unit Dimensional Math (`engineering_units` — Target: 400)
Families: `ohms_rlc_calc`, `beam_deflection`, `dimensional_units`, `tolerance_stackup`

## Implemented Capabilities

- **`math.calculus.jacobian_symbolic`** (VERIFIED, `local_free`) — SymPy Analytical Vector Jacobian & Point Evaluator: Compute exact symbolic Jacobian partial derivative matrix for vector expressions and evaluate at a point.
- **`math.calculus.newton_raphson_root`** (VERIFIED, `local_free`) — Symbolic Derivative Newton-Raphson Scalar Root Finder: Differentiate scalar expression f(x) via SymPy and run Newton-Raphson iterations from initial_x cleanly.
- **`math.engineering.beam_simply_supported`** (VERIFIED, `local_free`) — Simply Supported Beam Deflection & Moment: Compute max bending moment, max shear force, and midspan deflection for a simply supported beam under uniform distributed load.
- **`math.engineering.heat_conduction_fourier`** (VERIFIED, `local_free`) — Multi-Layer 1D Fourier Steady-State Heat Transfer: Compute composite slab thermal resistance R_total and steady-state Fourier heat transfer watts across material layers.
- **`math.engineering.ohms_rlc_resonance`** (VERIFIED, `local_free`) — Series RLC Resonance & Impedance Calculator: Compute resonant frequency f0, quality factor Q, bandwidth, and impedance magnitude for a series RLC circuit.
- **`math.engineering.parallel_resistors_thermal`** (VERIFIED, `local_free`) — Parallel Resistor Network Equivalent Resistance & Power: Calculate equivalent parallel resistance R_eq, total supply current, and thermal power dissipation V^2 / R_eq.
- **`math.engineering_units.awg_wire_resistance_drop`** (VERIFIED, `local_free`) — DC Copper Conductor Voltage Drop & I^2*R Heat Dissipation: Compute round-trip copper DC resistance, voltage drop %, and I^2R heat loss from conductor mm^2 area and current.
- **`math.engineering_units.decibel_power_voltage_gain`** (VERIFIED, `local_free`) — RF / Signal Linear Ratio to Power & Amplitude Decibels (dB): Convert linear output/input power or voltage ratio cleanly into 10*log10 (power) and 20*log10 (amplitude) decibels.
- **`math.engineering_units.reynolds_flow_regime_calc`** (VERIFIED, `local_free`) — Fluid Pipe Reynolds Number & Flow Regime Classifier: Compute dimensionless Reynolds number Re = rho * v * D / mu and classify laminar (<2300), transitional, or turbulent (>4000).
- **`math.engineering_units.si_unit_prefix_scale`** (VERIFIED, `local_free`) — SI Metric & Binary Prefix Engineering Scaler: Convert numerical magnitudes across SI metric prefixes (pico to tera) cleanly.
- **`math.geometry.circle_line_intersect`** (VERIFIED, `local_free`) — Analytical 2D Circle-Line Intersection Solver: Compute exact 0, 1, or 2 intersection coordinates between an infinite 2D line (P1->P2) and circle (C, R).
- **`math.geometry.convex_hull_2d`** (VERIFIED, `local_free`) — 2D Convex Hull (Andrew's Monotone Chain): Compute the counter-clockwise 2D convex hull vertices and enclosed area for a set of 2D points.
- **`math.geometry.point_in_polygon_wn`** (VERIFIED, `local_free`) — Winding-Number 2D Point-in-Polygon Inclusion Test: Determine whether a 2D test point lies inside an arbitrary simple polygon using Dan Sunday's winding number algorithm.
- **`math.geometry.polygon_metrics`** (VERIFIED, `local_free`) — 2D Polygon Area, Perimeter & Centroid: Calculate area, perimeter, and centroid of a simple 2D polygon using the Gauss shoelace formula.
- **`math.geometry.triangle_area_3d`** (VERIFIED, `local_free`) — 3D Triangle Surface Area, Perimeter & Unit Normal: Compute 3D triangle area, perimeter, and unit surface normal vector from three [x, y, z] vertices.
- **`math.graph.mst_kruskal`** (VERIFIED, `local_free`) — Kruskal Minimum Spanning Tree Solver: Compute a Minimum Spanning Tree (MST) over an undirected weighted graph using Union-Find and Kruskal's algorithm.
- **`math.linalg.cholesky_spd_check`** (VERIFIED, `local_free`) — Cholesky Symmetric Positive-Definite & Log-Det Analyzer: Test matrix symmetry and attempt Cholesky decomposition L @ L.T via NumPy, returning log-determinant when SPD.
- **`math.linalg.svd_condition_rank`** (VERIFIED, `local_free`) — Matrix SVD Singular Values, Rank & Condition Number: Compute full Singular Value Decomposition spectrum, numerical rank, 2-norm condition number, and Frobenius norm.
- **`math.linear_algebra.matrix_solve_eigen`** (VERIFIED, `local_free`) — NumPy Linear System & Eigenvalue Solver: Compute determinant, eigenvalues, and solve linear system Ax = b for a square numeric matrix A using NumPy.
- **`math.linear_algebra.power_iteration_eigen`** (VERIFIED, `local_free`) — Power Iteration Dominant Eigenpair & Rayleigh Quotient Solver: Compute dominant eigenvalue and unit eigenvector of a real square matrix via iterative Power Method with NumPy.
- **`math.number_theory.modular_inverse_gcd`** (VERIFIED, `local_free`) — Extended Euclidean GCD & Modular Multiplicative Inverse: Compute gcd(a, m), Bezout coefficients, and exact modular multiplicative inverse a^(-1) mod m when coprime.
- **`math.numerical.ode_rk4_linear`** (VERIFIED, `local_free`) — Runge-Kutta 4th-Order Linear ODE Solver: Solve first-order linear ODE dy/dt = a*y + b*t + c from t0 to t1 using classical 4th-order Runge-Kutta (RK4).
- **`math.numerical.polynomial_roots`** (VERIFIED, `local_free`) — NumPy Polynomial Real & Complex Root Finder: Compute all roots (real parts and imaginary parts) of a univariate polynomial given descending coefficients via NumPy.
- **`math.numerical.scipy_quad_integrate`** (VERIFIED, `local_free`) — SciPy Adaptive Gauss-Kronrod Numerical Integrator: Numerically integrate a mathematical expression over [lower, upper] using SciPy QUADPACK without eval().
- **`math.numerical.simpson_tabular_integrate`** (VERIFIED, `local_free`) — Tabular Data Simpson & Trapezoidal Integrator: Integrate experimental (x, y) sample arrays using SciPy Simpson and Trapezoidal quadrature rules.
- **`math.numerical.trapezoidal_cumul_integral`** (VERIFIED, `local_free`) — Composite Trapezoidal Cumulative Definite Integrator: Compute running cumulative definite integral sequence and total integral area over (x, y) samples via SciPy.
- **`math.numerical_geometry.barycentric_triangle_coords`** (VERIFIED, `local_free`) — 2D Triangle Barycentric Coordinates & Interior Point Test: Compute signed area and exact barycentric coordinates (u, v, w) for point P wrt triangle (A, B, C).
- **`math.numerical_geometry.circle_circle_intersect_2d`** (VERIFIED, `local_free`) — Exact 2D Two-Circle Intersection Points Solver: Compute 0, 1 (tangent), or 2 Euclidean intersection points between two 2D circles (x1,y1,r1) and (x2,y2,r2).
- **`math.numerical_geometry.convex_polygon_area_centroid`** (VERIFIED, `local_free`) — Simple 2D Polygon Signed Shoelace Area & Geometric Centroid: Compute signed Shoelace area, vertex winding direction (CCW/CW), and centroid (Cx, Cy) for a 2D simple polygon.
- **`math.numerical_geometry.dot_cross_angle_3d`** (VERIFIED, `local_free`) — 3D Vector Dot Product, Cross Product & Angle Calculator: Compute exact 3D dot product, cross product vector, vector norms, and interior angle in degrees.
- **`math.numerical_geometry.haversine_great_circle_km`** (VERIFIED, `local_free`) — WGS84 Spherical Haversine Great-Circle Distance & Bearing: Calculate great-circle distance (km, miles, nmi) and initial azimuth bearing between two lat/lon decimal degree points.
- **`math.numerical_geometry.line_intersection_2d`** (VERIFIED, `local_free`) — Exact 2D Segment/Line Intersection & Parallelism Solver: Solve the 2D intersection point between lines (p1->p2) and (p3->p4) and report segment containment.
- **`math.numerical_geometry.point_segment_distance_2d`** (VERIFIED, `local_free`) — 2D Point-to-Finite-Segment Distance & Orthogonal Projection: Compute closest point on segment [A, B] to query point P and exact Euclidean distance cleanly.
- **`math.optimization.scipy_curve_fit`** (VERIFIED, `local_free`) — SciPy Nonlinear Least-Squares Exponential Curve Fit: Fit y = a * exp(b * x) + c to observed (x, y) coordinates via SciPy Levenberg-Marquardt nonlinear least squares.
- **`math.probability.binomial_normal`** (VERIFIED, `local_free`) — Binomial & Normal Distribution Evaluator: Compute exact Binomial PMF/CDF (for k successes in n trials) and Normal PDF/CDF via math.erf.
- **`math.probability.markov_steady_state`** (VERIFIED, `local_free`) — Finite Markov Chain Stationary Distribution Solver: Compute stationary distribution pi satisfying pi @ P = pi for a row-stochastic Markov transition matrix via NumPy.
- **`math.probability.poisson_tail_probs`** (VERIFIED, `local_free`) — Exact Poisson Distribution PMF, CDF & Upper Tail Calculator: Compute exact Poisson probability P(X=k), cumulative P(X<=k), and exceedance P(X>k) for event rate lambda.
- **`math.signal.fft_dominant_freq`** (VERIFIED, `local_free`) — Real FFT Dominant Frequency Analyzer: Compute real Fast Fourier Transform spectrum of a time-domain signal and return top dominant frequencies.
- **`math.signal.scipy_butter_lowpass`** (VERIFIED, `local_free`) — SciPy Zero-Phase Butterworth Low-Pass Filter: Design and apply a zero-phase digital Butterworth low-pass filter (filtfilt) to smooth high-frequency signal noise.
- **`math.signal.signal_to_noise_db`** (VERIFIED, `local_free`) — Signal-to-Noise Ratio (SNR dB) & RMSE Calculator: Compute Signal-to-Noise Ratio in dB and RMSE between clean reference waveform and noisy measured samples.
- **`math.stats.bayes_ab_posterior`** (VERIFIED, `local_free`) — Bayesian Beta-Binomial A/B Test Credible Interval: Compute exact conjugate Beta posterior means, 95% credible intervals, and chance Variant B outperforms A.
- **`math.symbolic.calculus_diff_int`** (VERIFIED, `local_free`) — SymPy Symbolic Derivative & Integral: Compute exact symbolic derivative or indefinite/definite integral of a mathematical expression via SymPy.
- **`math.symbolic.matrix_determinant_trace_inv`** (VERIFIED, `local_free`) — Exact Square Matrix Determinant, Trace & Inverse Solver: Compute exact trace, determinant, and inverse matrix (when invertible) via NumPy linear algebra.
- **`math.symbolic.solve_equation`** (VERIFIED, `local_free`) — SymPy Symbolic Equation Solver: Solve a symbolic algebraic equation (expr = 0) for a given variable using SymPy.
- **`math.symbolic.sympy_matrix_rref`** (VERIFIED, `local_free`) — SymPy Exact Matrix RREF & Rank Solver: Compute exact Reduced Row Echelon Form (RREF), pivot columns, and matrix rank using SymPy rational arithmetic.
- **`math.symbolic.sympy_taylor_series`** (VERIFIED, `local_free`) — SymPy Symbolic Taylor Series Expander: Compute exact symbolic Taylor polynomial expansion of an expression around x0 up to degree N via SymPy.
- **`math.symbolic_calculus.combinatorics_ncr_npr`** (VERIFIED, `local_free`) — Exact Integer Combinatorial nCr Binomial & nPr Permutations: Compute exact integer C(n, k) combinations and P(n, k) permutations via Python math.comb/perm without overflow.
- **`math.symbolic_calculus.continued_fraction_rational_approx`** (VERIFIED, `local_free`) — Stern-Brocot / Fraction Best Rational Approximant: Find exact lowest-terms best rational fraction p/q <= max_denominator approximating any real float.
- **`math.symbolic_calculus.euler_totient_phi`** (VERIFIED, `local_free`) — Euler's Totient Function phi(n) & Prime Factorization: Compute exact prime factor decomposition and Euler's totient phi(n) cleanly for positive integers.
- **`math.symbolic_calculus.fibonacci_lucas_matrix_exp`** (VERIFIED, `local_free`) — Fast O(log n) Matrix Exponentiation Fibonacci & Lucas Solver: Compute exact arbitrary-precision n-th Fibonacci F(n) and Lucas L(n) numbers via fast doubling recursion.
- **`math.symbolic_calculus.polynomial_horner_eval`** (VERIFIED, `local_free`) — Horner Polynomial Evaluator & Symbolic First Derivative: Evaluate polynomial P(x) and its exact derivative P'(x) using numerically stable Horner's method (descending coefficients).
- **`math.symbolic_calculus.prime_sieve_eratosthenes`** (VERIFIED, `local_free`) — Bounded Sieve of Eratosthenes & Prime Counting Summary: Compute all prime numbers <= N up to 100,000 via Sieve of Eratosthenes with prime gap summary.
- **`math.symbolic_calculus.quadratic_cubic_real_roots`** (VERIFIED, `local_free`) — Closed-Form Quadratic Discriminant & Real Roots Solver: Solve exact quadratic ax^2 + bx + c = 0 real roots and discriminant state without approximation.
- **`math.symbolic_calculus.simpson_adaptive_integral_est`** (VERIFIED, `local_free`) — Uniform Grid Composite Simpson 1/3 vs Trapezoidal Quadrature: Compute Composite Simpson 1/3 definite integral over odd-count samples and report Trapezoidal error gap.
- **`math.units.dimensional_convert`** (VERIFIED, `local_free`) — Engineering & SI Unit Converter: Convert values across SI and Imperial units for length, mass, temperature, energy, and pressure.
