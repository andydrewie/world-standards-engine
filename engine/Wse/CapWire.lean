import Wse.StatutoryCap
import Wse.Wire

namespace Wse.CapWire
open Lean

private def interpretation := "wse.int.eu.gdpr.article83.cap"

def readTurnover (value : Json) : Except String (Option Nat) :=
  match value with
  | .null => pure none
  | .str text =>
    match text.toNat? with
    | some amount =>
      if toString amount == text then pure (some amount)
      else throw "turnoverMinorUnits must be a canonical decimal integer string or null"
    | none => throw "turnoverMinorUnits must be a nonnegative decimal integer string or null"
  | _ => throw "turnoverMinorUnits must be a canonical decimal integer string or null"

def readCurrency (value : Json) : Except String (Option String) :=
  match value with
  | .null => pure none
  | .str text =>
    if Wire.validCurrency text then pure (some text)
    else throw "turnoverCurrency must be a currency code or null"
  | _ => throw "turnoverCurrency must be a currency code or null"

def exactAmount (hundredths : Nat) : Json :=
  let gcd := Nat.gcd hundredths 100
  Json.mkObj [
    ("currency", .str "EUR"),
    ("unit", .str "euro-cent"),
    ("numeratorMinorUnits", .str (toString (hundredths / gcd))),
    ("denominator", .str (toString (100 / gcd)))]

def run (object : Json) : Except String Json := do
  if (← Wire.textField object "schemaVersion") != "1.0.0" then
    throw "unsupported GDPR cap schemaVersion"
  let id ← Wire.textField object "id"
  let interpretationId ← Wire.textField object "interpretationId"
  if interpretationId != interpretation then throw "unsupported GDPR cap interpretationId"
  let truthField := fun key => Wire.textField object key >>= Wire.parseTruth
  let qualifyingInfringement ← truthField "qualifyingInfringement"
  let undertakingScope ← truthField "undertakingScope"
  let precedingFinancialYear ← truthField "precedingFinancialYear"
  let aggregationResolved ← truthField "aggregationResolved"
  let turnoverCurrency ← readCurrency (← object.getObjVal? "turnoverCurrency")
  let turnoverMinorUnits ← readTurnover (← object.getObjVal? "turnoverMinorUnits")
  let request : StatutoryCap.Request := {
    qualifyingInfringement, undertakingScope, precedingFinancialYear, aggregationResolved,
    turnoverCurrency, turnoverMinorUnits
  }
  let (status, reasons, amount) := match StatutoryCap.evaluate request with
    | .notApplicable =>
      ("not-applicable", ["qualifying-article-83-5-infringement-not-in-scope"], Json.null)
    | .unresolved issues => ("unresolved", issues, Json.null)
    | .conditionalCeiling hundredths => ("conditional-ceiling", [], exactAmount hundredths)
  pure (Json.mkObj [
    ("schemaVersion", .str "1.0.0"),
    ("evaluatorVersion", .str "1.0.0"),
    ("id", .str id),
    ("category", .str "statutory-cap"),
    ("status", .str status),
    ("reasonCodes", toJson reasons),
    ("amount", amount),
    ("sourceId", .str "wse.src.eu.reg.2016.679"),
    ("sourceVersion", .str "1.0.0"),
    ("provision", .str "Article 83(5)"),
    ("interpretationId", .str interpretation),
    ("interpretationVersion", .str "1.0.0"),
    ("formula", .str "max(20000000 EUR, 4/100 × total worldwide annual turnover of the relevant undertaking in the preceding financial year)"),
    ("scope", .str "Conditional single-cap calculation for an ordinary undertaking with supplied applicability, turnover, and aggregation determinations."),
    ("facts", object),
    ("semanticDeclarations", toJson [
      "Wse.CapProofs.ceilingAtLeastEachLeg",
      "Wse.CapProofs.ceilingNeedsAllModeledInputs",
      "Wse.CapProofs.knownNonQualificationProducesNoCeiling"])])

end Wse.CapWire
