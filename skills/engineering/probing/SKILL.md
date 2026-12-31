---
name: probing
description: Discover behavior or test a hypothesis by direct observation when discovery, design, or TDD depends on what happens under specific conditions.
---

# Probing

Choose the method by how you will answer the question, wherever the evidence lives.

| Method | What it covers | What the evidence supports | What may remain unanswered |
| --- | --- | --- | --- |
| `probing` | Discover behavior or test a hypothesis through a bounded trial, measurement, or experiment. | What happened for the observed version, inputs, environment, and setup. A counterexample can refute a claim that includes that case. | The cause, the documented promise, and behavior under other conditions. An unreachable target or an inconclusive trial can leave the question open. |
| `research` | Find, compare, and interpret existing primary sources, including specifications, versioned docs, source code, and measurement reports. | What a source promises, what the inspected code and its conditions support, or what a prior observer measured within the reported scope. | Behavior in the environment at hand, especially when sources disagree, omit a case, or describe different conditions. |

## Name the uncertainty

Check model eligibility under the current task's policy before local work, and again when the scope materially changes. Invocation grants no additional action authority.

State the question, relevant conditions, and decision waiting on it. For open-ended discovery, name the behavior to observe. For a hypothesis, say what would confirm it, refute it, or leave it unknown.

| Situation | Next step |
| --- | --- |
| The caller asks only what a source promises, what its code supports, or what an observer reported | Pass the question and any supplied excerpt to `research` under the handoff rule below. Only relay an answer that research actually returns. If it has yet to answer, leave the lookup pending. If the handoff is unavailable, return the question and excerpt to the caller for research. End the probe without supplying your own answer, even a provisional one. |
| The caller asks what happens under particular conditions | [Choose a direct observation](#choose-the-smallest-adequate-observation), including a recorded trial that applies. |
| The caller asks both what happens and what a source says | [Compare an observation with a source](#compare-an-observation-with-a-source). |
| A factual assumption separates two designs | Observe the behavior that distinguishes them and return the result to the design decision. |
| The contract and next implementation step are settled | Continue implementation. |
| A person needs to react to a state model or UI | Use `prototype` for that reaction. |
| The open point is a preference or product decision | Use `grilling` with its decision owner. |
| Existing behavior is broken and its cause is unknown | Use `diagnosing-bugs`; its investigation may call for a particular probe. |

For an operative handoff, call the Skill tool with the named standing skill only when it is eligible and within the task's authority. Preserve the human's actual reactions and decisions. A technical observation does not supply missing design acceptance or turn an interactive prototype into unattended work.

## Choose the smallest adequate observation

Use reading to prepare the trial, for example to find a version, entry point, or input. Before repeating an earlier trial, retrieve its record. Look for the action taken and the result observed. Compare these four conditions with the present question, one at a time:

1. **Version.** Which target and relevant dependency revisions ran?
2. **Inputs.** What values, requests, or events did the target receive?
3. **Environment.** What host, runtime, and relevant surrounding services were present?
4. **Setup.** Which configuration, initial state, and instrument produced the result?

Use the earlier observation when its record shows the trial and its result and gives a matching value for every condition that could change the answer. Cite the record. Apply the same checks to a run log and a measurement report. Either can still establish what its author recorded.

When the record is unavailable, the trial or result is unclear, or a material value is missing, inconsistent within the record, or different from the present conditions, run a new trial within your authority. If the trial is unavailable or unauthorized, report the present result unknown.

Elapsed time alone neither qualifies an observation nor rules it out. A specification, documentation lookup, or reading of source does not record a trial. If a source disagrees with an applicable observation, [report what each establishes](#compare-an-observation-with-a-source).

Choose the smallest trial that exposes the behavior in question or distinguishes the hypothesis from its alternative. Prefer an existing task tool or a small disposable instrument. Use representative inputs and identify what a fixture, mock, or reduced environment leaves unobserved.

Keep instruments task-specific. Building a universal probing harness, a broader demo, or production implementation is separate work. If preparing the instrument starts to dominate, look for an earlier observation that passes the four checks above or choose a simpler trial that still answers the question. Repair an instrument only for a named observation it blocks.

## Bound the effects before execution

For an observation that needs execution, establish:

- The exact target, bounded inputs, expected effects, and limits on duration, attempts, or resource use.
- The existing authority that covers those effects. Credentials, network access, installation, publication, and changes to live state are not granted by this skill.
- The state to preserve, any isolation needed, and how authorized temporary changes will be restored and checked.

Proceed within an existing grant without asking for it again. If the necessary effect is outside that grant, or the question needs a consequential decision, stop the dependent branch and return the specific need to its owner. Keep independent authorized work moving.

Run only the selected observation. Stop when it answers the question or reaches its bounds. A timeout or broken instrument is evidence about that attempt, not permission to widen access or keep retrying. Restore temporary state as planned; report what was verified and any remaining change or unknown restoration outcome.

## Record what the evidence establishes

Keep a concise result in the task's existing authorized evidence location, or return it to the caller when writing there is outside scope. Retain enough for a consumer to judge and reproduce the observation:

- The question, the decision waiting on it, and the behavior sought. For a hypothesis test, include the hypothesis and what would confirm it, refute it, or leave it unknown.
- The observed version, inputs, environment, setup, date, and method.
- The actual result and a retrievable pointer to its supporting excerpt or raw evidence, distinguishing observed behavior from constructed conditions and interpretation.
- The conclusion, its limits, remaining unknowns, and restoration outcome when applicable.

Keep secrets out of the record. If redaction or an unavailable artifact removes evidence needed to assess the conclusion, say what can no longer be established.

| Outcome | Meaning |
| --- | --- |
| **Confirmed within scope** | For discovery, state the behavior you observed under the recorded conditions. For a hypothesis test, say how the observation supports the hypothesis under those conditions. |
| **Refuted within scope** | Adequate evidence contradicts the hypothesis under the named conditions. State the observed counterexample. |
| **Unknown** | The observation was unavailable, inconclusive, contradictory, or insufficient for the claim. Identify the gap and the smallest next observation or owner decision. |

Confirmation is not general qualification. A local fixture does not qualify production behavior, a source inspection does not qualify an installation, and one successful case does not establish every supported input.

### Compare an observation with a source

Hand the source question and any excerpt, whether supplied by the caller or encountered in a fixture or file, to research under the handoff rule. If that handoff is unavailable, return the source question and excerpt to the caller for research. Continue the bounded observation independently, framing any trial or hypothesis solely in terms of the target's own behavior. Report its result under its recorded conditions as soon as you have it. In every turn before research replies, treat every excerpt or source promise as unverified and defer any assessment of agreement or conflict with the source; keep your reply to the research handoff or return, the trial or observation itself, and the pending status of the source answer and comparison. When both results are available, tell the caller which finding came back from research and which came from the observation. Name the source research checked, give each finding with its limits, and compare them. Report any disagreement between them as the finding, and say what remains unknown. If either result is unavailable, report the other with its limits and identify the unanswered part.

## Return the result to its consumer

Explain what changes in the work that asked the question:

- **Discovery:** replace the named assumption with the supported fact and its limits; keep unanswered questions explicit.
- **Design:** identify which option or contract the evidence supports or rules out. Preserve recorded human decisions and bring any newly consequential choice back to its owner. If the domain model needs active revision, call the Skill tool with "domain-modeling" within that authority.
- **TDD:** supply the established behavior and evidence to the owning `tdd` work. Follow its public-boundary selection and red-before-green requirements. A probe's output is not automatically a regression test or an independently justified expected value.

Link the result where the consumer will find it before dependent work. Before later work reuses it, check its record against the present question as [Choose the smallest adequate observation](#choose-the-smallest-adequate-observation) describes.

The probe is complete when its result is supported and bounded, any effects are accounted for, and the consumer knows what can proceed and what remains unknown or decision-dependent. An unknown result can finish a bounded attempt while leaving the consuming task blocked.

## Evidence examples

These are illustrative acceptance cases, not observations already made.

| Question and input | Adequate evidence | Consequence |
| --- | --- | --- |
| What does parser 2.0 promise for duplicate keys? | Research finds that the 2.0 manual promises rejection in default object mode. | The documented guarantee is rejection. Compliance needs a direct observation. |
| What does that version do with `{"x":1,"x":2}`? | A trial of 2.0 in that mode on a recorded host returns `{"x":2}`. | Research found that the manual promises rejection. This run kept the last value. The cause and behavior in other setups remain unknown. |
| Does a service accept the proposed request? | The attempted call fails before the service processes the request. | Acceptance remains unknown; report the failed attempt without inventing the service's response. |
