/- Reviewed, normalized movements on one fictional line. Whole units and USD cents.
   No authority to commit, evidence extraction, timestamps or concurrency implementation. -/
namespace Line

structure Amount where
  units : Nat
  cents : Nat

def zero : Amount := ⟨0,0⟩
def add (a b : Amount) : Amount := ⟨a.units + b.units, a.cents + b.cents⟩
def sub (a b : Amount) : Amount := ⟨a.units - b.units, a.cents - b.cents⟩
def meet (a b : Amount) : Amount := ⟨min a.units b.units, min a.cents b.cents⟩
abbrev Under (a b : Amount) : Prop := a.units ≤ b.units ∧ a.cents ≤ b.cents

/-- At least one ceiling. Different instruments can bind the two dimensions. -/
structure Caps where
  first : Amount
  others : List Amount

def tight (a : Amount) : List Amount → Amount
  | [] => a
  | x :: xs => meet a (tight x xs)

def bound (c : Caps) : Amount := tight c.first c.others

/-- Independent specification, directly against every line. -/
def Fits (c : Caps) (a : Amount) : Prop :=
  ∀ limit ∈ c.first :: c.others, Under a limit

def test (c : Caps) (a : Amount) : Bool :=
  if Under a (bound c) then true else false

/-- Deficit on either dimension is distinct from a known zero balance. -/
def room (c : Caps) (used : Amount) : Option Amount :=
  if Under used (bound c) then some (sub (bound c) used) else none

/-- One already identified movement. The first event is reserve or direct shipment.
    Released is an audit counter. Shipment stays charged even after physical return. -/
structure Flow where
  opening : Amount
  held : Amount
  sent : Amount
  back : Amount
  released : Amount

inductive Kind where
  | reserve | ship | cancel | sendBack

structure Change where
  kind : Kind
  value : Amount

def start (value : Amount) (direct : Bool) : Flow :=
  if direct then ⟨value,zero,value,zero,zero⟩ else ⟨value,value,zero,zero,zero⟩

def charge (s : Flow) : Amount := add s.held s.sent

def Sound (s : Flow) : Prop :=
  add (charge s) s.released = s.opening ∧ Under s.back s.sent

abbrev RateOK (s : Flow) (x : Amount) : Prop :=
  0 < x.units ∧ 0 < x.cents ∧ s.opening.units * x.cents = s.opening.cents * x.units

/-- A new reserve on an already opened identifier is never a follow-up event. -/
def step (s : Flow) (e : Change) : Option Flow :=
  if RateOK s e.value then
    match e.kind with
    | .reserve => none
    | .ship =>
      if Under e.value s.held then
        some { s with held := sub s.held e.value, sent := add s.sent e.value }
      else none
    | .cancel =>
      if e.value.units = s.held.units ∧ e.value.cents = s.held.cents then
        some { s with held := zero, released := add s.released e.value }
      else none
    | .sendBack =>
      if Under (add s.back e.value) s.sent then
        some { s with back := add s.back e.value }
      else none
  else none

def finish (s : Flow) : List Change → Option Flow
  | [] => some s
  | e :: es => match step s e with
    | none => none
    | some t => finish t es

/-- The trusted grouping supplies one charge per previously used identifier.
    A fully cancelled identifier stays in the book with zero charge. -/
structure Posting where
  key : Nat
  value : Amount

def load : List Posting → Amount
  | [] => zero
  | x :: xs => add x.value (load xs)

def seen (key : Nat) : List Posting → Bool
  | [] => false
  | x :: xs => if key = x.key then true else seen key xs

/-- Independent identity predicate on prior records plus the earlier requests. -/
def Fresh (book : List Posting) : List Posting → Prop
  | [] => True
  | x :: xs => (∀ item ∈ book, x.key ≠ item.key) ∧ Fresh (x :: book) xs

/-- Hypothetical guarded state transition. The merchant tool has no such write. -/
def insert (c : Caps) (book : List Posting) (x : Posting) : Option (List Posting) :=
  if seen x.key book then none
  else if test c (load (x :: book)) then some (x :: book) else none

/-- Check and thread the new book at each step, returning no partial prefix on failure. -/
def serial (c : Caps) (book : List Posting) : List Posting → Option (List Posting)
  | [] => if test c (load book) then some book else none
  | x :: xs => match insert c book x with
    | none => none
    | some b => serial c b xs

end Line
