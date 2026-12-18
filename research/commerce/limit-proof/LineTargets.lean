import LineModel
namespace LineTargets
open Line

/-- Joint arithmetic over two arbitrary finite lists, with no machine-integer cap. -/
def jointBound : Prop :=
  ∀ (c : Caps) (book batch : List Posting),
    test c (add (load book) (load batch)) = true ↔
    ∀ lim ∈ c.first :: c.others, Under (add (load book) (load batch)) lim

/-- The full feasible rectangle. A missing room cannot admit even zero. -/
def residualExact : Prop :=
  ∀ c prior ask, Fits c (add prior ask) ↔ ∃ r, room c prior = some r ∧ Under ask r

/-- Equality fits, but one extra unit or one extra cent fails even if the other coordinate is zero. -/
def edge : Prop :=
  ∀ c prior r, room c prior = some r →
    Fits c (add prior r) ∧
    ¬ Fits c (add prior ⟨r.units+1,0⟩) ∧ ¬ Fits c (add prior ⟨0,r.cents+1⟩)

/-- A valid shipment against a reservation replaces exactly that fraction. -/
def replace : Prop :=
  ∀ s x, RateOK s x → Under x s.held →
    ∃ t, step s ⟨.ship,x⟩ = some t ∧ add t.held x = s.held ∧
      t.sent = add s.sent x ∧ charge t = charge s

/-- Only the entire positive unused remainder may be released. No sent stock is unwound. -/
def release : Prop :=
  ∀ s x, ((∃ t, step s ⟨.cancel,x⟩ = some t) ↔ RateOK s x ∧ x = s.held) ∧
    (∀ t, step s ⟨.cancel,x⟩ = some t → t.held = zero ∧ t.sent = s.sent ∧
      add (charge t) x = charge s)

/-- Excess returns are refused. An accepted return does not create balance. -/
def noRestoration : Prop :=
  ∀ s x, ((∃ t, step s ⟨.sendBack,x⟩ = some t) ↔ RateOK s x ∧ Under (add s.back x) s.sent) ∧
    (∀ t, step s ⟨.sendBack,x⟩ = some t → t.back = add s.back x ∧ charge t = charge s)

/-- Conservation and bounded returns after arbitrarily many accepted updates. -/
def conservation : Prop :=
  ∀ value direct es t, finish (start value direct) es = some t →
    add (charge t) t.released = value ∧ Under t.back t.sent

/-- No second reserve and no further shipment after release or full conversion. -/
def closed : Prop :=
  ∀ s x, step s ⟨.reserve,x⟩ = none ∧
    (s.held = zero → step s ⟨.ship,x⟩ = none)

/-- Exactly the batches of new, distinct movements under every ceiling succeed. -/
def batchExactly : Prop :=
  ∀ c book xs, (∃ b, serial c book xs = some b) ↔
    Fresh book xs ∧ Fits c (add (load book) (load xs))

/-- Charge a batch once. All earlier and added movement identifiers remain unavailable. -/
def once : Prop :=
  ∀ c book xs b, serial c book xs = some b →
    load b = add (load book) (load xs) ∧ Fits c (load b) ∧
    (∀ p ∈ book, ∀ a, insert c b ⟨p.key,a⟩ = none) ∧
    (∀ p ∈ xs, ∀ a, insert c b ⟨p.key,a⟩ = none)

/-- Two independently successful reads which jointly exceed a limit cannot both commit in either serial order. -/
def staleSnapshots : Prop :=
  ∀ c book x y bx byy, insert c book x = some bx → insert c book y = some byy →
    ¬ Fits c (add (load book) (add x.value y.value)) →
      insert c bx y = none ∧ insert c byy x = none

/-- Such a fork really exists even for distinct positive requests and a nonempty prior book. -/
def actualFork : Prop :=
  ∃ (c : Caps) (book : List Posting) (x y : Posting) (bx byy : List Posting),
    book ≠ [] ∧ x.key ≠ y.key ∧ 0 < x.value.units ∧ 0 < x.value.cents ∧
    0 < y.value.units ∧ 0 < y.value.cents ∧ insert c book x = some bx ∧
    insert c book y = some byy ∧ ¬ Fits c (add (load book) (add x.value y.value))

end LineTargets
