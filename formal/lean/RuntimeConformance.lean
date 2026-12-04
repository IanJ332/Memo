import Pilot

open Lean

deriving instance FromJson for Memo.DispatchCheck

structure RuntimeCheck where
  dispatch : List Memo.DispatchCheck
  traces : List (List String)
  deriving FromJson

def ledgerAction : String → Except String Memo.LedgerAction
  | "claim" => .ok .claim
  | "IN_FLIGHT" => .ok (.mark .inFlight)
  | "ATTEMPTED_OR_AMBIGUOUS" => .ok (.mark .ambiguous)
  | "PRE_SEND_FAILED" => .ok (.mark .preSendFailed)
  | "COMPLETE" => .ok (.mark .complete)
  | "FAILED" => .ok (.mark .failed)
  | other => .error s!"Unknown action {other}"

def stateName : Memo.AttemptState → String
  | .inFlight => "IN_FLIGHT"
  | .ambiguous => "ATTEMPTED_OR_AMBIGUOUS"
  | .preSendFailed => "PRE_SEND_FAILED"
  | .complete => "COMPLETE"
  | .failed => "FAILED"

def states (state : Option Memo.AttemptState) : List Memo.LedgerAction → List (Option String)
  | [] => []
  | action :: rest =>
    let next := Memo.transition state action
    next.map stateName :: states next rest

def main : IO Unit := do
  let input ← IO.FS.Stream.readToEnd (← IO.getStdin)
  match Json.parse input >>= fromJson? (α := RuntimeCheck) with
  | .error error => throw (IO.userError error)
  | .ok checks =>
    match checks.traces.mapM (List.mapM ledgerAction) with
    | .error error => throw (IO.userError error)
    | .ok traces =>
      (← IO.getStdout).putStrLn (Json.mkObj [
        ("dispatch", toJson (checks.dispatch.map Memo.mayDeliver)),
        ("traces", toJson (traces.map (states none)))
      ]).compress
