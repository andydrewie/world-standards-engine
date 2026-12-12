import Wse.Semantics

namespace Wse.Board

-- Period is the intended business interval, not the day the record arrived.
-- The bridge assigns an explicit scope for the activity, option and requirement.
structure Binding where
  entity : String
  site : String
  period : String
  scope : String
  deriving DecidableEq

structure Event where
  subject : Binding
  recorded : String
  claim : Option Truth  -- none withdraws this stream

structure Group where
  id : String
  expected : Binding
  records : List Event

structure Finding where
  state : Truth
  fit : String

-- A group is a replacement stream. First apply the inclusive knowledge cutoff.
-- Retain all claims at the latest visible date, even if their bindings are wrong.
-- Filtering by binding first could revive an earlier, superseded approval.
def latest (cutoff : String) (records : List Event) : List Event :=
  let visible := records.filter (fun r => decide (r.recorded ≤ cutoff))
  visible.filter fun r => visible.all fun s => decide (s.recorded ≤ r.recorded)

def classify (b : Binding) (current : List Event) : Finding :=
  if current.isEmpty then ⟨.unknown, "missing"⟩
  else if current.any (·.subject.entity != b.entity) then ⟨.unknown, "wrong-entity"⟩
  else if current.any (·.subject.site != b.site) then ⟨.unknown, "wrong-site"⟩
  else if current.any (·.subject.period != b.period) then ⟨.unknown, "wrong-period"⟩
  else if current.any (·.subject.scope != b.scope) then ⟨.unknown, "wrong-scope"⟩
  else if current.any (·.claim.isNone) then ⟨.unknown, "withdrawn"⟩
  else if current.any (·.claim == some .conflict) ||
      (current.any (·.claim == some .yes) && current.any (·.claim == some .no)) then
    ⟨.conflict, "conflict"⟩
  else if current.all (·.claim == some .yes) then ⟨.yes, "matched"⟩
  else if current.all (·.claim == some .no) then ⟨.no, "matched"⟩
  else ⟨.unknown, "unknown"⟩

def assess (cutoff : String) (g : Group) : Finding :=
  classify g.expected (latest cutoff g.records)

inductive Vote where
  | none | conditional | approved | declined | deferred

-- The simulator has no path to an authenticated external grant.
def permission (vote : Vote) (authorityConfirmed : Bool) : Bool :=
  match vote with
  | .approved => authorityConfirmed
  | _ => false

def simulatedPermission (vote : Vote) : Bool := permission vote false

end Wse.Board
