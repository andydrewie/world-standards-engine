import Wse.Wire

namespace Wse.FrozenChange

-- Cover both paths through the application, with or without applicability reviews.
def eligibleRequiresCompleteAssessment : Prop :=
  ∀ (input : Wire.Input) (id : String) (facts : Facts) (options : List EvaluatedAlternative),
    let option := Wire.assessScopedAlternative input id facts
    option ∈ eligible options →
      input.coverageGaps = [] ∧
      ∀ finding ∈ option.findings,
        finding.evaluation = .satisfied ∨ finding.evaluation = .notApplicable

-- A separately established negative applicability predicate can make evidence irrelevant.
-- Otherwise, a missing or conflicted requirement must survive in the assessment.
def unsettledRequirementExcludesOption : Prop :=
  ∀ (input : Wire.Input) (id : String) (facts : Facts) (rule : Rule)
      (options : List EvaluatedAlternative),
    rule ∈ input.rules →
    rule.visibleAt input.query.knowledgeDate = true →
    rule.profiles.contains input.query.profile = true →
    rule.actionWithin input.query.actionDate = true →
    evaluateExpr facts rule.applies = .yes →
    (∀ review ∈ input.applicabilityReviews, review.ruleId = rule.id →
      evaluateExpr facts review.basis ≠ .no) →
    (evaluateExpr facts rule.requires = .unknown ∨ evaluateExpr facts rule.requires = .conflict) →
    let option := Wire.assessScopedAlternative input id facts
    (∃ finding ∈ option.findings, finding.ruleId = rule.id ∧ finding.evaluation = .unresolved) ∧
      option ∉ eligible options

-- The exact pre-cost filter in Wire.writeRecommendation. No assumption about amounts,
-- currencies, or policy. Uniqueness of input IDs is separately checked at the boundary.
def rankingRequiresReadyId : Prop :=
  ∀ (input : Wire.Input) (assessed : List EvaluatedAlternative) (candidate : Wire.Alternative),
    let eligibleIds := (eligible assessed).map (·.id)
    candidate ∈ input.alternatives.filter (eligibleIds.contains ·.id) →
      ∃ option ∈ assessed, option.id = candidate.id ∧ option.status = .ready

end Wse.FrozenChange
