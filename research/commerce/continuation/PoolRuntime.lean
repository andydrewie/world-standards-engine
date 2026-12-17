import PoolModel
open Pool

private def code : Char → Option Claim
  | 'y' => some .present
  | 'n' => some .absent
  | '?' => some .unknown
  | _ => none

private def run (t : String) : String := Id.run do
  let some [a,b,c,d,e,f] := t.toList.mapM code | return "invalid"
  return match assess ⟨a,b,c,d,e,f⟩ with
    | .confirmed => "confirmed"
    | .exception => "exception"
    | .unknown => "unknown"

def main : IO Unit := do
  let stdin ← IO.getStdin
  repeat
    let line ← stdin.getLine
    if line.isEmpty then break
    IO.println (run (if line.endsWith "\n" then line.dropRight 1 else line))
