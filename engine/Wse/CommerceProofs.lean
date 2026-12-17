import Wse.CommerceTargets

namespace Wse.CommerceProofs
open Commerce

-- Constructive list reflection keeps the routing proofs independent of any
-- additional axiom, including propositional extensionality.
private theorem eitherTrue (a b : Bool) :
    (a || b) = true ↔ a = true ∨ b = true := by
  cases a <;> cases b <;> decide

private theorem sameFinding (a b : Finding) : (a == b) = true ↔ a = b := by
  cases a <;> cases b <;> decide

private theorem containsFinding (a : Finding) (xs : List Finding) :
    xs.contains a = true ↔ a ∈ xs := by
  induction xs with
  | nil => exact ⟨fun h => (nomatch h), fun h => (nomatch h)⟩
  | cons x xs ih =>
    change (a == x || xs.contains a) = true ↔ _
    constructor
    · intro h
      cases (eitherTrue _ _).mp h with
      | inl head =>
        cases (sameFinding _ _).mp head
        exact .head _
      | inr tail => exact .tail _ (ih.mp tail)
    · intro h
      apply (eitherTrue _ _).mpr
      cases h with
      | head => exact .inl ((sameFinding _ _).mpr rfl)
      | tail _ tail => exact .inr (ih.mpr tail)

private theorem stopPresent (xs : List Finding) :
    xs.any stop = true ↔ Finding.block ∈ xs ∨ Finding.conflict ∈ xs := by
  induction xs with
  | nil =>
    constructor
    · intro h; cases h
    · rintro (h | h) <;> cases h
  | cons x xs ih =>
    have head : stop x = true ↔ x = .block ∨ x = .conflict := by cases x <;> decide
    rw [List.any_cons]
    constructor
    · intro h
      cases (eitherTrue _ _).mp h with
      | inl here =>
        rcases head.mp here with rfl | rfl
        · exact .inl (.head _)
        · exact .inr (.head _)
      | inr rest =>
        exact (ih.mp rest).imp (.tail _) (.tail _)
    · intro h
      apply (eitherTrue _ _).mpr
      cases h with
      | inl block =>
        cases block with
        | head => exact .inl rfl
        | tail _ tail => exact .inr (ih.mpr (.inl tail))
      | inr conflict =>
        cases conflict with
        | head => exact .inl rfl
        | tail _ tail => exact .inr (ih.mpr (.inr tail))

theorem mandatoryDominates : FrozenCommerce.mandatoryDominates := by
  intro historical xs gain previous h
  change route historical xs = .hold
  unfold route
  exact if_pos ((stopPresent xs).mpr h)

private theorem humanFlags (adverse historical gap supported : Bool) :
    (if adverse then Route.hold else if historical then .reassess
     else if gap || !supported then .seek else .human) = .human ↔
    historical = false ∧ supported = true ∧ gap ≠ true ∧ adverse ≠ true := by
  cases adverse <;> cases historical <;> cases gap <;> cases supported <;> decide

theorem humanOnlyWhenComplete : FrozenCommerce.humanOnlyWhenComplete := by
  intro historical xs gain previous
  have flags := humanFlags (xs.any stop) historical (xs.contains .missing) (xs.contains .supported)
  have support := containsFinding .supported xs
  have gap := containsFinding .missing xs
  have stops := stopPresent xs
  constructor
  · intro h
    obtain ⟨current, yes, complete, clear⟩ := flags.mp h
    exact ⟨current, support.mp yes, fun u => complete (gap.mpr u),
           fun b => clear (stops.mpr (.inl b)), fun c => clear (stops.mpr (.inr c))⟩
  · rintro ⟨current, yes, complete, noBlock, consistent⟩
    exact flags.mpr ⟨current, support.mpr yes, fun u => complete (gap.mp u),
                     fun s => (stops.mp s).elim noBlock consistent⟩

theorem adviceNeverExecutes : FrozenCommerce.adviceNeverExecutes := by
  intro historical xs gain previous
  exact ⟨rfl, rfl, rfl, rfl⟩

theorem noInheritedAuthority : FrozenCommerce.noInheritedAuthority := by
  intro historical xs g h first second
  rfl

theorem supportedExactly : FrozenCommerce.supportedExactly := by
  intro p n c d independent
  cases p <;> cases n <;> cases c <;> cases d <;> cases independent <;> decide

theorem adverseDisagreement : FrozenCommerce.adverseDisagreement := by
  intro n c independent
  cases n <;> cases c <;> cases independent <;> decide

private theorem withdrawalClear (w : Option Nat) (known : Nat) :
    w.any (· ≤ known) ≠ true ↔ ∀ v, w = some v → known < v := by
  cases w with
  | none =>
    exact ⟨fun _ _ e => (nomatch e), fun _ e => (nomatch e)⟩
  | some v =>
    constructor
    · rintro h _ e
      cases e
      exact Nat.lt_of_not_le (fun le => h (decide_eq_true le))
    · intro later seen
      exact Nat.not_le_of_gt (later v rfl) (of_decide_eq_true seen)

theorem currentExactly : FrozenCommerce.currentExactly := by
  intro effective known first last learned w
  unfold window
  constructor
  · intro h
    split at h
    · cases h
    next learnedBy =>
      split at h
      · cases h
      next valid =>
        split at h
        · cases h
        next started =>
          split at h
          · cases h
          next active =>
            exact ⟨Nat.le_of_not_lt learnedBy, (withdrawalClear w known).mp valid,
                   Nat.le_of_not_lt started, Nat.le_of_not_lt active⟩
  · rintro ⟨available, valid, started, active⟩
    rw [if_neg (Nat.not_lt_of_ge available), if_neg ((withdrawalClear w known).mpr valid),
        if_neg (Nat.not_lt_of_ge started), if_neg (Nat.not_lt_of_ge active)]

theorem noExpiredPermission : FrozenCommerce.noExpiredPermission := by
  intro effective known first last learned w expired current
  have bounds := (currentExactly effective known first last learned w).mp current
  exact Nat.not_lt_of_ge bounds.2.2.2 expired

theorem noFutureKnowledge : FrozenCommerce.noFutureKnowledge := by
  intro effective known first last learned w future
  unfold window
  exact if_pos future

theorem reserveExactly : FrozenCommerce.reserveExactly := by
  intro cash k floor amount complete
  cases cash with
  | none =>
    constructor
    · intro h; cases h
    · rintro ⟨_, h, _⟩; cases h
  | some value =>
    dsimp only [reserve]
    constructor
    · intro h
      split at h
      · cases h
      next enough =>
        split at h
        · exact ⟨value, rfl, Nat.le_of_not_lt enough, by assumption⟩
        · cases h
    · rintro ⟨_, e, enough, ready⟩
      cases e
      rw [if_neg (Nat.not_lt_of_ge enough), if_pos ready]

theorem knownBreachSurvivesGaps : FrozenCommerce.knownBreachSurvivesGaps := by
  intro cash k floor amount complete shortfall
  exact if_pos shortfall

theorem reserveMonotonic : FrozenCommerce.reserveMonotonic := by
  intro cash k floor amount extraCost extraAdvance ready later breach
  cases cash with
  | none => cases breach
  | some value =>
    apply knownBreachSurvivesGaps
    dsimp only [reserve] at breach
    split at breach
    next shortfall =>
      exact Nat.lt_of_lt_of_le shortfall
        (Nat.add_le_add (Nat.add_le_add (Nat.le_add_right k extraCost) (Nat.le_refl floor))
          (Nat.le_add_right amount extraAdvance))
    · split at breach <;> cases breach

theorem conflictingObligations : FrozenCommerce.conflictingObligations := by
  intro required forbidden
  cases required <;> cases forbidden <;> decide

theorem changeReopens : FrozenCommerce.changeReopens := by
  intro scope basis current old fresh changed
  apply Bool.eq_false_iff.mpr
  unfold unchanged
  cases scope <;> cases basis <;> cases current <;> intro h
  all_goals try cases h
  rcases changed with impossible | impossible | impossible | different
  · cases impossible
  · cases impossible
  · cases impossible
  · exact different ((sameFinding _ _).mp h)

end Wse.CommerceProofs
