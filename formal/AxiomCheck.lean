import EdgeIntensity

/-!
# Axiom check

Run `lake env lean AxiomCheck.lean` from the `formal/` folder. For every theorem, Lean
prints the axioms the proof relies on. A clean proof uses only Lean's three standard
axioms (`propext`, `Classical.choice`, `Quot.sound`). If any proof had been skipped with
`sorry`, the axiom `sorryAx` would appear in this list.
-/

open EdgeIntensity

#print axioms variance_no_filter
#print axioms kappa_le_participation
#print axioms annual_variance_formula
#print axioms annual_variance_pos
#print axioms sharpe_sq_eq
#print axioms quality_strictMonoOn
#print axioms bet_count_decomposition
#print axioms plugin_overstatement
#print axioms exact_sq_le_plugin_sq
#print axioms plugin_gap_symmetric
#print axioms kappa_symmetric
#print axioms kappa_symmetric_precision
#print axioms frontier_iff
#print axioms no_skill_kappa
#print axioms betSecond_pos
#print axioms score_strictMonoOn
#print axioms hasDerivAt_kappa_threshold
#print axioms one_half_rule_solution
#print axioms symmetric_threshold_iff
#print axioms symmetric_threshold_bounds
#print axioms upper_threshold_identity
#print axioms upper_threshold_symmetric
#print axioms hasDerivAt_kappa_x
#print axioms hasDerivAt_kappa_y
#print axioms tangency_identity
#print axioms curvature_identity
#print axioms discrete_bathtub
#print axioms kappa_threshold_ge
#print axioms delta_quadratic_form
#print axioms delta_unfiltered
#print axioms paired_test_identity
