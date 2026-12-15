import Wse.Treasury

private def flag : String → Option Bool
  | "true" => some true
  | "false" => some false
  | _ => none

def main (args : List String) : IO UInt32 := do
  match args.mapM flag with
  | some [historical, blocked, incomplete] =>
    IO.println (Wse.Treasury.handoff historical blocked incomplete)
    return 0
  | _ =>
    IO.eprintln "error: expected three boolean flags"
    return 2
