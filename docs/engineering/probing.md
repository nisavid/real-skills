## What it does

Use `probing` to find out what happens by trying something and observing the result under specific conditions. You can ask an open question or test an assumption that your next decision depends on.

## When to reach for it

Type `/probing`, or the agent can invoke it when the task fits. Ordinary local, disposable trials proceed directly. Trials that touch credentials, network access, installations, publication, live state, or shared targets, widening or retrying past bounds, and newly consequential design choices are decision checkpoints resolved under the agent's autonomy policy; if a checkpoint is already settled, carry on, and hold only what it leaves open while reporting what is waiting.

| Method | What it covers | What the evidence supports | What may remain unanswered |
| --- | --- | --- | --- |
| `probing` | Try a bounded experiment, trial, or measurement to discover behavior or test a hypothesis. | What happened for that version, those inputs, environment, and setup. One counterexample can rule out a claim that covers it. | Why it happened, what was promised, or whether it holds elsewhere. An inconclusive trial or unreachable target can leave the result unknown. |
| [research](https://aihero.dev/skills-research) | Find, compare, and interpret existing [primary sources](https://www.aihero.dev/ai-coding-dictionary/primary-source), including specifications, versioned docs, source code, and measurement reports. | What was promised, what the inspected code and conditions support, or what someone measured within their reported scope. | What happens in your environment, especially if sources disagree, miss a case, or describe other conditions. |

- For a promise in a manual, a claim about code, or a reported measurement, probing hands the question and your excerpt to research. The answer comes from research. If the handoff is unavailable, you get the question and excerpt back for research.
- To find out what happens in your setup, use reading to prepare a trial. A matching record of an earlier trial can supply the observation.
- To find the cause of broken behavior, use [diagnosing-bugs](https://aihero.dev/skills-diagnosing-bugs). That investigation may call for a particular probe.

## Does the parser reject duplicate keys?

To compare the promise in the 2.0 manual with actual behavior, send the manual question to research and report the trial result independently. The comparison waits for both. Suppose research returns a guarantee that default object mode rejects duplicate keys. To test that behavior, try `{"x":1,"x":2}` in that mode on version 2.0 and record the environment.

- **The run returns `{"x":2}`.** You can report, “Research found that the 2.0 manual promises rejection. This setup kept the last value instead.” The reason and the behavior in other setups are still open.
- **The parser never starts.** You still know what was promised. Its behavior remains unknown.

When both results are in, the report gives each with its source and limits, and a disagreement is itself the finding.

## Common questions

**When can I reuse an earlier observation?**

Find the record of the trial. Compare its version, inputs, environment, and setup one at a time. Age alone decides nothing.

- **The record shows the trial and its result, and records a matching value for every condition that could change the answer.** Cite the observation with its limits. If the manual promises something different, report the promise and the observed behavior separately.
- **You cannot retrieve the record, establish the trial and its result, or match a material condition.** Run a new trial (applying its execution checkpoint if it reaches beyond ordinary local work). A log or measurement report can still establish what its author recorded.
- **You lack both a matching observation and an available trial (or its checkpoint stays open).** Leave the answer unknown. A document, specification, or source lookup by itself supplies no observation of the running parser.

**Does a confirmed result mean the feature is ready?**

A confirmed result supports a conclusion within the recorded conditions:

- For an open question, it tells you what happened.
- For a hypothesis, it tells you how the observation supports it.

The consuming work still has its own acceptance requirements. A local fixture does not qualify production, and a technical result does not replace your design decision. A bounded attempt can finish with an unknown result while the dependent work remains blocked.

## It's working if

- The question is specific enough that you can say what the next decision needs from the answer.
- The result names its evidence and conditions. If you reused an earlier direct observation, its record shows that the relevant version, inputs, environment, and setup match.
- A contrary result changes the assumption, while a failed observation leaves an explicit unknown.
- The next discovery, design, or TDD step uses the result without treating it as broader approval.
- Any temporary changes have a reported restoration outcome, and your design reactions remain your own.

## Where it fits

`probing` is a reach-for-it-anytime standalone that returns evidence to the work that needed it. [wayfinder](https://aihero.dev/skills-wayfinder) also runs it in a fresh [subagent](https://www.aihero.dev/ai-coding-dictionary/subagent) to resolve a `probing` ticket, where the observation itself answers the ticket's question. [prototype](https://aihero.dev/skills-prototype) supplies something a person can react to when the unresolved point is a design choice; [tdd](https://aihero.dev/skills-tdd) turns established behavior into tested implementation. [ask-matt](https://aihero.dev/skills-ask-matt) maps the rest of the skills.
