import PoolTargets
namespace PoolProofs
open Pool

private instance : LawfulBEq Claim where
  eq_of_beq := by intro a b; cases a <;> cases b <;> decide
  rfl := by intro a; cases a <;> decide

private instance : LawfulBEq Event where
  eq_of_beq := by intro a b; cases a <;> cases b <;> decide
  rfl := by intro a; cases a <;> decide

theorem occurrence : PoolTargets.occurrence := by
  intro b xs
  induction xs generalizing b with
  | nil => cases b <;> rfl
  | cons e xs ih =>
    cases b <;> cases e <;>
      simp [served, ih, step, Bool.or_assoc,
            Bool.or_comm]

-- An independently defined account of admissible complete observations.
private theorem lastService : ∀ b xs, closing b xs = true → served b xs = true := by
  intro b xs
  induction xs generalizing b with
  | nil => exact fun h => h
  | cons e xs ih =>
    intro h
    have n : served (step b e) xs = true := ih (step b e) h
    simp [served,n]

private theorem negative (x : Claim) (v : Bool) (h : admits x v) (n : x = .absent) : v = false := by
  rw [n] at h
  exact h

private theorem positive (x : Claim) (v : Bool) (h : admits x v) (n : x = .present) : v = true := by
  rw [n] at h
  exact h

private theorem emptyService {s b xs} (hit : Fits s b xs) (h : complete s = true) :
    served b xs = false := by
  rcases hit with ⟨ha,hb,hc,hd,_⟩
  simp [complete] at h
  rcases h with ⟨h1,h2,h3,h4⟩
  rw [occurrence b xs,negative _ _ ha h1,negative _ _ hb h2,
      negative _ _ hc h3,negative _ _ hd h4]
  rfl

theorem confirms : PoolTargets.confirms := by
  intro s b xs hit h
  unfold assess at h
  split at h
  · contradiction
  split at h
  · exact emptyService hit (by assumption)
  · contradiction

theorem adverse : PoolTargets.adverse := by
  intro s b xs hit h
  obtain ⟨ha,hb,hc,hd,he⟩ := hit
  have n : reported s = true := by
    unfold assess at h
    split at h
    · assumption
    split at h <;> contradiction
  simp [reported] at n
  rcases n with n|n|n|n|n
  · rw [occurrence b xs,positive _ _ ha n.symm]; simp
  · rw [occurrence b xs,positive _ _ hb n.symm]; simp
  · rw [occurrence b xs,positive _ _ hc n.symm]; simp
  · rw [occurrence b xs,positive _ _ hd n.symm]; simp
  · exact lastService b xs (positive _ _ he n.symm)

theorem decoupled : PoolTargets.decoupled := by
  intro s c
  rfl

theorem between : PoolTargets.between := by
  exact ⟨[.attach,.clear], by decide⟩

theorem continuation : PoolTargets.continuation := by
  intro n
  dsimp
  induction n with
  | zero => exact ⟨rfl,rfl,rfl⟩
  | succ n ih =>
    simp [List.replicate_succ,closing,step,served] at ih ⊢
    exact ih.1

-- Fill every unexcluded admission channel. Clear at the end unless
-- the closing report requires occupancy then.
private def allowed (c : Claim) := !(c == .absent)
private def letter (e : Event) (c : Claim) : List Event :=
  if allowed c then [e] else []
private def trace (s : Statement) :=
  letter .launch s.launches ++ letter .attach s.attachments ++ letter .other s.other ++
    if s.closing == .present then [] else [Event.clear]

private theorem admission (s : Statement) :
    ((trace s).contains Event.launch = allowed s.launches) ∧
    ((trace s).contains Event.attach = allowed s.attachments) ∧
    ((trace s).contains Event.other = allowed s.other) := by
  unfold trace letter
  split <;> split <;> split <;> split <;> simp_all

private theorem choices (c : Claim) : admits c (allowed c) := by
  cases c <;> simp [admits,allowed]

private theorem endCondition (s : Statement) :
    closing (allowed s.opening) (trace s) =
      (s.closing == .present && !(complete s)) := by
  unfold trace letter closing complete allowed
  split <;> split <;> split <;> split <;> simp_all [step]
  all_goals cases s.opening <;> simp_all

private theorem witness {s : Statement} (h : ¬ (complete s = true ∧ s.closing = .present)) :
    Fits s (allowed s.opening) (trace s) := by
  unfold Fits
  obtain ⟨a,b,c⟩ := admission s
  rw [a,b,c,endCondition]
  refine ⟨choices _,choices _,choices _,choices _,?_⟩
  cases hc : s.closing <;> cases hd : complete s <;> simp_all [admits]

private theorem activity {s : Statement} (h : complete s = false) :
    served (allowed s.opening) (trace s) = true := by
  obtain ⟨a,b,c⟩ := admission s
  rw [occurrence _ _,a,b,c]
  simp [allowed,complete] at *
  by_cases h1 : s.opening = .absent
  · by_cases h2 : s.launches = .absent
    · by_cases h3 : s.attachments = .absent <;> simp_all
    · simp_all
  · simp_all

private theorem clear {s : Statement} (h : reported s = false) :
    Fits s false [] := by
  simp [reported] at h
  have absent (c : Claim) (no : Claim.present ≠ c) : admits c false := by
    cases c <;> simp_all [admits]
  exact ⟨absent _ h.1, absent _ h.2.1, absent _ h.2.2.1, absent _ h.2.2.2.1, absent _ h.2.2.2.2⟩

theorem residual : PoolTargets.residual := by
  intro s h
  unfold assess at h
  split at h
  · contradiction
  split at h
  · contradiction
  have a : reported s = false := by simp_all
  have b : complete s = false := by simp_all
  exact ⟨⟨false, [],clear a,rfl⟩,
         ⟨_,_,witness (by simp [b]),activity b⟩⟩

theorem incompatible : PoolTargets.incompatible := by
  intro s
  constructor
  · intro h
    by_cases t : complete s = true ∧ s.closing = .present
    · exact t
    · exact False.elim (h ⟨_,_,witness t⟩)
  · rintro ⟨c,l⟩ ⟨b,xs,h⟩
    have z := lastService b xs (positive _ _ h.2.2.2.2 l)
    rw [emptyService h c] at z
    contradiction

end PoolProofs
