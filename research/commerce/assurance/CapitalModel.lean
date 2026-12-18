/- Exact, fully reviewed facility arithmetic from research/commerce/record/facility.md.
   This model has no parser, authority or execution path. Amounts are cents. -/
namespace Wse.Capital

/-- Only full information is represented. 'none' denotes confirmed separate proceeds.
    A jointly available pool is already net of priority claims and the haircut. -/
structure Limits where
  cash : Int
  gross : Int
  first : Nat
  second : Nat
  pool : Option Nat

/-- Independent specification of what a feasible split must respect. -/
def Fits (c : Limits) (x y : Nat) : Prop :=
  x ≤ c.first ∧ y ≤ c.second ∧
  ((x + y : Nat) : Int) ≤ c.cash ∧ ((x + y : Nat) : Int) ≤ c.gross ∧
  (∀ p, c.pool = some p → x + y ≤ p)

/-- All lower ceilings are applied once to the joint draw. Negative headroom remains signed. -/
def ceiling (c : Limits) : Int :=
  let room := min c.cash c.gross
  let joint := match c.pool with
    | none => room
    | some p => min room (p : Int)
  min joint ((c.first + c.second : Nat) : Int)

/-- A pre-existing deficit makes even zero infeasible. -/
def maximum (c : Limits) : Option Nat :=
  if 0 ≤ ceiling c then some (ceiling c).toNat else none

/-- Largest production draw with the warehouse amount held fixed. -/
def otherAfterWarehouse (c : Limits) (x : Nat) : Option Nat :=
  match maximum c with
  | none => none
  | some m => if x ≤ min m c.first then some (min c.second (m - x)) else none

/-- Allocate a proposed total to the first line up to its limit, then to the second. -/
def splitAt (c : Limits) (t : Nat) : Nat × Nat :=
  (min t c.first, t - min t c.first)

end Wse.Capital

namespace Wse.Observation

/-- A bit is the proposed classification of the hidden adverse condition. -/
def wrong (guess actual : Bool) : Nat :=
  if guess = actual then 0 else 1

/-- Histories comprise exclusively the admitted observations through one decision deadline.
    The classifier receives neither the world identity nor its hidden label. -/
def errors {World View : Type} (project : World → List View) (adverse : World → Bool)
    (classify : List View → Bool) (pairs : List (World × World)) : Nat :=
  pairs.foldr (fun p total =>
    wrong (classify (project p.1)) (adverse p.1) +
    wrong (classify (project p.2)) (adverse p.2) + total) 0

/-- This triage concerns advice. A referral goes to a person for review. -/
inductive Handoff where
  | hold | seek | refer

/-- Illustrative loss at a deadline. Holding or seeking interrupts a legitimate file.
    Referring an adverse file counts as a miss. No successful remedy is assumed.
    The zero penalty for an unresolved adverse file does not credit a detection. -/
def penalty (interruption miss : Nat) : Bool → Handoff → Nat
  | false, .refer => 0
  | false, _ => interruption
  | true, .refer => miss
  | true, _ => 0

end Wse.Observation
