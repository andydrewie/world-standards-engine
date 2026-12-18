import CapitalModel

/- Local test bridge over reviewed, synthetic C / H / T rows only.
   C prints the maximum and the actual split produced by the model.
   H sends whole prefixes to two binary classifiers in one batch.
   T compares three routes on a legitimate/adverse pair. -/
open Wse.Capital Wse.Observation

private def showCap : Option Nat → String
  | some n => toString n
  | none => "-"

private def parseCap (s : String) : Option (Option Nat) :=
  if s == "-" then some none else s.toNat?.map some

private def capital (fields : List String) : Option String := do
  let [a, b, cash, gross, f, s, pool] := fields | none
  let x ← a.toNat?
  let y ← b.toNat?
  let c : Limits := ⟨← cash.toInt?, ← gross.toInt?, ← f.toNat?, ← s.toNat?, ← parseCap pool⟩
  let cap := maximum c
  let rest := otherAfterWarehouse c x
  let capable := rest.any (fun n => y ≤ n)
  let witness := cap.map (splitAt c)
  return String.intercalate " " [
    "C", if capable then "supported" else "block", toString (x + y), toString (ceiling c),
    showCap cap, showCap rest, showCap (witness.map Prod.fst), showCap (witness.map Prod.snd)]

private abbrev Case := List String × Bool

private def hist (fields : List String) : Option (Case × Case) := do
  let [l, r] := fields | none
  return ((l.splitOn ",", false), (r.splitOn ",", true))

private def summary (pairs : List (Case × Case)) : String :=
  let rate := fun (classify : List String → Bool) =>
    toString (errors Prod.fst Prod.snd classify pairs)
  String.intercalate " " ["H", toString pairs.length,
    rate (fun trace => trace.length % 2 == 1), rate (fun trace => trace.contains "changed")]

private def triage (fields : List String) : Option String := do
  let [i, m] := fields | none
  let interruption ← i.toNat?
  let miss ← m.toNat?
  let cost := fun route =>
    toString (penalty interruption miss false route + penalty interruption miss true route)
  return String.intercalate " " ["T", cost .hold, cost .seek, cost .refer]

def main : IO UInt32 := do
  let input ← IO.getStdin
  let mut histories := []
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match line.trim.splitOn " " with
    | "C" :: rest =>
      let some answer := capital rest | return 2
      IO.println answer
    | "T" :: rest =>
      let some answer := triage rest | return 2
      IO.println answer
    | "H" :: rest =>
      let some pair := hist rest | return 2
      histories := pair :: histories
    | _ => return 2
  if !histories.isEmpty then IO.println (summary histories.reverse)
  return 0
