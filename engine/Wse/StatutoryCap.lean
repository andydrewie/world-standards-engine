import Wse.Semantics

namespace Wse.StatutoryCap

structure Request where
  qualifyingInfringement : Truth
  undertakingScope : Truth
  precedingFinancialYear : Truth
  aggregationResolved : Truth
  turnoverCurrency : Option String
  turnoverMinorUnits : Option Nat

inductive Outcome where
  | notApplicable
  | unresolved (reasons : List String)
  | conditionalCeiling (hundredthsOfEuroCent : Nat)
  deriving Repr, DecidableEq

def evidenceIssue (field : String) : Truth → Option String
  | .yes => none
  | .no => some (field ++ "-not-established")
  | .unknown => some (field ++ "-missing")
  | .conflict => some (field ++ "-conflicting")

def issues (request : Request) : List String :=
  [evidenceIssue "qualifying-infringement" request.qualifyingInfringement,
   evidenceIssue "undertaking-scope" request.undertakingScope,
   evidenceIssue "preceding-financial-year" request.precedingFinancialYear,
   evidenceIssue "aggregation-basis" request.aggregationResolved,
   if request.turnoverCurrency == some "EUR" then none
   else some "eur-turnover-basis-required",
   if request.turnoverMinorUnits.isSome then none else some "turnover-missing"].filterMap id

-- €20 million expressed in hundredths of euro cents.
def fixedHundredths : Nat := 200000000000

-- Four hundredths of each euro cent of reported turnover.
def variableHundredths (turnoverMinorUnits : Nat) : Nat := 4 * turnoverMinorUnits

def capHundredths (turnoverMinorUnits : Nat) : Nat :=
  max fixedHundredths (variableHundredths turnoverMinorUnits)

def evaluate (request : Request) : Outcome :=
  if request.qualifyingInfringement = .no then .notApplicable
  else match request.turnoverMinorUnits with
    | none => .unresolved (issues request)
    | some turnover =>
      if issues request = [] then .conditionalCeiling (capHundredths turnover)
      else .unresolved (issues request)

end Wse.StatutoryCap
