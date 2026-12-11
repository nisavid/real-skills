---
name: issue-composition
description: "The composition contract for issue-tracker state: which workflow owns each classification axis, which tracker holds the authority for each fact, and how to change one axis without disturbing the others. Use before a skill writes a classification, native status, relation, or issue body on an issue tracker, or when someone asks how these classifications combine."
---

# Issue Composition

Several workflows write to the same issues. This contract lets them compose: each changes only what it owns and leaves the rest as it found it. Load it before writing a classification, a native status, a relation, or an issue body. Invocation grants no tracker authority; the calling workflow's request and governing instructions still decide whether a write may happen.

The project's tracker instructions, reached through its `AGENTS.md` or `CLAUDE.md` pointer, hold the project's policy: which tracker is the authority for each fact, which combinations of axes it permits, and how its labels and native statuses map to the values below. A skill's own label guidance never overrides that policy.

When the tracker instructions state no rule for a question this contract asks, because they have no Tracker policy section or the section is silent on it, first read the project's existing tracker docs for a stated rule and follow it. Where they state nothing, use the setup template's defaults, which make the chosen tracker the authority for every fact it can represent and forbid no combination. Say so in the output, and point to the `setup-matt-pocock-skills` skill. Stop only if the existing docs contradict the action being taken. A fact the chosen tracker cannot represent, such as a mirror's native lifecycle status, has no default authority: leave it as the mirror holds it, and say so.

## Axes

An issue carries only the axes that apply to it. An incoming issue may still be awaiting classification.

| Axis | Values | On one issue | Owning workflow |
| --- | --- | --- | --- |
| Work kind | The project's category roles, such as `bug` and `enhancement` | One applicable value on a triaged issue | `triage` |
| Triage state | `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`, or the tracker's native equivalent | One value on a triaged issue | `triage` |
| Map structure | A map, or not | Applies or does not | `wayfinder` |
| Decision type | The ticket types `wayfinder` defines | None or one | `wayfinder` |

- Map structure and decision type can coexist on one issue, and a bug can also be a map. Wayfinder's promotion rule decides when a map keeps its decision type.
- Owning triage state does not confer ownership of the issue's whole lifecycle. A tracker can use one field for several stages of work: a native intake state such as Linear's Triage is the triage state, while later lifecycle states such as In Progress or Done are not. Preserve later lifecycle states during unrelated edits, including a change of map classification. An authorized rejection can still perform the project's prescribed closure transition.
- Claims, blockers, parent membership, holds, and authority are not axes. No workflow changes them as a side effect of writing an axis.

## Ownership

Each axis has one owning workflow, and a skill changes only an axis it owns.

- **Initial values.** A workflow that creates an issue may initialize an axis it does not own when its own instructions provide for that write, the issue meets the criteria for the value, and project policy permits it.
- **Steps of a larger instruction.** The owning workflow may be one step in a larger instruction, such as "file this and dispatch it". Each authorized step applies the properties and relations it owns. An earlier step carries forward every supplied input that a later step, instructed or implied and properly assigned, can apply: the parent, blockers, recipient, and the rest. A step that cannot set a field itself passes it on; it neither drops it nor rejects the whole request.
- **One value per axis.** A tracker may not enforce one value per axis; GitHub does not. The owning workflow keeps its own axis to one value. When an issue carries a genuine conflict on that axis, surface it to the maintainer and pause the affected change.
- **Forbidden combinations.** When project policy forbids the combination an operation would create, write nothing and return the conflict to the policy's owner.

## Authority and projection

- Project policy names the tracker that is the **authority** for each fact. Read and write a fact at its authority, and compute eligibility from the authoritative blocker.
- A copy of a fact in another tracker is a **projection**. A relation missing from a projection is a projection gap. If the authoritative blocker cannot be checked, eligibility is unknown, not clear.
- Leave a valid projected copy alone. If the authoritative value is wrong, handle it at the authority under that tracker's policy. A valid `needs-triage` label copied into Linear beside native Triage still represents one intake state.
- Where a tracker's native intake state holds the triage state, as Linear's Triage does when Linear owns intake, it is sufficient: no skill adds a `needs-triage` label to represent it.
- Where people rely on a projection's view of blockers, project policy may assign a workflow to copy that edge there and verify it.
- A tracker can own a native lifecycle field that the other does not represent. Policy names its authority like any other fact's.

## Writing an axis

1. Read the affected fields from their authoritative tracker.
2. Add or remove only the values this operation owns, one value per write. Never use a write that replaces the whole label set.
3. Read back, and compare with the before-read.

When the basis of the decision changes:

- **Stop and reassess.** If the operation's own axis changed after the decision, drop the pending write and reassess from the new state. If `needs-triage` became `wontfix`, a pending `ready-for-agent` write is dropped.
- **Already done.** If someone already made the intended change and its basis still holds, the operation is done.
- **Interrupted.** If a two-step label change was interrupted, inspect the actual labels before retrying.
- **The remaining window.** A re-read still leaves a window before the write. For ordinary skill-driven label edits, use narrow writes, read back, reassess when the basis changes, and record the race that remains between checking and writing.
- **A known competing writer.** If a known competing writer could invalidate this particular edit and an overwrite would be unacceptable, defer the edit until the writers can coordinate.

This contract adds no lock, adapter, or service.

## Legacy local Markdown headers

A caller may describe a raw header or ask about a possible meaning when invoking this skill. Apply the rule below before using the header to decide or report triage state or eligibility, or to change tracker state. Read the project’s tracker schema and triage-state mapping. Inspect plain or bold fields in the ticket header. Ignore examples in the question, answer, and comments. A mapped triage value in `Status:` or `**Status:**` is triage state even in read-only discovery. In `Status:`, `claimed` and `resolved` are lifecycle values. A blank or missing status follows the project’s open-ticket convention. An unmapped nonblank value needs clarification.

When fields repeat, values conflict, or a value is unknown, report the affected fields. Hold an operation that depends on interpreting them or risks changing them. A separately authorized release of a uniquely established claim belonging to this session can still remove just that claim. Preserve unrelated ambiguous triage headers byte for byte. If ownership or the claim line itself is uncertain, leave it in place.

- **Separate fields.** Before an authorized triage change or a Wayfinder operation would write the status of a ticket carrying legacy triage, move that value into the triage header named by the project. The standard template names it `Triage:`. If the governing schema does not establish a destination, hold the migration. Rename the legacy header in place if the destination is absent. For example, with the standard template, rename `**Status:** queued-agent` to `**Triage:** queued-agent` by replacing only the field name. If it is blank, fill the existing header in its current format; if it already holds the same value, keep it. In both cases remove the redundant legacy header. Preserve the state, label formatting, and unrelated bytes. Read-only discovery makes no edits.
- **Project-owned shared field.** Where policy still stores triage in `Status:`, triage may apply its permitted transitions there. Hold a lifecycle write that would displace a triage state or leave it in an unsupported field. Preserve an occupied claim or resolution on a triage write. Moving or removing a redundant header requires authority for that edit.
- **Check the proposed operation.** When checking a blocking edge, interpret the prerequisite’s headers under the same rule, even if the prerequisite is outside the candidates for claim. Count it as resolved only when its lifecycle state is clear. An unknown or ambiguous lifecycle keeps the dependent blocked. A status-and-blocker Frontier scan yields candidates in tracker order. Before reporting a candidate eligible, apply the header check to its prospective claim under the current grant. When migration is forbidden or unavailable, report the child as held outside the actionable frontier, keep its dependents blocked and continue with an eligible independent child. For a closure blocked on migration, stop before its associated answer or map writes.
- **Preserve the operation’s edit limits.** If a one-line Claim or a Resolve that protects the triage line requires migration, first make the separately authorized migration, verify the saved bytes, then reread the ticket and recheck eligibility. Apply the original operation under its own policy. A one-line claim changes only the status line and its line ending. A later release of that claim preserves the migrated state and intervening edits. Without authority for the needed migration, leave the affected records intact.

## Issue bodies

- **One writer per body.** Two writers editing different sections can erase each other's work when both submit the entire body, so the unit is the whole body, not a section. Wayfinder's map-body rule (under The map body) names the editor of a map body, which includes a promoted ticket's body; for a map body, a claim does not.
- **Coordinate the whole cycle.** Coordinate the read, edit, write, and read-back for that issue. Outside a map body, a claim identifies the responsible editor, but it cannot exclude a simultaneous human or sync edit.
- **Without coordination.** Leave the proposed change for the responsible editor, and keep any authoritative blocker where the frontier check reads it.
- **Shared facts.** A fact that several operations write is recorded in native relations, labels, or append-only comments; a body that reflects it, such as a map body, changes only through its responsible editor.
- **Coordination notes.** A coordination note is an append-only comment on an issue that records who is working it and what was checked before work.

## A parent blocked by its own child

A parent is blocked while any child of its own that is a decision ticket or a map is open: it is not picked up, resumed, or resolved. That matters wherever a parent is itself a ticket, such as a promoted ticket or a map inside a larger map. For those children the parent and child relationship is the blocker. It needs no edge and no `Blocked by:` line, and any session records it by adding the child.

- **The native edge.** Where the tracker takes a blocking edge from a parent to its own child, add it for each child whose result the parent needs, and read it back in the intended direction; it shows the wait in the tracker's own view. If the tracker rejects the edge, or the read-back does not show it, a child that is a decision ticket or a map still blocks its parent, and nothing more is needed.
- **Deciding pickup.** Whatever decides what can be picked up, resumed, or resolved counts those children among the parent's blockers, reading each fact at its authority, and reads them again immediately before it records a resolution. If it cannot list them, or cannot verify a child's state, the parent's eligibility is unknown.
- **Ending the wait.** The wait ends when those children are closed. Ruling a child out of scope, or moving it out from under its parent together with any blocker the parent carries on it, is a scoping act for the parent's planning owner, not a way for a session to free the parent.
- **Any other blocker.** A parent can also wait for a ticket outside its children, or for a child that is neither a decision ticket nor a map. Record that like any other blocker: by the native edge, or on a tracker without one, as a `Blocked by:` line that the body's editor writes in the parent's body. A session that can do neither does not rely on a comment, which nothing that decides pickup reads. It gives the parent a `task` child for the prerequisite and records the blocker on that child as it creates it.
- **Never the reverse.** A child that is a decision ticket or a map does not wait for its own parent, directly or through other tickets, because each would wait for the other. A decision that needs the parent's decision belongs beside the parent, not under it.

## Linear

Linear has no setup template. When a project uses Linear, as its tracker or as a projection of another, apply this mapping under the project's policy. Where Linear mirrors another tracker, a Linear status whose authority that policy does not name falls under the no-default rule above.

- **Intake.** Native Triage. `needs-info` stays in Triage with its label.
- **Acceptance.** When triage accepts an issue, move it to the team's configured post-triage status and keep `ready-for-agent` or `ready-for-human`. Backlog suits a fully specified fix nobody has selected for work yet; Todo suits a project whose policy puts accepted work directly in that queue. An issue already In Progress or In Review keeps that status when its readiness label changes.
- **Rejection.** An authorized `wontfix` maps to Canceled. Canceled alone does not say why an issue closed, so the closing comment gives the reason, such as a declined request or behavior that already existed. Where Linear mirrors GitHub, the `wontfix` label is written on GitHub and shows in Linear only if the sync carries it.
- **Maps.** A map is a parent issue carrying the map label, with native sub-issues. It is not a Linear project.
- **Labels.** Use flat labels. Separate single-choice label groups, one for decision type and one for the label-based triage states, replace them only after the sync is verified to preserve their meaning: setting, replacing, and clearing a value in each enabled sync direction, and a conflicting pair set on GitHub that Linear must not silently resolve and write back. Keep the map label outside the decision-type group, because a map may still own a decision.
- **Planning-only issues.** A planning-only issue moves out of intake at charting. When Wayfinder creates it directly in Linear, it may initialize it in Backlog if project policy permits. When a sync creates the Linear copy in Triage, the workflow authorized to maintain that copy can make the same transition, after confirming that the copy is still in Triage and is solely planning work. Assessing an existing issue gives Wayfinder no general right to change its status. A bug that is also a map can still need triage.

## Behavior not yet verified

Each unverified tracker behavior gates only the feature that relies on it, which ships on its fallback:

- **A parent blocked by its own child.** The native edge is added only where the tracker accepts it. A child that is a decision ticket or a map blocks its parent either way.
- **Grouped labels across a sync.** Flat labels until the round trips above pass.
- **Status and closure across a sync.** Whether a label change at the authority moves the projection's status, and how a not-planned closure arrives there, are unverified. A step that depends on the projection's status reads it rather than assuming the sync moved it.
- **Coordination notes across a sync.** Whether coordination notes reach a projection is unverified. Read and write them at the authority.
- **Labels new to Linear.** Whether the sync from GitHub creates the `wontfix` or `wayfinder:probing` label in Linear the first time a GitHub issue carries it is unobserved. A rejection's closing comment gives its reason either way.
