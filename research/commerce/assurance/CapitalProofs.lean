import CapitalTargets

namespace Wse.CapitalProofs
open Capital Observation

-- Small constructive arithmetic facts. The usual convenience lemmas for
-- minima and integer inequalities can pull propositional extensionality into
-- transitive dependencies. Work directly with the order representation here.

private theorem both {t a b : Nat} : t ≤ min a b ↔ t ≤ a ∧ t ≤ b := by
  change t ≤ (if a ≤ b then a else b) ↔ _
  split
  next le => exact ⟨fun h => ⟨h, Nat.le_trans h le⟩, fun h => h.1⟩
  next gt =>
    exact ⟨fun h => ⟨Nat.le_trans h (Nat.le_of_lt (Nat.lt_of_not_le gt)), h⟩, fun h => h.2⟩

private theorem minimum (a b : Nat) : min a b ≤ a ∧ min a b ≤ b :=
  both.mp (Nat.le_refl _)

private theorem removePrefix (a b : Nat) : a + b - a = b := by
  induction a with
  | zero => rw [Nat.zero_add, Nat.sub_zero]
  | succ a ih => rw [Nat.succ_add, Nat.succ_sub_succ, ih]

private theorem restorePrefix {a b : Nat} (h : a ≤ b) : a + (b - a) = b := by
  obtain ⟨k, e⟩ := Nat.le.dest h
  rw [← e, removePrefix]

private theorem remaining {a b n : Nat} (h : a ≤ n) : a + b ≤ n ↔ b ≤ n - a := by
  constructor
  · intro fit
    have smaller := Nat.sub_le_sub_right fit a
    rw [removePrefix] at smaller
    exact smaller
  · intro fit
    have smaller := Nat.add_le_add (Nat.le_refl a) fit
    rw [restorePrefix h] at smaller
    exact smaller

private theorem zeroSub {a b : Nat} (h : a ≤ b) : a - b = 0 := by
  have le := Nat.sub_le_sub_right h b
  rw [Nat.sub_self] at le
  exact Nat.le_antisymm le (Nat.zero_le _)

private theorem castOrder (a b : Nat) : (a : Int) ≤ (b : Int) ↔ a ≤ b := by
  cases a with
  | zero => exact ⟨fun _ => Nat.zero_le _, fun _ => Int.natCast_nonneg _⟩
  | succ a =>
    change (Int.subNatNat b a.succ).NonNeg ↔ a.succ ≤ b
    unfold Int.subNatNat
    cases h : a.succ - b with
    | zero => exact ⟨fun _ => Nat.le_of_sub_eq_zero h, fun _ => Int.NonNeg.mk _⟩
    | succ k =>
      constructor
      · intro impossible
        cases impossible
      · intro le
        have contradiction := h.symm.trans (zeroSub le)
        cases contradiction

private theorem belowZero (x n : Nat) : ¬ (x : Int) ≤ Int.negSucc n := by
  cases x with
  | zero =>
    intro bad
    change (Int.negSucc n).NonNeg at bad
    cases bad
  | succ x =>
    intro bad
    change (Int.negSucc (n + x).succ).NonNeg at bad
    cases bad

private theorem zeroTest (a : Int) : (¬ 0 ≤ a) ↔ a < 0 := by
  cases a with
  | ofNat n =>
    constructor
    · intro bad
      exact False.elim (bad (Int.natCast_nonneg n))
    · intro bad
      have nope : n.succ ≤ 0 := (castOrder n.succ 0).mp bad
      cases nope
  | negSucc n =>
    constructor
    · intro _
      cases n <;> exact Int.NonNeg.mk _
    · intro _
      exact belowZero 0 n

private theorem castMin (t : Nat) (a b : Int) :
    (t : Int) ≤ min a b ↔ (t : Int) ≤ a ∧ (t : Int) ≤ b := by
  change (t : Int) ≤ (if a ≤ b then a else b) ↔ _
  cases a with
  | negSucc a =>
    cases b with
    | negSucc b =>
      split
      · exact ⟨fun h => False.elim (belowZero _ _ h), fun h => h.1⟩
      · exact ⟨fun h => False.elim (belowZero _ _ h), fun h => h.2⟩
    | ofNat b =>
      have ge : Int.negSucc a ≤ Int.ofNat b := Int.NonNeg.mk _
      rw [if_pos ge]
      exact ⟨fun h => False.elim (belowZero _ _ h), fun h => h.1⟩
  | ofNat a =>
    cases b with
    | negSucc b =>
      have ng : ¬ Int.ofNat a ≤ Int.negSucc b := belowZero a b
      rw [if_neg ng]
      exact ⟨fun h => False.elim (belowZero _ _ h), fun h => h.2⟩
    | ofNat b =>
      split
      next le =>
        exact ⟨fun h => ⟨h, (castOrder t b).mpr
          (Nat.le_trans ((castOrder t a).mp h) ((castOrder a b).mp le))⟩, fun h => h.1⟩
      next gt =>
        have ba : b ≤ a := Nat.le_of_lt (Nat.lt_of_not_le (fun h => gt ((castOrder a b).mpr h)))
        exact ⟨fun h => ⟨(castOrder t a).mpr (Nat.le_trans ((castOrder t b).mp h) ba), h⟩,
          fun h => h.2⟩


-- First read the signed minimum as a set of constraints. There is no
-- conversion of a negative room to a purported feasible zero.

private theorem signedRoom (c : Limits) (t : Nat) :
    (∃ m, maximum c = some m ∧ t ≤ m) ↔ (t : Int) ≤ ceiling c := by
  unfold maximum
  cases e : ceiling c with
  | ofNat n =>
    have pos : 0 ≤ Int.ofNat n := Int.natCast_nonneg n
    rw [if_pos pos]
    constructor
    · rintro ⟨m, eq, le⟩
      cases eq
      exact (castOrder t n).mpr le
    · intro le
      exact ⟨n, rfl, (castOrder t n).mp le⟩
  | negSucc n =>
    have neg : ¬ 0 ≤ Int.negSucc n := belowZero 0 n
    rw [if_neg neg]
    constructor
    · rintro ⟨_, eq, _⟩
      cases eq
    · intro le
      exact False.elim (belowZero t n le)

private theorem total (c : Limits) (t : Nat) :
    (∃ m, maximum c = some m ∧ t ≤ m) ↔
    (t : Int) ≤ c.cash ∧ (t : Int) ≤ c.gross ∧ t ≤ c.first + c.second ∧
    (∀ p, c.pool = some p → t ≤ p) := by
  apply (signedRoom c t).trans
  cases c with
  | mk a b x y pool =>
    cases pool with
    | none =>
      constructor
      · intro bound
        obtain ⟨joint, lines⟩ := (castMin t (min a b) (↑(x + y))).mp bound
        obtain ⟨cash, gross⟩ := (castMin t a b).mp joint
        exact ⟨cash, gross, (castOrder t (x+y)).mp lines, fun _ h => by cases h⟩
      · rintro ⟨cash, gross, lines, _⟩
        exact (castMin t (min a b) (↑(x+y))).mpr
          ⟨(castMin t a b).mpr ⟨cash, gross⟩, (castOrder t (x+y)).mpr lines⟩
    | some p =>
      constructor
      · intro bound
        obtain ⟨joint, lines⟩ := (castMin t (min (min a b) (↑p)) (↑(x+y))).mp bound
        obtain ⟨money, pool⟩ := (castMin t (min a b) (↑p)).mp joint
        obtain ⟨cash, gross⟩ := (castMin t a b).mp money
        refine ⟨cash, gross, (castOrder t (x+y)).mp lines, ?_⟩
        intro q eq
        change some p = some q at eq
        cases eq
        exact (castOrder t p).mp pool
      · rintro ⟨cash, gross, lines, shared⟩
        exact (castMin t (min (min a b) (↑p)) (↑(x+y))).mpr
          ⟨(castMin t (min a b) (↑p)).mpr
            ⟨(castMin t a b).mpr ⟨cash, gross⟩, (castOrder t p).mpr (shared p rfl)⟩,
           (castOrder t (x+y)).mpr lines⟩

theorem deficitExactly : CapitalTargets.deficitExactly := by
  intro c
  constructor
  · intro missing
    by_cases cash : 0 ≤ c.cash
    · by_cases gross : 0 ≤ c.gross
      · obtain ⟨_, result, _⟩ := (total c 0).mpr ⟨cash, gross, Nat.zero_le _, fun _ _ => Nat.zero_le _⟩
        rw [missing] at result
        cases result
      · exact .inr ((zeroTest c.gross).mp gross)
    · exact .inl ((zeroTest c.cash).mp cash)
  · intro negative
    cases result : maximum c with
    | none => rfl
    | some m =>
      obtain ⟨cash, gross, _⟩ := (total c 0).mp ⟨m, result, Nat.zero_le _⟩
      cases negative with
      | inl deficit => exact False.elim ((zeroTest c.cash).mpr deficit cash)
      | inr deficit => exact False.elim ((zeroTest c.gross).mpr deficit gross)

theorem requestExactly : CapitalTargets.requestExactly := by
  intro c x y
  constructor
  · rintro ⟨first, second, cash, gross, pool⟩
    obtain ⟨m, result, cap⟩ := (total c (x+y)).mpr
      ⟨cash, gross, Nat.add_le_add first second, pool⟩
    exact ⟨m, result, first, second, cap⟩
  · rintro ⟨m, result, first, second, cap⟩
    obtain ⟨cash, gross, _, pool⟩ := (total c (x+y)).mp ⟨m, result, cap⟩
    exact ⟨first, second, cash, gross, pool⟩

theorem constructiveMaximum : CapitalTargets.constructiveMaximum := by
  intro c m result
  constructor
  · intro t le
    have caps := ((total c t).mp ⟨m, result, le⟩).2.2.1
    have start := minimum t c.first
    have split : min t c.first + (t - min t c.first) = t := restorePrefix start.1
    have tail : t - min t c.first ≤ c.second := by
      change t - (if t ≤ c.first then t else c.first) ≤ c.second
      split
      · rw [Nat.sub_self]
        exact Nat.zero_le _
      · have bound := Nat.sub_le_sub_right caps c.first
        rw [removePrefix] at bound
        exact bound
    exact ⟨(requestExactly c _ _).mpr ⟨m, result, start.2, tail, split.symm ▸ le⟩, split⟩
  · intro x y fit
    obtain ⟨n, result', _, _, le⟩ := (requestExactly c x y).mp fit
    have same := result.symm.trans result'
    cases same
    exact le

theorem infeasibleExactly : CapitalTargets.infeasibleExactly := by
  intro c
  constructor
  · intro missing x y fit
    obtain ⟨_, result, _⟩ := (requestExactly c x y).mp fit
    rw [missing] at result
    cases result
  · intro impossible
    cases result : maximum c with
    | none => rfl
    | some m =>
      obtain ⟨fit, _⟩ := (constructiveMaximum c m result).1 m (Nat.le_refl _)
      exact False.elim (impossible _ _ fit)


theorem sharedRecovery : CapitalTargets.sharedRecovery := by
  intro c p
  let free := { c with pool := none }
  let joint := { c with pool := some p }
  change maximum joint = (maximum free).map _
  cases result : maximum free with
  | none =>
    exact (deficitExactly joint).mpr ((deficitExactly free).mp result)
  | some m =>
    -- The smaller cap both fits the new constraints and bounds every new feasible total.
    have bothWays := minimum m p
    obtain ⟨cash, gross, line, _⟩ := (total free (min m p)).mp ⟨m, result, bothWays.1⟩
    have pooled : ∀ q, joint.pool = some q → min m p ≤ q := by
      intro q eq
      change some p = some q at eq
      cases eq
      exact bothWays.2
    obtain ⟨n, new, lower⟩ := (total joint (min m p)).mpr ⟨cash, gross, line, pooled⟩
    obtain ⟨cash', gross', line', pool⟩ := (total joint n).mp ⟨n, new, Nat.le_refl _⟩
    obtain ⟨k, old, fit⟩ := (total free n).mpr
      ⟨cash', gross', line', fun _ h => by cases h⟩
    have eq := result.symm.trans old
    cases eq
    have upper : n ≤ min m p := both.mpr ⟨fit, pool p rfl⟩
    rw [new, Nat.le_antisymm upper lower]
    rfl

theorem residualExactly : CapitalTargets.residualExactly := by
  intro c x y
  constructor
  · intro fit
    obtain ⟨m, result, first, second, joint⟩ := (requestExactly c x y).mp fit
    have head := Nat.le_trans (Nat.le_add_right x y) joint
    have admissible : x ≤ min m c.first := both.mpr ⟨head, first⟩
    refine ⟨min c.second (m - x), ?_, both.mpr ⟨second, (remaining head).mp joint⟩⟩
    unfold otherAfterWarehouse
    rw [result]
    exact if_pos admissible
  · rintro ⟨n, other, le⟩
    unfold otherAfterWarehouse at other
    cases result : maximum c with
    | none =>
      rw [result] at other
      cases other
    | some m =>
      rw [result] at other
      change (if x ≤ min m c.first then some (min c.second (m - x)) else none) = some n at other
      split at other
      next enough =>
        cases other
        obtain ⟨head, first⟩ := both.mp enough
        obtain ⟨second, tail⟩ := both.mp le
        exact (requestExactly c x y).mpr ⟨m, result, first, second, (remaining head).mpr tail⟩
      next =>
        cases other

theorem residualAbsent : CapitalTargets.residualAbsent := by
  intro c x
  constructor
  · intro missing y fit
    obtain ⟨n, result, _⟩ := (residualExactly c x y).mp fit
    rw [missing] at result
    cases result
  · intro impossible
    cases result : otherAfterWarehouse c x with
    | none => rfl
    | some n =>
      exact False.elim (impossible n ((residualExactly c x n).mpr ⟨n, result, Nat.le_refl _⟩))

theorem residualMaximum : CapitalTargets.residualMaximum := by
  intro c x m
  constructor
  · intro result
    refine ⟨(residualExactly c x m).mpr ⟨m, result, Nat.le_refl _⟩, ?_⟩
    intro y fit
    obtain ⟨n, other, le⟩ := (residualExactly c x y).mp fit
    have eq := result.symm.trans other
    cases eq
    exact le
  · rintro ⟨fit, bound⟩
    obtain ⟨n, result, le⟩ := (residualExactly c x m).mp fit
    have peak := (residualExactly c x n).mpr ⟨n, result, Nat.le_refl _⟩
    rw [Nat.le_antisymm le (bound n peak)]
    exact result

theorem substitutionBound : CapitalTargets.substitutionBound := by
  intro c x x' y y' up prior later
  obtain ⟨fit, top⟩ := (residualMaximum c x y).mp prior
  obtain ⟨fit', top'⟩ := (residualMaximum c x' y').mp later
  obtain ⟨m, result, _, second, joint⟩ := (requestExactly c x y).mp fit
  obtain ⟨n, new, first', second', joint'⟩ := (requestExactly c x' y').mp fit'
  constructor
  · have le := Nat.le_trans (Nat.add_le_add up (Nat.le_refl y')) joint'
    exact top y' ((requestExactly c x y').mpr ⟨n, new, Nat.le_trans up first', second', le⟩)
  · -- If the extra first draw consumes all earlier second-line capacity the bound
    -- is immediate. Otherwise transfer exactly that difference between the lines.
    cases Nat.le_total y (x' - x) with
    | inl exhausted =>
      exact Nat.le_trans exhausted (Nat.le_add_left _ _)
    | inr available =>
      have conserved : x' + (y - (x' - x)) = x + y :=
        calc
          _ = (x + (x' - x)) + (y - (x' - x)) := congrArg (· + (y - (x' - x))) (restorePrefix up).symm
          _ = x + ((x' - x) + (y - (x' - x))) := Nat.add_assoc _ _ _
          _ = x + y := congrArg (x + ·) (restorePrefix available)
      have less := Nat.le_trans (Nat.sub_le y (x' - x)) second
      have feasible := (requestExactly c x' (y - (x' - x))).mpr
        ⟨m, result, first', less, conserved.symm ▸ joint⟩
      have rem := top' _ feasible
      calc
        y = (x' - x) + (y - (x' - x)) := (restorePrefix available).symm
        _ ≤ (x' - x) + y' := Nat.add_le_add (Nat.le_refl _) rem
        _ = y' + (x' - x) := Nat.add_comm _ _

private theorem oneWrong (guess left right : Bool) (different : left ≠ right) :
    wrong guess left + wrong guess right = 1 := by
  cases left <;> cases right <;> cases guess <;>
    first | exact False.elim (different rfl) | rfl

theorem pairedErrors : CapitalTargets.pairedErrors := by
  intro World View project adverse classify pairs
  induction pairs with
  | nil => intro _; rfl
  | cons q rest ih =>
    intro allPairs
    obtain ⟨same, different⟩ := allPairs q (.head _)
    have tail := ih (fun p inside => allPairs p (.tail _ inside))
    change wrong (classify (project q.1)) (adverse q.1) +
      wrong (classify (project q.2)) (adverse q.2) + errors project adverse classify rest =
      rest.length + 1
    rw [same, oneWrong _ _ _ different, tail, Nat.add_comm]

theorem triageFloor : CapitalTargets.triageFloor := by
  intro World View project adverse route good bad interruption miss same benign risk
  rw [benign, risk, same]
  cases route (project bad) with
  | hold => exact (minimum interruption miss).1
  | seek => exact (minimum interruption miss).1
  | refer =>
    change min interruption miss ≤ 0 + miss
    rw [Nat.zero_add]
    exact (minimum interruption miss).2

end Wse.CapitalProofs
