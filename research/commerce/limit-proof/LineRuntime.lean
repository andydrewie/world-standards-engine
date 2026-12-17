import LineModel

/- Trusted test vectors only, normalized into ordered per-movement event streams.
   Monetary values are allocation values. Parse failure is distinct from an invalid transition. -/
open Line

private def amount (u v : String) : Option Amount := do
  let a ← u.toNat?
  let b ← v.toNat?
  guard (a > 0 && b > 0)
  return ⟨a,b⟩

private def ceiling (s : String) : Option Amount := do
  let [u,v] := s.splitOn "." | none
  amount u v

private def posting (s : String) : Option Posting := do
  let [i,u,v] := s.splitOn "." | none
  return ⟨← i.toNat?,← amount u v⟩

private def readKind : String → Option Kind
  | "r" => some .reserve
  | "s" => some .ship
  | "c" => some .cancel
  | "b" => some .sendBack
  | _ => none

private def history : List String → Option (List Change)
  | [] => some []
  | k :: u :: v :: rest => do
    let e : Change := ⟨← readKind k,← amount u v⟩
    return e :: (← history rest)
  | _ => none

private def group (s : String) : Option (Nat × List Change) := do
  let i :: tail := s.splitOn "." | none
  return (← i.toNat?,← history tail)

private def evaluateMove (h : Nat × List Change) : Option (Nat × Flow) := do
  let e :: es := h.2 | none
  let f ← match e.kind with
    | .reserve => finish (start e.value false) es
    | .ship => finish (start e.value true) es
    | _ => none
  return (h.1,f)

private def pair (v : Amount) : String := s!"{v.units}.{v.cents}"

private def describe (x : Nat × Flow) : String :=
  let s := x.2
  String.intercalate "." [toString x.1, pair s.held,pair s.sent,pair s.back,pair s.released]

private def flag (b : Bool) : String := if b then "1" else "0"

private def score (line : String) : Option String := do
  let [cs,logs,asks] := line.splitOn "|" | none
  let l :: ls ← (cs.splitOn ",").mapM ceiling | none
  let c : Caps := ⟨l,ls⟩
  let batch ← (asks.splitOn ",").mapM posting
  let histories ← if logs == "-" then some [] else (logs.splitOn ",").mapM group
  let some values := histories.mapM evaluateMove | return "invalid"
  let b := values.map (fun x => Posting.mk x.1 (charge x.2))
  let before := load b
  let demand := load batch
  let joint := add before demand
  let admitted := (serial c b batch).map (fun result => pair (load result))
  let single := String.join (batch.map (fun e => flag (test c (add before e.value))))
  return String.intercalate "|" [pair before,pair demand,pair (bound c),
    ((room c before).map pair).getD "-",flag (test c joint),admitted.getD "-",single,
    String.intercalate "," (values.map describe)]

def main : IO UInt32 := do
  let input ← IO.getStdin
  repeat
    let raw ← input.getLine
    if raw.isEmpty then break
    let some report := score raw.trim | return 2
    IO.println report
  return 0
