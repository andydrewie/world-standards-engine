import LineTargets

namespace LineProofs
open Line

private theorem amountExt {a b : Amount} (u : a.units = b.units) (v : a.cents = b.cents) :
    a = b := by
  cases a
  cases b
  cases u
  cases v
  rfl

private theorem assoc (a b c : Amount) : add (add a b) c = add a (add b c) :=
  amountExt (Nat.add_assoc ..) (Nat.add_assoc ..)

private theorem comm (a b : Amount) : add a b = add b a :=
  amountExt (Nat.add_comm ..) (Nat.add_comm ..)

private theorem addZero (a : Amount) : add a zero = a := rfl
private theorem zeroAdd (a : Amount) : add zero a = a := comm zero a

private theorem both {n a b : Nat} : n ≤ min a b ↔ n ≤ a ∧ n ≤ b := by
  change n ≤ (if a ≤ b then a else b) ↔ _
  split
  next h => exact ⟨fun v => ⟨v,Nat.le_trans v h⟩, fun v => v.1⟩
  next h => exact ⟨fun v => ⟨Nat.le_trans v (Nat.le_of_lt (Nat.lt_of_not_le h)),v⟩, fun v => v.2⟩

private theorem underMeet {x a b : Amount} :
    Under x (meet a b) ↔ Under x a ∧ Under x b := by
  constructor
  · intro h
    have u := both.mp h.1
    have v := both.mp h.2
    exact ⟨⟨u.1,v.1⟩,⟨u.2,v.2⟩⟩
  · intro h
    exact ⟨both.mpr ⟨h.1.1,h.2.1⟩,both.mpr ⟨h.1.2,h.2.2⟩⟩

private theorem fullList (x a : Amount) (xs : List Amount) :
    Under x (tight a xs) ↔ ∀ l ∈ a :: xs, Under x l := by
  induction xs generalizing a with
  | nil =>
    constructor
    · intro h l m
      cases m with
      | head => exact h
      | tail _ z => cases z
    · exact fun h => h a (.head _)
  | cons b ys ih =>
    constructor
    · intro h l m
      have bothHere := underMeet.mp h
      cases m with
      | head => exact bothHere.1
      | tail _ rest => exact (ih b).mp bothHere.2 l rest
    · intro h
      exact underMeet.mpr ⟨h a (.head _), (ih b).mpr (fun l m => h l (.tail a m))⟩

private theorem allCaps (c : Caps) (a : Amount) : Under a (bound c) ↔ Fits c a :=
  fullList a c.first c.others

private theorem testSpec (c : Caps) (a : Amount) : test c a = true ↔ Fits c a := by
  unfold test
  split
  next valid => exact ⟨fun _ => (allCaps ..).mp valid,fun _ => rfl⟩
  next bad =>
    constructor
    · intro h
      cases h
    · exact fun h => False.elim (bad ((allCaps ..).mpr h))

theorem jointBound : LineTargets.jointBound :=
  fun c b xs => testSpec c (add (load b) (load xs))

/- Addition and bounded subtraction using only constructive Nat order lemmas. -/
private theorem peel (n m : Nat) : n + m - n = m := by
  induction n with
  | zero => rw [Nat.zero_add, Nat.sub_zero]
  | succ n ih => rw [Nat.succ_add, Nat.succ_sub_succ, ih]

private theorem restore {a b : Nat} (h : a ≤ b) : a + (b - a) = b := by
  obtain ⟨k, e⟩ := Nat.le.dest h
  rw [← e, peel]

private theorem rightRoom {a b c : Nat} (h : a ≤ c) : a + b ≤ c ↔ b ≤ c - a := by
  constructor
  · intro u
    have le := Nat.sub_le_sub_right u a
    rw [peel] at le
    exact le
  · intro u
    have le := Nat.add_le_add_left u a
    rw [restore h] at le
    exact le

private theorem needed {p a c : Amount} (h : Under p c) :
    Under (add p a) c ↔ Under a (sub c p) :=
  ⟨fun k => ⟨(rightRoom h.1).mp k.1,(rightRoom h.2).mp k.2⟩,
   fun k => ⟨(rightRoom h.1).mpr k.1,(rightRoom h.2).mpr k.2⟩⟩

private theorem underLeft {a b c : Amount} (h : Under (add a b) c) : Under a c :=
  ⟨Nat.le_of_add_right_le h.1,Nat.le_of_add_right_le h.2⟩

theorem residualExact : LineTargets.residualExact := by
  intro c p a
  constructor
  · intro ok
    have t := (allCaps ..).mpr ok
    have pre := underLeft t
    exact ⟨sub (bound c) p, if_pos pre, (needed pre).mp t⟩
  · rintro ⟨r,h,u⟩
    unfold room at h
    split at h
    next pre =>
      cases h
      exact (allCaps ..).mp ((needed pre).mpr u)
    next => cases h

theorem edge : LineTargets.edge := by
  intro c p r current
  have inside (ask : Amount) (h : Fits c (add p ask)) : Under ask r := by
    obtain ⟨t,old,fit⟩ := (residualExact c p ask).mp h
    rw [current] at old
    cases old
    exact fit
  refine ⟨(residualExact ..).mpr ⟨r,current,Nat.le_refl _,Nat.le_refl _⟩,?_,?_⟩
  · exact fun h => Nat.not_succ_le_self _ (inside _ h).1
  · exact fun h => Nat.not_succ_le_self _ (inside _ h).2

private theorem checked {p q : Prop} [Decidable p] [Decidable q] (a b : Flow) :
    (if p then if q then some a else none else none) = some b ↔ p ∧ q ∧ b = a := by
  constructor
  · intro h
    split at h
    next hp =>
      split at h
      next hq => exact ⟨hp,hq,(Option.some.inj h).symm⟩
      next => cases h
    next => cases h
  · rintro ⟨hp,hq,rfl⟩
    rw [if_pos hp,if_pos hq]

private theorem shipment {s t : Flow} {x : Amount} : step s ⟨.ship,x⟩ = some t ↔
    RateOK s x ∧ Under x s.held ∧
    t = { s with held := sub s.held x, sent := add s.sent x } :=
  checked (p:=RateOK s x) (q:=Under x s.held) _ _

private theorem cancellation {s t : Flow} {x : Amount} : step s ⟨.cancel,x⟩ = some t ↔
    RateOK s x ∧ (x.units = s.held.units ∧ x.cents = s.held.cents) ∧
    t = { s with held := zero, released := add s.released x } :=
  checked (p:=RateOK s x) (q:=x.units = s.held.units ∧ x.cents = s.held.cents) _ _

private theorem sentBack {s t : Flow} {x : Amount} : step s ⟨.sendBack,x⟩ = some t ↔
    RateOK s x ∧ Under (add s.back x) s.sent ∧ t = { s with back := add s.back x } :=
  checked (p:=RateOK s x) (q:=Under (add s.back x) s.sent) _ _

private theorem restoreAmount {x y : Amount} (h : Under x y) : add (sub y x) x = y :=
  (comm ..).trans (amountExt (restore h.1) (restore h.2))

private theorem swap (a b c : Amount) : add a (add b c) = add (add a c) b := by
  rw [comm b c,← assoc]

private theorem swapCharge {s : Flow} {x : Amount} (fits : Under x s.held) :
    add (sub s.held x) (add s.sent x) = charge s := by
  rw [swap,restoreAmount fits]
  rfl

theorem replace : LineTargets.replace := by
  intro s x ok enough
  exact ⟨_,shipment.mpr ⟨ok,enough,rfl⟩,restoreAmount enough,rfl,swapCharge enough⟩

theorem release : LineTargets.release := by
  intro s x
  constructor
  · constructor
    · rintro ⟨t,h⟩
      obtain ⟨good,terms,_⟩ := cancellation.mp h
      exact ⟨good,amountExt terms.1 terms.2⟩
    · rintro ⟨ok,rfl⟩
      exact ⟨_,cancellation.mpr ⟨ok,⟨rfl,rfl⟩,rfl⟩⟩
  · intro t h
    obtain ⟨_,eq,rfl⟩ := cancellation.mp h
    refine ⟨rfl,rfl,?_⟩
    change add (add zero s.sent) x = add s.held s.sent
    rw [zeroAdd, comm, amountExt eq.1 eq.2]

theorem noRestoration : LineTargets.noRestoration := by
  intro s x
  constructor
  · constructor
    · rintro ⟨t,h⟩
      obtain ⟨good,le,_⟩ := sentBack.mp h
      exact ⟨good,le⟩
    · rintro ⟨ok,le⟩
      exact ⟨_,sentBack.mpr ⟨ok,le,rfl⟩⟩
  · intro t h
    obtain ⟨_,_,rfl⟩ := sentBack.mp h
    exact ⟨rfl,rfl⟩

theorem closed : LineTargets.closed := by
  intro s x
  constructor
  · unfold step
    split <;> rfl
  · intro empty
    cases h : step s ⟨.ship,x⟩ with
    | none => rfl
    | some t =>
      obtain ⟨ok,le,_⟩ := shipment.mp h
      rw [empty] at le
      exact False.elim (Nat.not_le_of_lt ok.1 le.1)

private theorem oneChange {s t : Flow} {e : Change} (h : step s e = some t) (v : Sound s) :
    Sound t ∧ t.opening = s.opening := by
  cases e with
  | mk kind x =>
    cases kind with
    | reserve =>
      rw [(closed s x).1] at h
      cases h
    | ship =>
      obtain ⟨_,fits,rfl⟩ := shipment.mp h
      have back : Under s.back (add s.sent x) :=
        ⟨Nat.le_trans v.2.1 (Nat.le_add_right ..), Nat.le_trans v.2.2 (Nat.le_add_right ..)⟩
      exact ⟨⟨(congrArg (fun a => add a s.released) (swapCharge fits)).trans v.1,back⟩,rfl⟩
    | cancel =>
      have info := (release s x).2 t h
      obtain ⟨_,_,rfl⟩ := cancellation.mp h
      exact ⟨⟨(swap ..).trans ((congrArg (fun a => add a s.released) info.2.2).trans v.1),v.2⟩,rfl⟩
    | sendBack =>
      obtain ⟨_,le,rfl⟩ := sentBack.mp h
      exact ⟨⟨v.1,le⟩,rfl⟩

private theorem throughChanges {s t : Flow} {es : List Change} (h : finish s es = some t)
    (v : Sound s) : Sound t ∧ t.opening = s.opening := by
  induction es generalizing s with
  | nil =>
    change some s = some t at h
    cases h
    exact ⟨v,rfl⟩
  | cons e rest ih =>
    rw [finish] at h
    cases mark : step s e with
    | none => rw [mark] at h; cases h
    | some u =>
      rw [mark] at h
      obtain ⟨next,keep⟩ := oneChange mark v
      obtain ⟨last,endpoints⟩ := ih (s:=u) h next
      exact ⟨last,endpoints.trans keep⟩

theorem conservation : LineTargets.conservation := by
  intro val direct es t h
  have ok : Sound (start val direct) ∧ (start val direct).opening = val := by
    cases direct with
    | false => exact ⟨⟨rfl,Nat.zero_le _,Nat.zero_le _⟩,rfl⟩
    | true => exact ⟨⟨zeroAdd val,Nat.zero_le _,Nat.zero_le _⟩,rfl⟩
  obtain ⟨valid,untouched⟩ := throughChanges h ok.1
  exact ⟨valid.1.trans (untouched.trans ok.2),valid.2⟩

private theorem unseen (key : Nat) (b : List Posting) :
    seen key b = false ↔ ∀ p ∈ b, key ≠ p.key := by
  induction b with
  | nil =>
    constructor
    · intro _ p m
      cases m
    · exact fun _ => rfl
  | cons x xs ih =>
    rw [seen]
    split
    next yes =>
      constructor
      · intro h
        cases h
      · exact fun h => False.elim (h x (.head _) yes)
    next no =>
      constructor
      · intro h p m
        cases m with
        | head => exact no
        | tail _ rest => exact ih.mp h p rest
      · exact fun h => ih.mpr (fun p m => h p (.tail x m))

private theorem inserted {c : Caps} {b t : List Posting} {x : Posting} :
    insert c b x = some t ↔
      (∀ p ∈ b, x.key ≠ p.key) ∧ Fits c (load (x :: b)) ∧ t = x :: b := by
  constructor
  · intro h
    unfold Line.insert at h
    cases mark : seen x.key b with
    | true =>
      rw [mark] at h
      cases h
    | false =>
      rw [mark] at h
      change (if test c (load (x :: b)) then some (x :: b) else none) = some t at h
      split at h
      next ok => exact ⟨(unseen ..).mp mark,(testSpec ..).mp ok,(Option.some.inj h).symm⟩
      next => cases h
  · rintro ⟨absent,fits,rfl⟩
    unfold Line.insert
    rw [(unseen ..).mpr absent, (testSpec ..).mpr fits]
    rfl

private theorem splitRun {c : Caps} {b xs t : List Posting} {x : Posting}
    (h : serial c b (x :: xs) = some t) :
    insert c b x = some (x :: b) ∧ serial c (x :: b) xs = some t := by
  rw [serial] at h
  cases mark : insert c b x with
  | none => rw [mark] at h; cases h
  | some b' =>
    rw [mark] at h
    obtain ⟨_,_,rfl⟩ := inserted.mp mark
    exact ⟨rfl,h⟩

private theorem regroup (b : List Posting) (x : Posting) (xs : List Posting) :
    add (load b) (load (x :: xs)) = add (load (x :: b)) (load xs) := by
  change add (load b) (add x.value (load xs)) = add (add x.value (load b)) (load xs)
  rw [← assoc, comm (load b) x.value]

theorem batchExactly : LineTargets.batchExactly := by
  intro c b xs
  induction xs generalizing b with
  | nil =>
    constructor
    · rintro ⟨t,h⟩
      rw [serial] at h
      split at h
      next ok => exact ⟨True.intro,(testSpec ..).mp ok⟩
      next => cases h
    · intro h
      have yes := (testSpec c (load b)).mpr h.2
      exact ⟨b,by rw [serial,yes]; rfl⟩
  | cons x xs ih =>
    constructor
    · rintro ⟨t,h⟩
      obtain ⟨first,later⟩ := splitRun h
      obtain ⟨fresh,all⟩ := (ih (x :: b)).mp ⟨t,later⟩
      rw [regroup]
      exact ⟨⟨(inserted.mp first).1,fresh⟩,all⟩
    · intro h
      have all := h.2
      rw [regroup] at all
      have fit : Fits c (load (x :: b)) := fun limit m => underLeft (all limit m)
      have take : insert c b x = some (x :: b) := inserted.mpr ⟨h.1.1,fit,rfl⟩
      obtain ⟨out,done⟩ := (ih (x :: b)).mpr ⟨h.1.2,all⟩
      exact ⟨out,by rw [serial,take]; exact done⟩

private theorem retained {c : Caps} {b xs t : List Posting}
    (h : serial c b xs = some t) :
    load t = add (load b) (load xs) ∧ (∀ p ∈ b, p ∈ t) ∧ (∀ p ∈ xs, p ∈ t) := by
  induction xs generalizing b with
  | nil =>
    rw [serial] at h
    split at h
    next =>
      cases h
      exact ⟨rfl,fun _ m => m,fun _ m => by cases m⟩
    next => cases h
  | cons x xs ih =>
    obtain ⟨eq,prior,rest⟩ := ih (splitRun h).2
    rw [regroup]
    refine ⟨eq,fun p m => prior p (.tail x m),?_⟩
    intro p m
    cases m with
    | head => exact prior x (.head _)
    | tail _ found => exact rest p found

private theorem duplicate {p : Posting} {b : List Posting} (m : p ∈ b) (c : Caps) (a : Amount) :
    insert c b ⟨p.key,a⟩ = none := by
  cases fact : insert c b ⟨p.key,a⟩ with
  | none => rfl
  | some t => exact False.elim ((inserted.mp fact).1 p m rfl)

theorem once : LineTargets.once := by
  intro c b xs t h
  obtain ⟨eq,prior,rest⟩ := retained h
  have fits := ((batchExactly c b xs).mp ⟨t,h⟩).2
  rw [← eq] at fits
  exact ⟨eq,fits,fun p m => duplicate (prior p m) c,fun p m => duplicate (rest p m) c⟩

private theorem secondFails {c : Caps} {b t : List Posting} {x y : Posting}
    (hx : insert c b x = some t)
    (over : ¬ Fits c (add (load b) (add x.value y.value))) :
    insert c t y = none := by
  obtain ⟨_,_,rfl⟩ := inserted.mp hx
  cases h : insert c (x :: b) y with
  | none => rfl
  | some out =>
    have ok := (inserted.mp h).2.1
    change Fits c (add y.value (add x.value (load b))) at ok
    rw [comm y.value,comm x.value,assoc] at ok
    exact False.elim (over ok)

theorem staleSnapshots : LineTargets.staleSnapshots := by
  intro c b x y bx byy hx hy over
  refine ⟨secondFails hx over,secondFails hy ?_⟩
  rw [comm y.value x.value]
  exact over

theorem actualFork : LineTargets.actualFork := by
  let c : Caps := ⟨⟨5,11⟩,[]⟩
  let b : List Posting := [⟨1,⟨1,3⟩⟩]
  let x : Posting := ⟨2,⟨4,8⟩⟩
  let y : Posting := ⟨3,⟨1,2⟩⟩
  refine ⟨c,b,x,y,x :: b,y :: b,?_,?_, Nat.succ_pos _,Nat.succ_pos _,
            Nat.succ_pos _,Nat.succ_pos _,rfl,rfl,?_⟩
  · intro h
    unfold b at h
    cases h
  · exact Nat.ne_of_lt (Nat.lt_succ_self 2)
  · exact fun h => Nat.not_succ_le_self 5 (h c.first (.head _)).1

end LineProofs
