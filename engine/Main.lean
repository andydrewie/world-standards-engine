import Wse.CapWire
import Wse.StrictJson

open Lean Wse

def readInputText : List String → IO String
  | [] => do (← IO.getStdin).readToEnd
  | [file] => IO.FS.readFile file
  | _ => throw (IO.userError "usage: wse-eval [--gdpr-cap] [input.json]")

def main (args : List String) : IO UInt32 := do
  try
    let (mode, files) := match args with
      | "--gdpr-cap" :: rest => (CapWire.run, rest)
      | other => (fun object => Wire.run <$> Wire.readInput object, other)
    let text ← readInputText files
    match StrictJson.parse text >>= mode with
    | .ok output =>
      IO.println output.compress
      pure 0
    | .error error =>
      IO.eprintln s!"error: {error}"
      pure 2
  catch error =>
    IO.eprintln s!"error: {error}"
    pure 2
