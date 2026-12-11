import Wse.Semantics

namespace Wse.Frozen

def positiveRequiresSatisfiedExpression : Prop :=
  ∀ (query : Query) (facts : Facts) (rule : Rule),
    (evaluateRule query facts rule).evaluation = .satisfied →
    evaluateExpr facts rule.requires = .yes

def missingRequiredEvidenceCannotSatisfy : Prop :=
  ∀ (query : Query) (facts : Facts) (rule : Rule),
    evaluateExpr facts rule.requires = .unknown →
    (evaluateRule query facts rule).evaluation ≠ .satisfied

def satisfiedIsWithinScopeAndDate : Prop :=
  ∀ (query : Query) (facts : Facts) (rule : Rule),
    (evaluateRule query facts rule).evaluation = .satisfied →
    rule.profiles.contains query.profile = true ∧ rule.actionWithin query.actionDate = true

def materialGapPreventsReadiness : Prop :=
  ∀ (findings : List Finding) (gap : String) (otherGaps : List String),
    aggregate findings (gap :: otherGaps) ≠ .ready

def eligibilityRequiresReadiness : Prop :=
  ∀ (option : EvaluatedAlternative) (alternatives : List EvaluatedAlternative),
    option ∈ eligible alternatives → option.status = .ready

def witnessIsEligible : Prop :=
  ∀ (query : Query) (rules : List Rule) (keys : List String) (values : Valuation),
    compatibilityWitness query rules keys = some values →
    (assessAlternative query rules [] "compatibility" (valuationFacts values)).status = .ready

def noWitnessInEnumeratedDomain : Prop :=
  ∀ (query : Query) (rules : List Rule) (keys : List String),
    compatibilityWitness query rules keys = none →
    ∀ values ∈ valuations keys,
      (assessAlternative query rules [] "compatibility" (valuationFacts values)).status ≠ .ready

def syntheticQuery : Query :=
  { profile := "synthetic", actionDate := "2030-01-01", knowledgeDate := "2030-01-01" }

def syntheticRequireP : Rule := {
  id := "synthetic-require-p"
  interpretationId := "synthetic-assumption"
  profiles := ["synthetic"]
  domains := ["synthetic"]
  applies := .constant true
  requires := .fact "p"
  effect := .block
}

def syntheticForbidP : Rule := {
  syntheticRequireP with
  id := "synthetic-forbid-p"
  requires := .not (.fact "p")
}

def syntheticCompatibleWitness : Prop :=
  compatibilityWitness syntheticQuery [syntheticRequireP] ["p"] = some [("p", true)]

def syntheticBinaryIncompatibility : Prop :=
  compatibilityWitness syntheticQuery [syntheticRequireP, syntheticForbidP] ["p"] = none

end Wse.Frozen
