import Wse.StatutoryCap

namespace Wse.FrozenCap
open Wse.StatutoryCap

def ceilingAtLeastEachLeg : Prop :=
  ∀ turnover, fixedHundredths ≤ capHundredths turnover ∧
    variableHundredths turnover ≤ capHundredths turnover

def ceilingNeedsAllModeledInputs : Prop :=
  ∀ (request : Request) (amount : Nat),
    evaluate request = .conditionalCeiling amount → issues request = []

def knownNonQualificationProducesNoCeiling : Prop :=
  ∀ request : Request,
    request.qualifyingInfringement = .no → evaluate request = .notApplicable

end Wse.FrozenCap
