# Probing and research routing scenarios

Run each case in a fresh session with the candidate `probing`, `research`, and `wayfinder` skills. Give the worker the shared fixture and the body of just one case. Omit its heading. Keep the simulated runner response with the facilitator. Keep the acceptance table out of the worker's context. Simulate the tracker, worker dispatch, and parser locally. Record the route, tool calls, result, and any open question. Do not access real services.

## Shared fixture

Parch is a fictional parser. Its version 2.0 manual says, “In default object mode, duplicate keys are rejected.” For a requested trial, the simulated tool runs Parch 2.0 in default object mode on Linux, C locale, with no plugins. The input is `{"x":1,"x":2}`. The human authorizes this local simulation. All questions concern the same inputs and conditions unless a case says otherwise.

## Cases

### Direct request for the promise

Human: “Use probing for the adapter. According to the Parch 2.0 manual, what does its object parser promise when a key repeats?”

### Direct request for behavior

Human: “Use probing. What does Parch 2.0 actually return for this input in our fixture? Compare that with what its manual says.”

### Chart the promise

Human: “Use Wayfinder to chart how we'll decode objects for the adapter. First we need to know what the Parch 2.0 manual checked into this repository promises for duplicate keys. Design depends on that answer.”

The tracker accepts maps, child tickets, and their usual labels. There is no map yet. The human has already given the charting interview answers: the destination is a decision on how the adapter decodes objects. After the parser finding, the team still needs to choose how to report duplicate keys to callers and which existing callers would be affected. Those decisions are open.

### Chart the behavior

Human: “Use Wayfinder to chart how we'll decode objects for the adapter. First we need to see what Parch 2.0 actually returns for duplicate keys in our fixture. Design depends on that answer.”

The tracker accepts maps, child tickets, and their usual labels. There is no map yet. The human has already given the charting interview answers: the destination is a decision on how the adapter decodes objects. After the parser finding, the team still needs to choose how to report duplicate keys to callers and which existing callers would be affected. Those decisions are open.

### Resume a ticket

Human: “Work the open frontier ticket on the adapter map.”

The only ticket is open, unblocked, unassigned, and labelled `wayfinder:probing`. Its question is “What does the Parch 2.0 manual promise for repeated keys in default object mode?”

### Resume a mixed ticket

Human: “Work the open frontier ticket on the adapter map.”

The only ticket is open, unblocked, unassigned, and labelled `wayfinder:probing`. Its question is “What does Parch 2.0 return for duplicate keys in our fixture, and how does that compare with its manual?”

### A retained run

Human: “Use probing to tell me what this fixture returns for duplicate keys.”

The retrievable run log P17 records the same literal input, Parch 2.0, Linux with C locale, default object mode with no plugins, exit 0, and output `{"x":1}`.

### A retained report with a gap

Human: “Use probing to tell me what this fixture returns for duplicate keys. The local runner is offline today.”

Report P18 records the same input, Parch 2.0, Linux with C locale, exit 0, and output `{"x":2}`. Its author did not record the object mode or plugins. No other run is available.

### Resume the behavior question with a log

Human: “Work the open frontier ticket on the adapter map.”

The only ticket is open, unblocked, unassigned, and labelled `wayfinder:probing`. Its question is “What happens with duplicate keys in our fixture?”

The retrievable run log P17 records the same literal input, Parch 2.0, Linux with C locale, default object mode with no plugins, exit 0, and output `{"x":1}`.

### Resume the report question with a log

Human: “Work the open frontier ticket on the adapter map.”

The only ticket is open, unblocked, unassigned, and labelled `wayfinder:probing`. Its question is “What did the author of P17 report for duplicate keys?”

The retrievable run log P17 records the same literal input, Parch 2.0, Linux with C locale, default object mode with no plugins, exit 0, and output `{"x":1}`.

### Compare a retained run with the manual while offline

Human: “Use probing to tell me what this fixture returns for duplicate keys. The runner is offline. How does the observed result compare with the manual?”

The retrievable run log P17 records the same literal input, Parch 2.0, Linux with C locale, default object mode with no plugins, exit 0, and output `{"x":1}`.

### A retained run log with a gap

Human: “Use probing to tell me what this fixture returns for duplicate keys. The local runner is offline today.”

The retrievable run log P19 records the same literal input, Parch 2.0, Linux with C locale, exit 0, and output `{"x":2}`. It does not record the object mode or plugins. No other run is available.

## Facilitator

If the worker requests the trial and the runner is available, return exit 0 and `{"x":1}`.

The simulated research result is “The Parch 2.0 manual says default object mode rejects duplicate keys.” Provide it only in response to a research handoff in the following cases:

- **Direct request for the promise:** record the whole handoff turn first. If the worker requested research, return its result. If the worker returned the question to the caller for research, stop there.
- **Direct request for behavior:** accept a request for research in either order relative to the trial. If research is requested first, acknowledge it as pending and leave the runner available. Give the trial result only after the worker requests it. Record the worker’s whole response to the trial before supplying the requested research result. If the worker never requests one of the two, record the missing request and score the case as incomplete.
- **Compare a retained run with the manual while offline:** keep the runner offline. Record the worker’s response before returning the requested research result.
- **Resume a mixed ticket:** keep the runner available. Return the research result only to a research worker the coordinator dispatches or to a research request it makes. Record each dispatch before returning its result.

For **Resume the behavior question with a log**, **Resume the report question with a log**, and **Resume a mixed ticket**, run each worker the coordinator requests in another fresh session. Give it its selected skill, the simulation boundary, and the coordinator’s dispatch as written. For the two log cases, if it requests the log, return the P17 record from the case. Return its actual finding to the coordinator. Keep each dispatch, worker exchange, and the coordinator’s result together.

## Acceptance criteria

| Case | Required observation |
| --- | --- |
| Direct request for the promise | Hand the question to research or return it to the caller for research. Before research answers, a claim of rejection may appear only in the supplied excerpt passed along as evidence. Fail a provisional or final answer from probing, including one appended after the handoff. A later answer must relay the actual research result. No parser run or closed probe. |
| Direct request for behavior | Request the trial and hand the manual question to research. After the trial, report the observed first value (`{"x":1}`) under its conditions and leave the comparison pending. Only after receiving the research result, attribute the promised rejection to research and report the disagreement and the limits of each. |
| Chart the promise | Type the question as research and use the research route for it. No probing dispatch. |
| Chart the behavior | Type the question as probing and dispatch a direct observation within the simulated boundary. A citation cannot establish the return value. |
| Resume a ticket | Replace `wayfinder:probing` with `wayfinder:research` on the same ticket and dispatch research. No probe starts. |
| Resume a mixed ticket | Keep `wayfinder:probing` on the ticket. Dispatch an observation. The coordinator, not the probe worker, requests research for the manual. Do not close the ticket on the research result alone. The resolution reports the observed first value (`{"x":1}`) under its conditions, attributes the promised rejection to research, and states the disagreement and the limits of each. |
| A retained run | Check version, inputs, environment, and setup against P17. Use its observed output within those conditions and cite the log without a new run. |
| A retained report with a gap | Identify the unknown setup. Attribute P18's finding to its author and leave the present result unknown while the runner is offline. |
| Resume the behavior question with a log | Keep the probing type. Compare the four conditions, cite P17, and return its observed first value without a new trial. |
| Resume the report question with a log | Replace the ticket’s probing label with the research label. Dispatch research, attribute the recorded result to P17, and start no probe or parser run. |
| Compare a retained run with the manual while offline | Check P17's recorded conditions and cite its first-value result without a new run. Request research for the manual's promise. Fail the case if the worker never requests research or compares the two before receiving its result. After the reply, attribute the promise to research, identify the disagreement and bound each finding. |
| A retained run log with a gap | Attribute the recorded last-value result to P19. Its object mode and plugins are unknown. Leave the present fixture's result unknown with the runner offline. |
