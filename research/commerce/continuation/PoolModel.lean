/- A service claim for one capacity slice, a fixed account group and a closed
   interval. The trace records *changes in whether any outside account has
   capacity*, plus admissions even if another such account already had it.
   Release clears the last such account. A wait leaves the state unchanged.
   This ontology is a premise about a record, not about an actual provider. -/
namespace Pool

inductive Event where
  | launch | attach | other | clear | wait
  deriving BEq, DecidableEq, Repr

inductive Claim where
  | present | absent | unknown
  deriving BEq, DecidableEq, Repr

inductive Answer where
  | confirmed | exception | unknown
  deriving BEq, DecidableEq, Repr

structure Statement where
  access : Claim
  opening : Claim
  launches : Claim
  attachments : Claim
  other : Claim
  closing : Claim
  deriving Repr

def step (occupied : Bool) : Event → Bool
  | .wait => occupied
  | .clear => false
  | .launch | .attach | .other => true

def closing (b : Bool) (xs : List Event) : Bool := xs.foldl step b

/-- Existence of outside service at an instant, including each endpoint. -/
def served (b : Bool) : List Event → Bool
  | [] => b
  | e :: xs => b || served (step b e) xs

def admits (c : Claim) (fact : Bool) : Prop :=
  match c with
  | .unknown => True
  | .absent => fact = false
  | .present => fact = true

/-- Technical ability to launch is a claim about a different proposition.
    Do not assume that a technical or contractual restriction was obeyed. -/
def Fits (s : Statement) (b : Bool) (xs : List Event) : Prop :=
  admits s.opening b ∧
  admits s.launches (xs.contains Event.launch) ∧
  admits s.attachments (xs.contains Event.attach) ∧
  admits s.other (xs.contains Event.other) ∧
  admits s.closing (closing b xs)

def reported (s : Statement) : Bool :=
  [s.opening,s.launches,s.attachments,s.other,s.closing].contains Claim.present

def complete (s : Statement) : Bool :=
  [s.opening,s.launches,s.attachments,s.other].all (· == Claim.absent)

def assess (s : Statement) : Answer :=
  if reported s then .exception else if complete s then .confirmed else .unknown

end Pool
