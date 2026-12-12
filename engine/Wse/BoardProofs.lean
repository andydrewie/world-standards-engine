import Wse.BoardTargets

namespace Wse.BoardProofs
open Board FrozenBoard

private theorem mem_latest (cutoff : String) (g : Group) (r : Event) :
    r ∈ latest cutoff g.records ↔ current cutoff g r := by
  simp only [latest, List.mem_filter, List.all_eq_true, current, decide_eq_true_eq, and_assoc, and_imp]

private theorem same_binding (x y : Binding)
    (he : x.entity = y.entity) (hs : x.site = y.site)
    (hp : x.period = y.period) (hc : x.scope = y.scope) : x = y := by
  cases x; cases y
  simp_all

private theorem current_agrees (rows : List Event) (b : Binding)
    (agrees : ∀ r ∈ rows, r.subject = b ∧ r.claim ≠ none) :
    rows.any (·.subject.entity != b.entity) = false ∧
    rows.any (·.subject.site != b.site) = false ∧
    rows.any (·.subject.period != b.period) = false ∧
    rows.any (·.subject.scope != b.scope) = false ∧
    rows.any (·.claim.isNone) = false := by
  simp only [List.any_eq_false]
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · intro r h; simp [(agrees r h).1]
  · intro r h; simp [(agrees r h).1]
  · intro r h; simp [(agrees r h).1]
  · intro r h; simp [(agrees r h).1]
  · intro r h; simp [(agrees r h).2]

private theorem checked_support (rows : List Event) (b : Binding) :
    (classify b rows).state = .yes ↔
      (∃ r, r ∈ rows) ∧ ∀ r ∈ rows, r.subject = b ∧ r.claim = some .yes := by
  constructor
  · intro support
    unfold classify at support
    split at support
    · contradiction
    split at support
    · contradiction
    split at support
    · contradiction
    split at support
    · contradiction
    split at support
    · contradiction
    split at support
    · contradiction
    split at support
    · contradiction
    split at support
    · rename_i nonempty entity site period scope _ _ yes
      have present := List.exists_mem_of_ne_nil rows (fun h => nonempty (List.isEmpty_iff.mpr h))
      refine ⟨present, ?_⟩
      intro r h
      simp at entity site period scope
      have pos := List.all_eq_true.mp yes r h
      have claim : r.claim = some .yes := by
        cases value : r.claim with
        | none => rw [value] at pos; contradiction
        | some t => rw [value] at pos; cases t <;> first | rfl | contradiction
      exact ⟨same_binding _ _ (entity r h) (site r h) (period r h) (scope r h), claim⟩
    · split at support <;> contradiction
  · rintro ⟨⟨r, h⟩, yes⟩
    have nonempty : rows.isEmpty = false := List.isEmpty_eq_false_iff.mpr (by
      intro empty
      rw [empty] at h
      contradiction)
    obtain ⟨entity, site, period, scope, withdrawn⟩ := current_agrees rows b fun s m =>
      ⟨(yes s m).1, by rw [(yes s m).2]; decide⟩
    have positive : rows.all (·.claim == some .yes) = true :=
      List.all_eq_true.mpr fun s m => by rw [(yes s m).2]; rfl
    have noNegative : rows.any (·.claim == some .no) = false :=
      List.any_eq_false.mpr fun s m => by rw [(yes s m).2]; decide
    have noConflict : rows.any (·.claim == some .conflict) = false :=
      List.any_eq_false.mpr fun s m => by rw [(yes s m).2]; decide
    simp [classify, nonempty, entity, site, period, scope, withdrawn, positive, noNegative, noConflict]

theorem exactSupport : FrozenBoard.exactSupport := by
  intro cutoff g
  simp only [assess, checked_support, mem_latest]

theorem withdrawalRemovesSupport : FrozenBoard.withdrawalRemovesSupport := by
  intro cutoff g r live gone
  have withdrawal : (latest cutoff g.records).any (·.claim.isNone) = true :=
    List.any_eq_true.mpr ⟨r, (mem_latest cutoff g r).mpr live, by rw [gone]; rfl⟩
  simp only [assess, classify, withdrawal, ↓reduceIte]
  repeat' first | rfl | split

theorem opposingClaimsConflict : FrozenBoard.opposingClaimsConflict := by
  intro cutoff g a b liveA liveB pos neg bound
  have A := (mem_latest cutoff g a).mpr liveA
  have B := (mem_latest cutoff g b).mpr liveB
  have nonempty : (latest cutoff g.records).isEmpty = false := List.isEmpty_eq_false_iff.mpr (by
    intro empty
    rw [empty] at A
    contradiction)
  have affirmed : (latest cutoff g.records).any (·.claim == some .yes) = true :=
    List.any_eq_true.mpr ⟨a, A, by rw [pos]; rfl⟩
  have denied : (latest cutoff g.records).any (·.claim == some .no) = true :=
    List.any_eq_true.mpr ⟨b, B, by rw [neg]; rfl⟩
  obtain ⟨entity, site, period, scope, withdrawn⟩ :=
    current_agrees (latest cutoff g.records) g.expected fun r m => bound r ((mem_latest cutoff g r).mp m)
  simp [assess, classify, nonempty, entity, site, period, scope, withdrawn, affirmed, denied]

theorem futureDoesNotRewriteHistory : FrozenBoard.futureDoesNotRewriteHistory := by
  intro cutoff g extra future
  have invisible : extra.filter (fun r => decide (r.recorded ≤ cutoff)) = [] := by
    induction extra with
    | nil => rfl
    | cons head tail ih =>
      have skip := String.not_le.mpr (future head List.mem_cons_self)
      have rest := ih fun r h => future r (List.mem_cons_of_mem _ h)
      simp only [List.filter_cons, decide_eq_true_eq, skip, ↓reduceIte, rest]
  simp only [assess, latest, List.filter_append, invisible, List.append_nil]

theorem scopedPermission : FrozenBoard.scopedPermission := by
  constructor
  · intro authority; rfl
  · intro vote; cases vote <;> rfl

end Wse.BoardProofs
