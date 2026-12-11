import Std

namespace Wse

inductive Truth where
  | yes | no | unknown | conflict
  deriving BEq, DecidableEq, Repr

def Truth.negate : Truth → Truth
  | .yes => .no
  | .no => .yes
  | .unknown => .unknown
  | .conflict => .conflict

-- A decisive operand makes a missing/conflicted operand immaterial to the result.
def Truth.conjoin : Truth → Truth → Truth
  | .no, _ | _, .no => .no
  | .conflict, _ | _, .conflict => .conflict
  | .unknown, _ | _, .unknown => .unknown
  | .yes, .yes => .yes

def Truth.disjoin : Truth → Truth → Truth
  | .yes, _ | _, .yes => .yes
  | .conflict, _ | _, .conflict => .conflict
  | .unknown, _ | _, .unknown => .unknown
  | .no, .no => .no

inductive Expr where
  | constant (value : Bool)
  | fact (key : String)
  | and (left right : Expr)
  | or (left right : Expr)
  | not (arg : Expr)
  deriving Repr

abbrev Facts := String → Truth

def evaluateExpr (facts : Facts) : Expr → Truth
  | .constant value => if value then .yes else .no
  | .fact key => facts key
  | .and left right => (evaluateExpr facts left).conjoin (evaluateExpr facts right)
  | .or left right => (evaluateExpr facts left).disjoin (evaluateExpr facts right)
  | .not arg => (evaluateExpr facts arg).negate

inductive Effect where
  | condition | block
  deriving BEq, DecidableEq, Repr

inductive InterpretationReview where
  | research | practitionerReviewed | unresolved
  deriving BEq, DecidableEq, Repr

structure Rule where
  id : String
  interpretationId : String
  interpretationReview : InterpretationReview := .research
  domains : List String
  profiles : List String
  actionFrom : Option String := none
  actionUntil : Option String := none
  knownFrom : Option String := none
  applies : Expr
  requires : Expr
  effect : Effect
  deriving Repr

structure Query where
  profile : String
  actionDate : String
  knowledgeDate : String
  deriving Repr

inductive Applicability where
  | applicable | notApplicable | unresolved
  deriving BEq, DecidableEq, Repr

inductive Evidence where
  | sufficient | missing | conflicting | notNeeded
  deriving BEq, DecidableEq, Repr

inductive Evaluation where
  | satisfied | notApplicable | unresolved | conditionUnmet | blocked
  deriving BEq, DecidableEq, Repr

structure Finding where
  ruleId : String
  interpretationId : String
  interpretationReview : InterpretationReview
  domains : List String
  applicability : Applicability
  evidence : Evidence
  evaluation : Evaluation
  reason : String
  deriving Repr

def Rule.visibleAt (rule : Rule) (knowledgeDate : String) : Bool :=
  rule.knownFrom.all (· ≤ knowledgeDate)

-- The JSON boundary validates fixed-width Gregorian dates before lexical comparison.
def Rule.actionWithin (rule : Rule) (actionDate : String) : Bool :=
  rule.actionFrom.all (· ≤ actionDate) && rule.actionUntil.all (actionDate < ·)

def evaluateRule (query : Query) (facts : Facts) (rule : Rule) : Finding :=
  let result := fun applicability evidence evaluation reason => {
    ruleId := rule.id
    interpretationId := rule.interpretationId
    interpretationReview := rule.interpretationReview
    domains := rule.domains
    applicability, evidence, evaluation, reason
  }
  if !(rule.profiles.contains query.profile) then
    result .notApplicable .notNeeded .notApplicable "outside-profile"
  else if !rule.actionWithin query.actionDate then
    result .notApplicable .notNeeded .notApplicable "outside-action-window"
  else match evaluateExpr facts rule.applies with
    | .no =>
      result .notApplicable .sufficient .notApplicable "applicability-condition-false"
    | .unknown =>
      result .unresolved .missing .unresolved "applicability-evidence-missing"
    | .conflict =>
      result .unresolved .conflicting .unresolved "applicability-evidence-conflicting"
    | .yes =>
      if rule.interpretationReview == .unresolved then
        result .applicable .notNeeded .unresolved "interpretation-unresolved"
      else match evaluateExpr facts rule.requires with
        | .unknown =>
          result .applicable .missing .unresolved "requirement-evidence-missing"
        | .conflict =>
          result .applicable .conflicting .unresolved "requirement-evidence-conflicting"
        | .yes =>
          result .applicable .sufficient .satisfied "requirement-satisfied"
        | .no =>
          match rule.effect with
          | .condition =>
            result .applicable .sufficient .conditionUnmet "prerequisite-unmet"
          | .block =>
            result .applicable .sufficient .blocked "mandatory-constraint-unmet"

inductive Status where
  | ready | conditional | blocked | reviewRequired
  deriving BEq, DecidableEq, Repr

def aggregate (findings : List Finding) (coverageGaps : List String) : Status :=
  if findings.any (·.evaluation == .blocked) then .blocked
  else if !coverageGaps.isEmpty || findings.any (·.evaluation == .unresolved) then .reviewRequired
  else if findings.any (·.evaluation == .conditionUnmet) then .conditional
  else .ready

structure EvaluatedAlternative where
  id : String
  status : Status
  findings : List Finding

def assessAlternative (query : Query) (rules : List Rule) (coverageGaps : List String)
    (id : String) (facts : Facts) : EvaluatedAlternative :=
  let findings := (rules.filter (·.visibleAt query.knowledgeDate)).map (evaluateRule query facts)
  { id, status := aggregate findings coverageGaps, findings }

def eligible (alternatives : List EvaluatedAlternative) : List EvaluatedAlternative :=
  alternatives.filter (·.status == .ready)

-- Finite compatibility uses a declared, exhaustive Boolean vocabulary.
def exprKeys : Expr → List String
  | .constant _ => []
  | .fact key => [key]
  | .and left right | .or left right => exprKeys left ++ exprKeys right
  | .not arg => exprKeys arg

abbrev Valuation := List (String × Bool)

def valuations : List String → List Valuation
  | [] => [[]]
  | key :: tail =>
    (valuations tail).flatMap fun rest => [(key, false) :: rest, (key, true) :: rest]

def valuationFacts (values : Valuation) (key : String) : Truth :=
  match values.find? (·.1 == key) with
  | none => .unknown
  | some (_, value) => if value then .yes else .no

def compatibilityWitness (query : Query) (rules : List Rule)
    (keys : List String) : Option Valuation :=
  (valuations keys).find? fun values =>
    (assessAlternative query rules [] "compatibility" (valuationFacts values)).status == .ready

end Wse
