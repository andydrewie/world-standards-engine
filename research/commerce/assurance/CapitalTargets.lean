import CapitalModel

namespace Wse.CapitalTargets
open Capital Observation

/-- An absent joint maximum is equivalent to a pre-existing deficit. -/
def deficitExactly : Prop :=
  ∀ c : Limits, maximum c = none ↔ c.cash < 0 ∨ c.gross < 0

/-- Zero is included in the search for a feasible split. -/
def infeasibleExactly : Prop :=
  ∀ c : Limits, maximum c = none ↔ ∀ x y : Nat, ¬ Fits c x y

/-- Characterize the entire feasible region, including impossible original splits. -/
def requestExactly : Prop :=
  ∀ (c : Limits) (x y : Nat), Fits c x y ↔
    ∃ m, maximum c = some m ∧ x ≤ c.first ∧ y ≤ c.second ∧ x + y ≤ m

/-- Every total through the computed maximum has a concrete witness, and none above it fits. -/
def constructiveMaximum : Prop :=
  ∀ (c : Limits) (m : Nat), maximum c = some m →
    (∀ t : Nat, t ≤ m → Fits c (splitAt c t).1 (splitAt c t).2 ∧
      (splitAt c t).1 + (splitAt c t).2 = t) ∧
    (∀ x y : Nat, Fits c x y → x + y ≤ m)

/-- Add a single cap to otherwise independent lines, preserving infeasibility. -/
def sharedRecovery : Prop :=
  ∀ (c : Limits) (p : Nat),
    maximum { c with pool := some p } =
      (maximum { c with pool := none }).map (fun t => min t p)

/-- With a fixed warehouse draw, feasibility is exactly an initial segment when nonempty. -/
def residualExactly : Prop :=
  ∀ (c : Limits) (x y : Nat), Fits c x y ↔
    ∃ m, otherAfterWarehouse c x = some m ∧ y ≤ m

/-- No production capacity result exactly when the fixed warehouse draw is infeasible. -/
def residualAbsent : Prop :=
  ∀ (c : Limits) (x : Nat), otherAfterWarehouse c x = none ↔
    ∀ y : Nat, ¬ Fits c x y

/-- In particular, the maximum itself is attainable with this same first draw. -/
def residualMaximum : Prop :=
  ∀ (c : Limits) (x m : Nat), otherAfterWarehouse c x = some m ↔
    Fits c x m ∧ ∀ y : Nat, Fits c x y → y ≤ m

/-- An increase in the first draw costs between zero and that many cents of second-line room. -/
def substitutionBound : Prop :=
  ∀ (c : Limits) (x x' y y' : Nat), x ≤ x' →
    otherAfterWarehouse c x = some y → otherAfterWarehouse c x' = some y' →
    y' ≤ y ∧ y ≤ y' + (x' - x)

/-- Any deterministic binary classifier makes exactly one error per indistinguishable,
    oppositely labeled pair, over every finite collection, including repeated pairs. -/
def pairedErrors : Prop :=
  ∀ {World View : Type} (project : World → List View) (adverse : World → Bool)
    (classify : List View → Bool) (pairs : List (World × World)),
    (∀ p ∈ pairs, project p.1 = project p.2 ∧ adverse p.1 ≠ adverse p.2) →
    errors project adverse classify pairs = pairs.length

/-- Allowing a request for evidence still leaves the smaller of two stated costs
    unavoidable on the pair, even with access to the entire admitted history. -/
def triageFloor : Prop :=
  ∀ {World View : Type} (project : World → List View) (adverse : World → Bool)
    (route : List View → Handoff) (good bad : World) (interruption miss : Nat),
    project good = project bad → adverse good = false → adverse bad = true →
    min interruption miss ≤
      penalty interruption miss (adverse good) (route (project good)) +
      penalty interruption miss (adverse bad) (route (project bad))

end Wse.CapitalTargets
