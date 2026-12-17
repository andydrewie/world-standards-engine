import PoolModel
namespace PoolTargets
open Pool

/-- Compare an independent trace semantics with the stated admission channels. -/
def occurrence : Prop :=
  ∀ b xs, served b xs =
    (b || xs.contains Event.launch || xs.contains Event.attach || xs.contains Event.other)

/-- A confirmation means zero outside service, assuming truthful coverage. -/
def confirms : Prop :=
  ∀ s b xs, Fits s b xs → assess s = .confirmed → served b xs = false

/-- A reported exception is substantive under the same assumptions. -/
def adverse : Prop :=
  ∀ s b xs, Fits s b xs → assess s = .exception → served b xs = true

/-- Every open case has both a clear and an adverse compatible explanation. -/
def residual : Prop :=
  ∀ s, assess s = .unknown →
    (∃ b xs, Fits s b xs ∧ served b xs = false) ∧
    (∃ b xs, Fits s b xs ∧ served b xs = true)

/-- More disabled technical access cannot clear a provision exception. -/
def decoupled : Prop :=
  ∀ s c, assess {s with access := c} = assess s

/-- A short interval can conceal activity even between two quiet snapshots. -/
def between : Prop :=
  ∃ xs, closing false xs = false ∧ xs.contains Event.launch = false ∧
        served false xs = true

/-- An allocation can continue through an arbitrary sequence of waits. -/
def continuation : Prop :=
  ∀ n, let xs := List.replicate n Event.wait;
        closing true xs = true ∧ xs.contains Event.launch = false ∧ served true xs = true

/-- Exact characterization of inconsistent reports in this model. -/
def incompatible : Prop :=
  ∀ s, (¬ ∃ b xs, Fits s b xs) ↔ complete s = true ∧ s.closing = .present

end PoolTargets
