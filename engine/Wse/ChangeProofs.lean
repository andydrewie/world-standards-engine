import Wse.ChangeTargets

namespace Wse.ChangeProofs

private theorem readyOfEligible {option : EvaluatedAlternative}
    {options : List EvaluatedAlternative} (member : option ∈ eligible options) :
    option.status = .ready := by
  have h : (option.status == .ready) = true := (List.mem_filter.mp member).2
  cases status : option.status <;> rw [status] at h <;> first | rfl | contradiction

private theorem aggregateReady (findings : List Finding) (gaps : List String)
    (ready : aggregate findings gaps = .ready) :
    gaps = [] ∧ ∀ f ∈ findings, f.evaluation = .satisfied ∨ f.evaluation = .notApplicable := by
  simp [aggregate] at ready
  split at ready
  · contradiction
  split at ready
  · contradiction
  split at ready
  · contradiction
  rename_i noBlock noReview noCondition
  constructor
  · by_cases gap : gaps = []
    · exact gap
    exact False.elim (noReview (.inl gap))
  · intro f member
    cases kind : f.evaluation
    · exact .inl rfl
    · exact .inr rfl
    · exact False.elim (noReview (.inr ⟨f, member, by rw [kind]; rfl⟩))
    · exact False.elim (noCondition ⟨f, member, by rw [kind]; rfl⟩)
    · exact False.elim (noBlock ⟨f, member, by rw [kind]; rfl⟩)

theorem eligibleRequiresCompleteAssessment :
    FrozenChange.eligibleRequiresCompleteAssessment := by
  intro input id facts options option member
  have ready := readyOfEligible member
  have source : option.status = aggregate option.findings input.coverageGaps := by
    unfold option Wire.assessScopedAlternative
    split <;> rfl
  exact aggregateReady _ _ (source.symm.trans ready)

private theorem unresolvedBase (query : Query) (facts : Facts) (rule : Rule)
    (inProfile : rule.profiles.contains query.profile = true)
    (inWindow : rule.actionWithin query.actionDate = true)
    (applicable : evaluateExpr facts rule.applies ≠ .no)
    (unsettled : evaluateExpr facts rule.requires = .unknown ∨
      evaluateExpr facts rule.requires = .conflict) :
    (evaluateRule query facts rule).ruleId = rule.id ∧
    (evaluateRule query facts rule).evaluation = .unresolved := by
  unfold evaluateRule
  simp only [inProfile, inWindow, Bool.not_true, Bool.false_eq_true, ↓reduceIte]
  split
  · contradiction
  · exact ⟨rfl, rfl⟩
  · exact ⟨rfl, rfl⟩
  · split
    · exact ⟨rfl, rfl⟩
    · rcases unsettled with missing | conflict
      · rw [missing]
        exact ⟨rfl, rfl⟩
      · rw [conflict]
        exact ⟨rfl, rfl⟩

private theorem unresolvedScoped (input : Wire.Input) (facts : Facts) (rule : Rule)
    (inProfile : rule.profiles.contains input.query.profile = true)
    (inWindow : rule.actionWithin input.query.actionDate = true)
    (applies : evaluateExpr facts rule.applies = .yes)
    (basis : ∀ review ∈ input.applicabilityReviews, review.ruleId = rule.id →
      evaluateExpr facts review.basis ≠ .no)
    (unsettled : evaluateExpr facts rule.requires = .unknown ∨
      evaluateExpr facts rule.requires = .conflict) :
    (Wire.evaluateScopedRule input facts rule).ruleId = rule.id ∧
    (Wire.evaluateScopedRule input facts rule).evaluation = .unresolved := by
  unfold Wire.evaluateScopedRule
  split
  · exact unresolvedBase _ _ _ inProfile inWindow (by rw [applies]; decide) unsettled
  · rename_i review found
    have active := basis review (List.mem_of_find?_eq_some found)
      (eq_of_beq (List.find?_some (p := fun r : Wire.ApplicabilityReview => r.ruleId == rule.id) found))
    have combined := unresolvedBase input.query facts
      {rule with applies := .and review.basis rule.applies} inProfile inWindow
      (by
        simp only [evaluateExpr, applies]
        cases h : evaluateExpr facts review.basis <;> first | contradiction | decide)
      unsettled
    dsimp only
    split
    · exact combined
    · split
      · contradiction
      · split
        · exact ⟨combined.1, rfl⟩
        · exact combined

theorem unsettledRequirementExcludesOption :
    FrozenChange.unsettledRequirementExcludesOption := by
  intro input id facts rule options member known inProfile inWindow applies basis unsettled option
  have included : Wire.evaluateScopedRule input facts rule ∈ option.findings := by
    have visible : rule ∈ input.rules.filter (·.visibleAt input.query.knowledgeDate) :=
      List.mem_filter.mpr ⟨member, known⟩
    unfold option Wire.assessScopedAlternative
    split
    · rename_i empty
      have noReviews := List.isEmpty_iff.mp empty
      simp only [assessAlternative, Wire.evaluateScopedRule, noReviews, List.find?_nil]
      exact List.mem_map.mpr ⟨rule, visible, rfl⟩
    · exact List.mem_map.mpr ⟨rule, visible, rfl⟩
  have issue := unresolvedScoped input facts rule inProfile inWindow applies basis unsettled
  constructor
  · exact ⟨_, included, issue⟩
  · intro accepted
    have status := (eligibleRequiresCompleteAssessment input id facts options accepted).2 _ included
    rw [issue.2] at status
    contradiction

theorem rankingRequiresReadyId : FrozenChange.rankingRequiresReadyId := by
  intro input assessed candidate eligibleIds member
  have admitted : candidate.id ∈ eligibleIds :=
    List.contains_iff_mem.mp (List.mem_filter.mp member).2
  obtain ⟨option, allowed, id⟩ := List.mem_map.mp admitted
  exact ⟨option, (List.mem_filter.mp allowed).1, id, readyOfEligible allowed⟩

end Wse.ChangeProofs
