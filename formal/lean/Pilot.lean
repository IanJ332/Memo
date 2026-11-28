/- SPDX-License-Identifier: MIT -/
import Lean

namespace Memo

structure Scope where
  issuer : String
  subject : String
  project : String
  deriving DecidableEq, Lean.FromJson

structure Record where
  recordId : String
  scope : Scope
  operational : Bool
  content : String
  revision : Int
  digest : String
  deriving Lean.FromJson

structure Source where
  content : String
  revision : Int
  deriving Lean.FromJson

structure Confirmation where
  recordId : String
  event : String
  revision : Int
  digest : String
  deriving Lean.FromJson

structure Association where
  recordId : String
  scope : Scope
  event : String
  status : String
  hostRevision : Int
  source : Option Source
  confirmation : Option Confirmation
  deriving Lean.FromJson

inductive Decision where
  | reference | current | revoked | superseded
  | scopeMismatch | missing | conflict | contentMismatch
  deriving DecidableEq

def Decision.codes : Decision → String × String
  | .reference => ("REFERENCE", "ORDINARY_CONTEXT_RETAINED")
  | .current => ("CURRENT", "EXACT_CURRENT_HOST_BINDING")
  | .revoked => ("INACTIVE", "HOST_REVOKED")
  | .superseded => ("INACTIVE", "HOST_SUPERSEDED")
  | .scopeMismatch => ("UNKNOWN", "HOST_SCOPE_MISMATCH")
  | .missing => ("UNKNOWN", "HOST_ASSOCIATION_MISSING")
  | .conflict => ("UNKNOWN", "HOST_ASSOCIATION_CONFLICT")
  | .contentMismatch => ("UNKNOWN", "HOST_CONTENT_MISMATCH")

def Decision.channel : Decision → Option String
  | .current => some "operational"
  | .reference => some "reference"
  | _ => none

def sameRecord (r : Record) (rows : List Association) : List Association :=
  rows.filter fun a => decide (a.recordId = r.recordId)

def exactRows (r : Record) (rows : List Association) : List Association :=
  (sameRecord r rows).filter fun a => decide (a.scope = r.scope)

def currentRows (r : Record) (rows : List Association) : List Association :=
  (exactRows r rows).filter fun a => decide (a.status = "CURRENT")

def binding (r : Record) (a : Association) : Decision :=
  match a.source, a.confirmation with
  | some s, some c =>
    if s.revision = a.hostRevision ∧ c.recordId = r.recordId ∧ c.event = a.event then
      if s.content = r.content ∧ c.revision = r.revision ∧ c.digest = r.digest then
        .current
      else .contentMismatch
    else .missing
  | _, _ => .missing

def noCurrent (r : Record) (rows : List Association) : Decision :=
  match (exactRows r rows).getLast? with
  | none => if (sameRecord r rows).isEmpty then .missing else .scopeMismatch
  | some a =>
    if a.status = "REVOKED" then .revoked
    else if a.status = "SUPERSEDED" then .superseded else .missing

def classify (r : Record) (rows : List Association) : Decision :=
  if r.operational = false then .reference
  else match currentRows r rows with
    | [] => noCurrent r rows
    | [a] => binding r a
    | _ :: _ :: _ => .conflict

private theorem noCurrent_excludes_current (r : Record) (rows : List Association) :
    noCurrent r rows ≠ .current := by
  unfold noCurrent
  split
  · split <;> simp
  · split
    · simp
    · split <;> simp

private theorem binding_current_iff (r : Record) (a : Association) :
    binding r a = .current ↔
      ∃ s c, a.source = some s ∧ a.confirmation = some c ∧
        (s.revision = a.hostRevision ∧ c.recordId = r.recordId ∧ c.event = a.event) ∧
        s.content = r.content ∧ c.revision = r.revision ∧ c.digest = r.digest := by
  unfold binding
  cases a.source <;> cases a.confirmation <;> simp
  split
  · split <;> simp [*]
  · simp [*]

theorem current_iff_exact_host_binding (r : Record) (rows : List Association) :
    classify r rows = .current ↔
      r.operational = true ∧ ∃ a s c,
        currentRows r rows = [a] ∧ a ∈ rows ∧ a.recordId = r.recordId ∧
        a.scope = r.scope ∧ a.status = "CURRENT" ∧
        a.source = some s ∧ a.confirmation = some c ∧
        (s.revision = a.hostRevision ∧ c.recordId = r.recordId ∧ c.event = a.event) ∧
        s.content = r.content ∧ c.revision = r.revision ∧ c.digest = r.digest := by
  cases hr : r.operational
  · simp [classify, hr]
  · cases hs : currentRows r rows with
    | nil => simp [classify, hr, hs, noCurrent_excludes_current]
    | cons a rest =>
      cases rest with
      | nil =>
        have ha : a ∈ currentRows r rows := by simp [hs]
        simp only [currentRows, exactRows, sameRecord, List.mem_filter, decide_eq_true_eq] at ha
        simp [classify, hr, hs, binding_current_iff, ha.1.1.1, ha.1.1.2, ha.1.2, ha.2]
      | cons b rest => simp [classify, hr, hs]

theorem reference_remains_visible (r : Record) (rows : List Association)
    (h : r.operational = false) :
    classify r rows = .reference ∧ (classify r rows).channel = some "reference" := by
  simp [classify, h, Decision.channel]

theorem operational_channel_requires_current (r : Record) (rows : List Association) :
    (classify r rows).channel = some "operational" ↔ classify r rows = .current := by
  cases classify r rows <;> decide

-- Concrete witnesses for a current binding, an inactive binding and a conflict.
private def fixtureScope : Scope := ⟨"issuer", "subject", "project"⟩
private def note : Record := ⟨"id", fixtureScope, true, "6162", 2, "digest"⟩
private def approved : Association :=
  ⟨"id", fixtureScope, "event", "CURRENT", 3,
    some ⟨"6162", 3⟩, some ⟨"id", "event", 2, "digest"⟩⟩

theorem current_witness : classify note [approved] = .current := by decide

theorem rejected_witnesses :
    classify note [{ approved with status := "REVOKED" }] = .revoked ∧
    classify note [{ approved with status := "SUPERSEDED" }] = .superseded ∧
    classify note [approved, approved] = .conflict ∧
    classify { note with content := "6364" } [approved] = .contentMismatch := by decide

#print axioms current_iff_exact_host_binding
#print axioms reference_remains_visible
#print axioms operational_channel_requires_current
#print axioms current_witness
#print axioms rejected_witnesses

-- The mandatory dispatcher path evaluates one guarded policy snapshot.
structure DispatchCheck where
  sessionLive : Bool
  knownTool : Bool
  validArguments : Bool
  knownProject : Bool
  principalAllowed : Bool
  recipient : String
  recipients : List String
  extensionsApprove : Bool
  policyRevision : Option Nat
  snapshotRevision : Nat
  sessionAtDelivery : Bool

def gateChecks (d : DispatchCheck) : Bool :=
  d.sessionLive && d.knownTool && d.validArguments && d.knownProject &&
    d.principalAllowed && d.recipients.contains d.recipient && d.extensionsApprove

def gateRevision (d : DispatchCheck) : Option Nat :=
  if gateChecks d then d.policyRevision else none

def mayDeliver (d : DispatchCheck) : Bool :=
  match gateRevision d with
  | none => false
  | some revision => d.sessionAtDelivery && (revision == d.snapshotRevision)

def currentHostAuthorization (d : DispatchCheck) : Prop :=
  d.sessionLive = true ∧ d.knownTool = true ∧ d.validArguments = true ∧
  d.knownProject = true ∧ d.principalAllowed = true ∧ d.recipient ∈ d.recipients ∧
  d.extensionsApprove = true ∧ d.sessionAtDelivery = true ∧
  d.policyRevision = some d.snapshotRevision

theorem delivery_requires_current_host_authorization (d : DispatchCheck)
    (allowed : mayDeliver d = true) : currentHostAuthorization d := by
  cases gate : gateChecks d with
  | false => simp [mayDeliver, gateRevision, gate] at allowed
  | true =>
    cases revision : d.policyRevision with
    | none => simp [mayDeliver, gateRevision, gate, revision] at allowed
    | some n =>
      simp [mayDeliver, gateRevision, gate, revision, Bool.and_eq_true] at allowed
      simp only [gateChecks, Bool.and_eq_true, List.contains_iff_mem] at gate
      obtain ⟨⟨⟨⟨⟨⟨live, tool⟩, args⟩, project⟩, principal⟩, recipient⟩, extensions⟩ := gate
      exact ⟨live, tool, args, project, principal, recipient, extensions,
        allowed.1, by simpa only [allowed.2] using revision⟩

#print axioms delivery_requires_current_host_authorization

-- A native compatibility cell has one durable claim and a mutable attempt label.
inductive AttemptState where
  | inFlight | ambiguous | preSendFailed | complete | failed

inductive LedgerAction where
  | claim
  | mark (state : AttemptState)

def transition : Option AttemptState → LedgerAction → Option AttemptState
  | none, .claim => some .inFlight
  | some _, .mark state => some state
  | state, _ => state

theorem reservation_stays_consumed (actions : List LedgerAction)
    (state : Option AttemptState) (consumed : state ≠ none) :
    actions.foldl transition state ≠ none := by
  induction actions generalizing state with
  | nil => exact consumed
  | cons action rest ih =>
    apply ih
    cases state with
    | none => exact False.elim (consumed rfl)
    | some previous => cases action <;> simp [transition]

theorem failed_attempt_cannot_be_reclaimed :
    [.claim, .mark .preSendFailed, .claim].foldl transition none = some .preSendFailed := by
  rfl

#print axioms reservation_stays_consumed
#print axioms failed_attempt_cannot_be_reclaimed

structure Check where
  record : Record
  rows : List Association
  deriving Lean.FromJson

def Check.decision (input : Check) : Lean.Json :=
  let decision := classify input.record input.rows
  Lean.Json.mkObj [
    ("record_id", Lean.toJson input.record.recordId),
    ("classification", Lean.toJson decision.codes.1),
    ("reason", Lean.toJson decision.codes.2),
    ("channel", Lean.toJson decision.channel)
  ]

end Memo

def main : IO Unit := do
  let stdin ← IO.getStdin
  let output ← IO.getStdout
  let input ← stdin.readToEnd
  match Lean.Json.parse input >>= Lean.fromJson? (α := List Memo.Check) with
  | .error error => throw (IO.userError error)
  | .ok checks => output.putStrLn (Lean.toJson (checks.map Memo.Check.decision)).compress
