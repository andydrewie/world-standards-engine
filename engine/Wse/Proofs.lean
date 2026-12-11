import Wse.Targets

namespace Wse.Proofs

theorem positiveRequiresSatisfiedExpression : Frozen.positiveRequiresSatisfiedExpression := by
  intro query facts rule satisfied

  unfold evaluateRule at satisfied
  split at satisfied
  · contradiction
  · split at satisfied
    · contradiction
    · split at satisfied
      · contradiction
      · contradiction
      · contradiction
      · split at satisfied
        · contradiction
        · split at satisfied
          · contradiction
          · contradiction
          · assumption
          · split at satisfied <;> contradiction

theorem missingRequiredEvidenceCannotSatisfy : Frozen.missingRequiredEvidenceCannotSatisfy := by
  intro query facts rule missing satisfied
  have positive := positiveRequiresSatisfiedExpression query facts rule satisfied
  rw [missing] at positive
  contradiction

theorem satisfiedIsWithinScopeAndDate : Frozen.satisfiedIsWithinScopeAndDate := by
  intro query facts rule satisfied

  by_cases profile : query.profile ∈ rule.profiles
  · by_cases date : rule.actionWithin query.actionDate = true
    · exact ⟨List.contains_iff_mem.mpr profile, date⟩
    · simp [evaluateRule, profile, date] at satisfied
  · simp [evaluateRule, profile] at satisfied

theorem materialGapPreventsReadiness : Frozen.materialGapPreventsReadiness := by
  intro findings gap otherGaps
  simp [aggregate]
  split <;> decide


private theorem readyOfBEq (status : Status) (equalReady : (status == .ready) = true) :
    status = .ready := by
  cases status <;> first | rfl | contradiction

theorem eligibilityRequiresReadiness : Frozen.eligibilityRequiresReadiness := by
  intro option alternatives member
  exact readyOfBEq option.status (List.mem_filter.mp member).2

theorem witnessIsEligible : Frozen.witnessIsEligible := by
  intro query rules keys values witness
  let allowed := fun v =>
    (assessAlternative query rules [] "compatibility" (valuationFacts v)).status == .ready
  have passed := List.find?_some (p := allowed) witness
  exact readyOfBEq _ passed

theorem noWitnessInEnumeratedDomain : Frozen.noWitnessInEnumeratedDomain := by
  intro query rules keys noWitness values enumerated ready
  have failed := List.find?_eq_none.mp noWitness values enumerated
  exact failed (by rw [ready]; decide)

theorem syntheticCompatibleWitness : Frozen.syntheticCompatibleWitness := by
  unfold Frozen.syntheticCompatibleWitness
  decide

theorem syntheticBinaryIncompatibility : Frozen.syntheticBinaryIncompatibility := by
  unfold Frozen.syntheticBinaryIncompatibility
  decide

end Wse.Proofs
