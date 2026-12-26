# Invocation of promoted skills

The promoted engineering and productivity skills are reachable by the user and by the agent. Omit `disable-model-invocation` in Claude frontmatter and `policy.allow_implicit_invocation: false` in Codex metadata for these skills. Keep descriptions clear about when each skill fits.

An agent equipped with Real Skills [Unleashed] has the autonomy it would have without it, no more and no less. A skill may add a decision checkpoint that makes an established autonomy intent or general policy specific to its own actions: what to decide, what goes into it, when it comes up, and how it interacts with other checkpoints. Whether a checkpoint is brought to a human operator, resolved by a dispatching or overseeing agent acting on the operator's authority, resolved by the invoking agent from standing orders, judged by the invoking agent on its own, or routed among these case by case is up to the agent's autonomy policy. Skills neither impose nor preclude a resolver, and say nothing that makes invoking a skill grant or cover an operation.

## Writing decision checkpoints in a skill

Packaged plugins do not ship this file, so each skill's checkpoint prose must stand alone. Write checkpoints in terms of that skill's own actions, as briefly as they allow:

- Keep routine local work as plain instructions. A publishing or hosted-write step that upstream performs itself once the content is settled goes ahead unless the agent's autonomy policy holds it (when held, hold the write and return the draft or pending change with its target); it is not a checkpoint that must be settled first. Add a checkpoint only for a decision upstream itself waits on (such as test seams, a ticket breakdown, triage queue selection or category/state direction, conflicting states, unusual transitions, prior-rejection matches, whether to attach a brief without grilling, setup choices and write confirmation, or candidate selection) or an effect upstream does not perform at all (such as sending a prototype to outside people, a push or PR in a skill that only commits locally, moving from Wayfinder planning into execution, filing into a repository the user does not own, credentials or external targets in probing or diagnosing, or replacing or deleting pre-existing scripts). A skill with no such decision adds no checkpoint.
- State what has to be decided, what goes into it (the operation, its target, what could be lost or exposed, whose work it touches), when it comes up, and how it relates to other checkpoints.
- Use the shared short form: the agent's autonomy policy decides how each checkpoint is resolved; if a checkpoint is already settled, carry on, and hold only what it leaves open while reporting what is waiting.
- Do not name who resolves a checkpoint, do not list operations as always requiring separate permission, and do not add wording that makes invocation grant or cover an operation.
- Keep protections about how an operation runs (disposable isolation, redacting secrets, verifying targets before mutating them, never overwriting existing destinations or remotes) intact.
- Keep addressing the human where the skill's or step's purpose is to interview or hand work to a person (such as `grilling`, setup choices collected from the person configuring a repo, `to-questionnaire`, `teach`, and the human-run `wizard` script). Fact requests that only a person can supply may stay without precluding another source allowed by the agent's autonomy policy.

Non-promoted skills remain outside this convention; preserve their existing metadata unless their scope is separately approved.

## Dependencies between them

Dependencies are expressed as an explicit instruction to **call the Skill tool** with the named skill (`Call the Skill tool with "grilling"`), not deep `../other-skill/FILE.md` cross-references, and not a bare `/skill`-style mention left for the model to interpret. Naming the tool is what gets it fired: most harnesses expose skill invocation as a tool the model calls, and spelling that out gets a higher hit rate than dropping a `/name` into prose and hoping it's read as a command. Dropping the leading `/` also keeps this harness-neutral rather than less: a skill name on its own carries no assumption about which harness's trigger syntax it belongs to. Shared reference docs live inside the skill that owns them; other skills reach that material by calling the Skill tool with it, not by linking across folders.

This is about **operative** instructions: a skill's own steps telling the agent to go run another skill right now. Router prose that just names skills for a human to pick from (`ask-matt`, bucket `README.md`s) isn't invoking anything, so it keeps `/skill`-style names as plain labels. The exception is `ask-matt`'s lifecycle paragraphs, which tell the agent to call `wayfinder`, `probing`, and `research` and so use the operative form.

The Skill tool takes one skill per call. A step that needs two skills is two calls, not one call with two names: say so (`Call the Skill tool twice, for "grilling" and "domain-modeling"`), not "call it with X and Y," which reads as a single call taking both.

Call a skill only if it is eligible for agent invocation; its own decision checkpoints still apply under the agent's autonomy policy. When a setup prerequisite is missing, running `setup-matt-pocock-skills` is a decision checkpoint: if the agent's autonomy policy already settles it, call the Skill tool with `setup-matt-pocock-skills`; otherwise hold dependent tracker operations and report the missing setup. Its draft writes and legacy-migration steps remain their own decision checkpoints.

## Passive vs active domain work

Merely _reading_ `GLOSSARY.md` for vocabulary is a one-line prose pointer, not the `domain-modeling` skill. Only the active build/sharpen discipline (challenge terms, edge-case scenarios, write ADRs, update `GLOSSARY.md` inline) is `domain-modeling`.
