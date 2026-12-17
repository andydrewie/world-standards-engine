import Wse.Commerce

namespace Wse.FrozenCommerce
open Commerce

def mandatoryDominates : Prop :=
  ∀ historical xs gain previous,
  (Finding.block ∈ xs ∨ Finding.conflict ∈ xs) →
  (decide historical xs gain previous).instruction = .hold

def humanOnlyWhenComplete : Prop :=
  ∀ historical xs gain previous,
  (decide historical xs gain previous).instruction = .human ↔
    historical = false ∧ Finding.supported ∈ xs ∧ Finding.missing ∉ xs ∧
    Finding.block ∉ xs ∧ Finding.conflict ∉ xs

def adviceNeverExecutes : Prop :=
  ∀ historical xs gain previous,
  let a := decide historical xs gain previous
  a.approves = false ∧ a.authorizes = false ∧ a.executes = false ∧ a.publishes = false

def noInheritedAuthority : Prop :=
  ∀ historical xs g h first second,
  decide historical xs g first = decide historical xs h second

def supportedExactly : Prop :=
  ∀ p n c d independent, reconcile p n c d independent = .supported ↔
    p = true ∧ n = false ∧ c = true ∧ d = false ∧ independent = true

def adverseDisagreement : Prop :=
  ∀ negative confirms paired, reconcile true negative confirms true paired = .conflict

def currentExactly : Prop :=
  ∀ effective known first last learned w,
    window effective known first last learned w = .current ↔
    learned ≤ known ∧ (∀ v, w = some v → known < v) ∧ first ≤ effective ∧ effective ≤ last

def noExpiredPermission : Prop :=
  ∀ effective known first last learned w,
    last < effective → window effective known first last learned w ≠ .current

def noFutureKnowledge : Prop :=
  ∀ effective known first last learned w,
    known < learned → window effective known first last learned w = .futureKnowledge

def reserveExactly : Prop :=
  ∀ c k floor amount complete,
    reserve c k floor amount complete = .supported ↔
      ∃ cash, c = some cash ∧ k + floor + amount ≤ cash ∧ complete = true

def knownBreachSurvivesGaps : Prop :=
  ∀ cash k floor amount complete,
    cash < k + floor + amount → reserve (some cash) k floor amount complete = .block

def reserveMonotonic : Prop :=
  ∀ cash k floor amount extraCost extraAdvance ready later,
    reserve cash k floor amount ready = .block →
    reserve cash (k + extraCost) floor (amount + extraAdvance) later = .block

def conflictingObligations : Prop :=
  ∀ required forbidden, directives required forbidden = .conflict ↔
    required = true ∧ forbidden = true

def changeReopens : Prop :=
  ∀ scope basis current old fresh,
    scope = false ∨ basis = false ∨ current = false ∨ old ≠ fresh →
    unchanged scope basis current old fresh = false

end Wse.FrozenCommerce
