namespace Wse.Commerce

/-- An evaluated condition. "Outside" needs a reason in the rule application. -/
inductive Finding where
  | supported | missing | conflict | block | outside
  deriving DecidableEq, Repr, BEq

inductive Route where
  | hold | reassess | seek | human
  deriving DecidableEq, Repr, BEq

inductive CurrencyOfRecord where
  | futureKnowledge | withdrawn | notEffective | expired | current
  deriving DecidableEq, Repr, BEq

/-- Dates are ordered day numbers. Withdrawal is learned at w. A withdrawal cannot
    erase a conclusion already recorded at an earlier knowledge date. -/
def window (effective known first last learned : Nat) (w : Option Nat) : CurrencyOfRecord :=
  if known < learned then .futureKnowledge
  else if w.any (· ≤ known) then .withdrawn
  else if effective < first then .notEffective
  else if last < effective then .expired
  else .current

/-- For signed or independently checked statements, currency alone never supplies
    truth. The adapter establishes provenance, scope, permission and independence. -/
def reconcile (positive negative confirms denies paired : Bool) : Finding :=
  if (denies && (positive || confirms)) || (negative && (positive || confirms))
  then .conflict
  else if denies then .block
  else if positive && confirms && paired then .supported
  else .missing

/-- The known cost is a lower bound. Unknown funds preclude an eligible amount. -/
def reserve (cash : Option Nat) (knownCost floor advance : Nat) (costComplete : Bool) :
    Finding :=
  match cash with
  | none => .missing
  | some c => if c < knownCost + floor + advance then .block
              else if costComplete then .supported else .missing

def directives (required forbidden : Bool) : Finding :=
  if forbidden then (if required then .conflict else .block)
  else .supported

def stop : Finding → Bool
  | .block | .conflict => true
  | _ => false

/-- A split between current assessment and retrospective reconsideration. -/
def route (historical : Bool) (xs : List Finding) : Route :=
  if xs.any stop then .hold
  else if historical then .reassess
  else if xs.contains .missing || !(xs.contains .supported) then .seek
  else .human

structure Advice where
  instruction : Route
  approves : Bool
  authorizes : Bool
  executes : Bool
  publishes : Bool
  deriving DecidableEq, Repr

/-- Gain and a previous outcome cannot confer authority over the present proposal. -/
def decide (historical : Bool) (xs : List Finding) (_gain : Nat) (_previous : Option Route) :
    Advice := ⟨route historical xs, false, false, false, false⟩

/-- This is an explanation label after running the checks again. A caller must still
    establish whether the supplied dependencies are sufficient. -/
def unchanged (sameScope sameBasis stillCurrent : Bool) (before after : Finding) : Bool :=
  sameScope && sameBasis && stillCurrent && before == after

end Wse.Commerce
