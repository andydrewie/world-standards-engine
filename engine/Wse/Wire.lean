import Lean
import Wse.Semantics

namespace Wse.Wire
open Lean

structure Cost where
  id : String
  category : String
  currency : String
  minorUnits : Option Int
  record : Json

structure Alternative where
  id : String
  label : String
  facts : List (String × Truth)
  costs : List Cost

structure Policy where
  currency : String
  categories : List String

structure ApplicabilityReview where
  ruleId : String
  basis : Expr
  disputed : Bool

structure Input where
  decisionId : String
  query : Query
  coverageGaps : List String
  alternatives : List Alternative
  proposedAlternativeId : String
  rules : List Rule
  applicabilityReviews : List ApplicabilityReview
  policy : Option Policy
  compatibilityKeys : Option (List String)

def textField (object : Json) (key : String) : Except String String := do
  let value ← (← object.getObjVal? key).getStr?
  if value.toList.all Char.isWhitespace then throw s!"{key} must not be empty"
  pure value

def optionalField (object : Json) (key : String) : Except String (Option Json) := do
  let fields ← object.getObj?
  pure (fields.get? key)

def optionalText (object : Json) (key : String) : Except String (Option String) := do
  (← optionalField object key).mapM Json.getStr?

def listField (object : Json) (key : String) : Except String (List Json) := do
  pure (← (← object.getObjVal? key).getArr?).toList

def unique (label : String) (values : List String) : Except String (List String) := do
  if values.any (fun value => value.toList.all Char.isWhitespace) then throw s!"{label} may not contain empty strings"
  if values.eraseDups.length != values.length then throw s!"{label} must be unique"
  pure (values.mergeSort (· ≤ ·))

def textList (object : Json) (key : String) : Except String (List String) := do
  unique key (← (← listField object key).mapM Json.getStr?)

def validateDate (value : String) : Except String String := do
  let [yearText, monthText, dayText] := value.splitOn "-" |
    throw s!"invalid date {value}: use YYYY-MM-DD"
  if yearText.length != 4 || monthText.length != 2 || dayText.length != 2 then
    throw s!"invalid date {value}: use YYYY-MM-DD"
  let some year := yearText.toNat? | throw s!"invalid year in {value}"
  let some month := monthText.toNat? | throw s!"invalid month in {value}"
  let some day := dayText.toNat? | throw s!"invalid day in {value}"
  let leap := year % 4 == 0 && (year % 100 != 0 || year % 400 == 0)
  let days := match month with
    | 1 | 3 | 5 | 7 | 8 | 10 | 12 => 31
    | 4 | 6 | 9 | 11 => 30
    | 2 => if leap then 29 else 28
    | _ => 0
  if year == 0 || day == 0 || day > days then throw s!"invalid Gregorian date {value}"
  pure value

def parseTruth : String → Except String Truth
  | "yes" => pure .yes
  | "no" => pure .no
  | "unknown" => pure .unknown
  | "conflict" => pure .conflict
  | other => throw s!"unsupported fact value: {other}"

def parseReview : Option String → Except String InterpretationReview
  | none | some "research" => pure .research
  | some "practitioner-reviewed" => pure .practitionerReviewed
  | some "unresolved" => pure .unresolved
  | some other => throw s!"unsupported interpretation review state: {other}"

def parseExpr (object : Json) (budget : Nat := 64) : Except String Expr := do
  match budget with
  | 0 => throw "rule expression exceeds depth limit"
  | n + 1 =>
    match ← textField object "op" with
    | "true" => pure (.constant true)
    | "false" => pure (.constant false)
    | "fact" => pure (.fact (← textField object "key"))
    | "not" => pure (.not (← parseExpr (← object.getObjVal? "arg") n))
    | "all" | "any" =>
      let conjunction := (← textField object "op") == "all"
      let args ← listField object "args"
      if args.isEmpty then throw "all/any expressions require at least one argument"
      if args.length > 256 then throw "all/any expressions accept at most 256 arguments"
      let parsed ← args.mapM (parseExpr · n)
      let identity := Expr.constant conjunction
      let operator := if conjunction then Expr.and else Expr.or
      pure (parsed.foldr operator identity)
    | other => throw s!"unsupported expression operator: {other}"

def parseRule (object : Json) : Except String Rule := do
  let id ← textField object "id"
  let interpretationId ← textField object "interpretationId"
  let interpretationReview ← parseReview (← optionalText object "interpretationReview")
  let profiles ← textList object "profiles"
  let domains ← textList object "domains"
  if profiles.isEmpty || domains.isEmpty then
    throw s!"rule {id} requires at least one profile and domain"
  let actionFrom ← (← optionalText object "from").mapM validateDate
  let actionUntil ← (← optionalText object "until").mapM validateDate
  let knownFrom ← (← optionalText object "knownFrom").mapM validateDate
  if let (some startDate, some endDate) := (actionFrom, actionUntil) then
    if startDate >= endDate then throw s!"rule {id} action window must be nonempty"
  let applies ← parseExpr (← object.getObjVal? "applies")
  let requires ← parseExpr (← object.getObjVal? "requires")
  let effect ← match ← textField object "effect" with
    | "condition" => pure Effect.condition
    | "block" => pure Effect.block
    | other => throw s!"unsupported requirement effect: {other}"
  pure { id, interpretationId, interpretationReview, profiles, domains, actionFrom,
         actionUntil, knownFrom, applies, requires, effect }

def parseApplicabilityReview (object : Json) (rule : Rule) :
    Except String (Option ApplicabilityReview) := do
  let topic := (← optionalText object "interpretationReviewScope").getD "requirement"
  if !["requirement", "applicability", "exemption"].contains topic then
    throw s!"rule {rule.id} has invalid interpretation review scope"
  let basis ← (← optionalField object "applicabilityReviewBasis").mapM parseExpr
  if basis.isNone && topic == "requirement" then
    pure none
  else
    pure (some {
      ruleId := rule.id
      basis := basis.getD (.constant true)
      disputed := topic != "requirement" && rule.interpretationReview == .unresolved
    })

def validCurrency (value : String) : Bool :=
  value.length == 3 && value.toList.all Char.isUpper

def parseCost (record : Json) : Except String Cost := do
  let id ← textField record "id"
  let category ← textField record "category"
  let currency ← textField record "currency"
  if !validCurrency currency then throw s!"invalid cost currency: {currency}"
  let amount ← record.getObjVal? "minorUnits"
  let minorUnits ← match amount with
    | .null => pure none
    | number => some <$> number.getInt?
  pure { id, category, currency, minorUnits, record }

def parseAlternative (object : Json) : Except String Alternative := do
  let id ← textField object "id"
  let label ← textField object "label"
  let factObject ← (← object.getObjVal? "facts").getObj?
  let facts ← factObject.toList.mapM fun (key, value) => do
    if key.toList.all Char.isWhitespace then throw "fact key must not be empty"
    pure (key, ← parseTruth (← value.getStr?))
  let costs ← (← listField object "costs").mapM parseCost
  let _ ← unique "cost IDs" (costs.map (·.id))
  pure { id, label, facts, costs := costs.mergeSort (fun a b => a.id ≤ b.id) }

def parsePolicy (object : Json) : Except String Policy := do
  if (← textField object "objective") != "lowest-total-cost" then
    throw "unsupported decision policy objective"
  let currency ← textField object "currency"
  if !validCurrency currency then throw s!"invalid policy currency: {currency}"
  let categories ← textList object "categories"
  if categories.isEmpty then throw "policy requires at least one cost category"
  pure { currency, categories }

def readInput (object : Json) : Except String Input := do
  if (← textField object "schemaVersion") != "1.0.0" then
    throw "unsupported evaluation schemaVersion"
  let decisionId ← textField object "decisionId"
  let profile ← textField object "profile"
  let actionDate ← validateDate (← textField object "actionDate")
  let knowledgeDate ← validateDate (← textField object "knowledgeDate")
  let coverageGaps ← textList object "coverageGaps"
  let alternatives ← (← listField object "alternatives").mapM parseAlternative
  let first :: _ := alternatives | throw "at least one alternative is required"
  let alternativeIds ← unique "alternative IDs" (alternatives.map (·.id))
  let proposedAlternativeId := (← optionalText object "proposedAlternativeId").getD first.id
  if !alternativeIds.contains proposedAlternativeId then
    throw "proposedAlternativeId must identify an available alternative"
  let ruleRecords ← listField object "rules"
  let rules ← ruleRecords.mapM parseRule
  let _ ← unique "rule IDs" (rules.map (·.id))
  let reviewOptions ← (ruleRecords.zip rules).mapM fun (record, rule) =>
    parseApplicabilityReview record rule
  let applicabilityReviews := reviewOptions.filterMap id
  let policy ← (← optionalField object "policy").mapM parsePolicy
  let compatibilityKeys ← (← optionalField object "compatibility").mapM (textList · "factKeys")
  let query := { profile, actionDate, knowledgeDate }
  if let some keys := compatibilityKeys then
    if keys.length > 8 then throw "compatibility search is limited to eight Boolean fact keys"
    for rule in rules do
      if rule.visibleAt query.knowledgeDate && rule.profiles.contains query.profile &&
          rule.actionWithin query.actionDate then
        let basis := applicabilityReviews.find? (·.ruleId == rule.id)
        let used := exprKeys rule.applies ++ exprKeys rule.requires ++
          (basis.map (exprKeys ·.basis)).getD []
        if !used.all keys.contains then
          throw s!"compatibility fact keys omit variables in rule {rule.id}"
  pure { decisionId, query, coverageGaps, proposedAlternativeId, applicabilityReviews, policy, compatibilityKeys,
         alternatives := alternatives.mergeSort (fun a b => a.id ≤ b.id),
         rules := rules.mergeSort (fun a b => a.id ≤ b.id) }

def str (text : String) : Json := .str text

def strings (values : List String) : Json := toJson values

def availabilityLabel : Applicability → String
  | .applicable => "applicable"
  | .notApplicable => "not-applicable"
  | .unresolved => "unresolved"

def evidenceLabel : Evidence → String
  | .sufficient => "sufficient"
  | .missing => "missing"
  | .conflicting => "conflicting"
  | .notNeeded => "not-needed"

def evaluationLabel : Evaluation → String
  | .satisfied => "satisfied"
  | .notApplicable => "not-applicable"
  | .unresolved => "unresolved"
  | .conditionUnmet => "condition-unmet"
  | .blocked => "blocked"

def reviewLabel : InterpretationReview → String
  | .research => "research"
  | .practitionerReviewed => "practitioner-reviewed"
  | .unresolved => "unresolved"

def statusLabel : Status → String
  | .ready => "ready-within-assessed-scope"
  | .conditional => "conditional"
  | .blocked => "blocked-under-assessed-rules"
  | .reviewRequired => "review-required"

def writeFinding (finding : Finding) : Json := Json.mkObj [
  ("ruleId", str finding.ruleId),
  ("interpretationId", str finding.interpretationId),
  ("interpretationReview", str (reviewLabel finding.interpretationReview)),
  ("domains", strings finding.domains),
  ("applicability", str (availabilityLabel finding.applicability)),
  ("evidence", str (evidenceLabel
    (if finding.applicability == .notApplicable then .notNeeded else finding.evidence))),
  ("applicabilityEvidence", str (evidenceLabel
    (if finding.applicability == .applicable then .sufficient else finding.evidence))),
  ("evaluation", str (evaluationLabel finding.evaluation)),
  ("reason", str finding.reason)]

def writeAlternative (alternative : Alternative) (result : EvaluatedAlternative) : Json :=
  Json.mkObj [
    ("id", str result.id),
    ("label", str alternative.label),
    ("status", str (statusLabel result.status)),
    ("findings", toJson (result.findings.map writeFinding)),
    ("costs", toJson (alternative.costs.map (·.record)))]

def comparableCost (policy : Policy) (alternative : Alternative) : Option Int := do
  let selected := alternative.costs.filter (fun cost => policy.categories.contains cost.category)
  if !policy.categories.all (fun category => selected.any (·.category == category)) then
    none
  else if !selected.all (·.currency == policy.currency) then
    none
  else
    let amounts ← selected.mapM (·.minorUnits)
    some (amounts.foldl (· + ·) 0)

def writeRecommendation (input : Input) (assessed : List EvaluatedAlternative) : Json :=
  let eligibleIds := (eligible assessed).map (·.id)
  let alternatives := input.alternatives.filter (eligibleIds.contains ·.id)
  let write := fun status candidate scores => Json.mkObj [
    ("status", str status),
    ("alternatePolicy", match input.policy with
      | none => .null
      | some policy => Json.mkObj [
          ("objective", str "lowest-total-cost"),
          ("currency", str policy.currency),
          ("categories", strings policy.categories)]),
    ("alternativeId", candidate),
    ("eligibleIds", strings eligibleIds),
    ("scores", Json.arr scores)]
  match alternatives, input.policy with
  | [], _ => write "no-eligible-alternative" .null #[]
  | [only], none => write "recommended" (str only.id) #[]
  | _, none => write "policy-required" .null #[]
  | _, some policy =>
    match alternatives.mapM (fun option => (option.id, ·) <$> comparableCost policy option) with
    | none | some [] => write "insufficient-comparable-costs" .null #[]
    | some (costs@((_, firstAmount) :: _)) =>
      let minimum := costs.foldl (fun acc pair => min acc pair.2) firstAmount
      let scores := costs.map (fun (id, amount) => Json.mkObj [
        ("alternativeId", str id), ("minorUnits", toJson amount), ("currency", str policy.currency)])
      match costs.filter (·.2 == minimum) with
      | [(id, _)] => write "recommended" (str id) scores.toArray
      | _ => write "tied" .null scores.toArray

def semanticDeclarations : List String := [
  "Wse.Proofs.positiveRequiresSatisfiedExpression",
  "Wse.Proofs.missingRequiredEvidenceCannotSatisfy",
  "Wse.Proofs.satisfiedIsWithinScopeAndDate",
  "Wse.Proofs.materialGapPreventsReadiness",
  "Wse.Proofs.eligibilityRequiresReadiness"]

def evaluateScopedRule (input : Input) (facts : Facts) (rule : Rule) : Finding :=
  match input.applicabilityReviews.find? (·.ruleId == rule.id) with
  | none => evaluateRule input.query facts rule
  | some review =>
    let result := evaluateRule input.query facts { rule with applies := .and review.basis rule.applies }
    if result.reason == "outside-profile" || result.reason == "outside-action-window" then result
    else match evaluateExpr facts review.basis with
      | .no => { result with reason := "independent-applicability-condition-false" }
      | basis =>
        if review.disputed then
          let evidence := match basis with
            | .unknown => Evidence.missing
            | .conflict => Evidence.conflicting
            | _ => Evidence.notNeeded
          { result with
            applicability := .unresolved
            evidence
            evaluation := .unresolved
            reason := "applicability-interpretation-unresolved" }
        else result

def assessScopedAlternative (input : Input) (id : String) (facts : Facts) : EvaluatedAlternative :=
  if input.applicabilityReviews.isEmpty then
    assessAlternative input.query input.rules input.coverageGaps id facts
  else
    let findings := (input.rules.filter (·.visibleAt input.query.knowledgeDate)).map
      (evaluateScopedRule input facts)
    { id, status := aggregate findings input.coverageGaps, findings }

def writeCompatibility (input : Input) (keys : List String) : Json :=
  let activeRules := input.rules.filter fun rule =>
    rule.visibleAt input.query.knowledgeDate &&
    rule.profiles.contains input.query.profile && rule.actionWithin input.query.actionDate
  let witness :=
    if input.applicabilityReviews.isEmpty then compatibilityWitness input.query input.rules keys
    else (valuations keys).find? fun values =>
      (assessScopedAlternative { input with coverageGaps := [] } "compatibility"
        (valuationFacts values)).status == .ready
  let (status, values) := match witness with
    | some values => ("compatible", Json.mkObj (values.map (fun (key, value) => (key, toJson value))))
    | none =>
      if activeRules.any (·.interpretationReview == .unresolved) then
        ("unresolved-interpretation", Json.null)
      else ("no-eligible-valuation", Json.null)
  Json.mkObj [
    ("status", str status),
    ("factKeys", strings keys),
    ("valuationCount", toJson (2 ^ keys.length : Nat)),
    ("witness", values),
    ("method", str "exhaustive-finite-boolean-search"),
    ("theorems", strings (if input.applicabilityReviews.isEmpty then
      ["Wse.Proofs.witnessIsEligible", "Wse.Proofs.noWitnessInEnumeratedDomain"] else []))]

def run (input : Input) : Json :=
  let coverageGaps := input.coverageGaps
  let assessed := input.alternatives.map fun alternative =>
    let facts := fun key =>
      (alternative.facts.find? (·.1 == key)).map Prod.snd |>.getD .unknown
    assessScopedAlternative input alternative.id facts
  let proposed := assessed.find? (·.id == input.proposedAlternativeId)
  let status := proposed.map (·.status) |>.getD .reviewRequired
  let outsideKnowledge := input.rules.filter (fun rule => !rule.visibleAt input.query.knowledgeDate)
  let compatibility := input.compatibilityKeys.map (writeCompatibility input) |>.getD .null
  Json.mkObj [
    ("schemaVersion", str "1.0.0"),
    ("evaluatorVersion", str "1.0.0"),
    ("decisionId", str input.decisionId),
    ("profile", str input.query.profile),
    ("actionDate", str input.query.actionDate),
    ("knowledgeDate", str input.query.knowledgeDate),
    ("proposedAlternativeId", str input.proposedAlternativeId),
    ("status", str (statusLabel status)),
    ("coverageGaps", strings coverageGaps),
    ("outsideKnowledgeWindow", strings (outsideKnowledge.map (·.id))),
    ("alternatives", toJson (List.zipWith writeAlternative input.alternatives assessed)),
    ("recommendation", writeRecommendation input assessed),
    ("compatibility", compatibility),
    ("semanticDeclarations", strings semanticDeclarations)]

end Wse.Wire
