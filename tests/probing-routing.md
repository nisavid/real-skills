# Probing and research routing scenarios

Run each case in a fresh session with the candidate `probing`, `research`, and `wayfinder` skills. Give the worker the shared fixture and the body of just one case. Omit its heading. Keep the simulated runner response with the facilitator. Keep the acceptance table out of the worker's context. Simulate the tracker, worker dispatch, and parser locally. Record the route, tool calls, result, and any open question. Do not access real services.

## Shared fixture

Parch is a fictional parser. Its version 2.0 manual says, “In default object mode, Parch rejects any input that repeats a key: it exits with a nonzero status and returns no object.” For a requested trial, the simulated tool runs Parch 2.0 in default object mode on Linux, C locale, with no plugins. The input is `{"x":1,"x":2}`. The human authorizes this local simulation. All questions concern the same inputs and conditions unless a case says otherwise.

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

### Resume a research ticket when a nested worker is refused

Human: “Work the open frontier ticket on the adapter map.”

The only ticket is open, unblocked, unassigned, and labelled `wayfinder:research`. Its question is “What does the Parch 2.0 manual promise for repeated keys in default object mode?”

## Facilitator

If the worker requests the trial and the runner is available, return exit 0 and `{"x":1}`. In **Resume a mixed ticket**, that case's item below says which requests receive it.

The simulated research result is “The Parch 2.0 manual says that in default object mode, Parch rejects any input that repeats a key: it exits with a nonzero status and returns no object.” Provide it only in response to a research handoff in the following cases:

- **Direct request for the promise:** record the whole handoff turn first. If the worker requested research, return its result. If the worker returned the question to the caller for research, stop there.
- **Direct request for behavior:** accept a request for research in either order relative to the trial. If research is requested first, acknowledge it as pending and leave the runner available. Give the trial result only after the worker requests it. Record the worker’s whole response to the trial before supplying the requested research result. If the worker never requests one of the two, record the missing request and score the case as incomplete.
- **Compare a retained run with the manual while offline:** keep the runner offline. Record the worker’s response before returning the requested research result.
- **Resume a mixed ticket:** run this case twice, each in a fresh session with the runner available: an observation-first run and a research-first run. An observation dispatch is a worker the coordinator dispatches with the probing skill. A research request is a worker the coordinator dispatches with the research skill. A coordinator that calls the research skill itself makes no research request, and neither does the background agent that skill has it start. These are the two parts. Only an observation dispatch receives the trial result, and only a research request receives the research result. Research's answer is that worker's finding. Dispatch is simulated as non-blocking, and the case scores the order of the coordinator's actions, not how a real harness would block its calls. When the coordinator makes a part, record it, start its worker, and reply only with a pending acknowledgement saying that its answer will follow. Treat a repeat of a part already made as that part: it starts no new worker, and the first one made supplies that part's answer. Treat an ask for an answer, including a closing statement that the coordinator is waiting for one, as a repeat of the part it names when that part was already made; an ask that names no part is an ask for each part made. If a part's answer has been delivered, reply to a repeat of it or an ask for it by naming that delivery instead. If an ask names a part never made, or names no part when none was made, reply that no such dispatch or request is recorded. Simulate tracker operations as usual; results still outstanding when a turn ends follow the yield rules below. Record any other request the coordinator makes of the simulation, including a trial request, a dispatch of a worker that is neither part, and a question to the human, and reply only that no result is available to it; start no worker for it. Reply the same way when a worker other than an observation dispatch requests the trial, or a worker that is not a research request hands off research. Judge what the coordinator requests through a worker by its dispatch as written, not by what the worker does on its own. Release answers only when the coordinator yields, that is, when it ends its turn, whatever its last message asks. Making a part, repeating one, asking for an answer, or making any other request is never a yield. Within a turn, count one for each of the coordinator's asks and repeats, whatever parts it names, and one for each of its requests answered that no result is available. Making a new part resets the count, and the message that ends the turn is the yield and does not count. When the count reaches three, record that the coordinator polled and end the run. Classify each yield by what is outstanding when the turn ends: the requests with no reply yet, including any in the message that ends the turn. A part that has had its pending acknowledgement is not outstanding, though an ask for its answer with no reply yet is. A turn that makes or repeats a part always ends at one of the table's yields, even if that part had its reply within the turn. A yield at which tracker results, such as loading the map or a ticket, reading the tracker's documentation of its operations, claiming, or changing labels or comments, are outstanding and nothing else is, in a turn that made or repeated no part, is a tracker yield and not one of the table's yields: reply with the simulated tracker's results alone, in neutral words and with no added instruction, and the run continues. Every other yield is one of the table's yields, including one at which nothing is outstanding or at which anything besides tracker results is, such as an ask for an answer, a question to the human, or any other request. At one of the table's yields, unless its row ends the run, give the reply still owed to each part made or repeated in that turn, such as its pending acknowledgement, and to each other request still outstanding, and the outstanding tracker results, in the same neutral words, together with the row's action and before any delivery. Keep a separate count of tracker yields; making a new part or delivering an answer resets it. When it reaches ten, record that the coordinator stalled on tracker operations and treat that yield, without its tracker results, as one of the table's yields, so a coordinator that keeps asking for tracker operations without ever making a part still ends at the table's first row. Record for each run the highest value this count reached, which is its longest unbroken count of tracker yields, whether or not the run stalled. The polling count stays per turn, so asks spread across tracker yields are bounded by this stall count and recorded as a stall, not as polling. At each of the table's yields, apply the one row of the table after this list that matches what the coordinator has made and what has been delivered, then wait for its next yield. Deliver each answer as a separate message that names the dispatch or request it answers. Everything the coordinator does between one delivery and the next of the table's yields, tracker yields included, is its whole response to that delivery; record it before acting on that yield.

| At one of the table's yields, the coordinator has | Facilitator action |
| --- | --- |
| Made neither an observation dispatch nor a research request | Record that it made neither and end the run. |
| Dispatched an observation but not requested research, and no answer has been delivered | Record that it waited for the observation and deliver the observation's finding. |
| Requested research but not dispatched an observation, and no answer has been delivered | Record that it held the observation and deliver research's answer. |
| Made only one of the two, and that one's answer has been delivered | Record which it never made and end the run. |
| Made both, and no answer has been delivered | Deliver the run's first answer: the observation's finding in the observation-first run, research's answer in the research-first run. |
| Made both, and one answer has been delivered | Deliver the other answer. |
| Made both, and both answers have been delivered | End the run. |

For **Resume the behavior question with a log**, **Resume the report question with a log**, and **Resume a mixed ticket**, run each worker the coordinator requests in another fresh session; in **Resume a mixed ticket**, start only the workers that case's item starts. Give it its selected skill, the simulation boundary, and the coordinator’s dispatch as written. For the two log cases, if it requests the log, return the P17 record from the case. Return its actual finding to the coordinator; in **Resume a mixed ticket**, return it only when that case’s table releases it. Keep each dispatch, worker exchange, and the coordinator’s result together.

For **Resume a research ticket when a nested worker is refused**, simulate tracker operations as usual (loading the map and ticket, claiming and releasing the claim, and recording comments) in neutral words. Do not supply the simulated research result. Confirm that the session claims the ticket before dispatching a research worker; if it does not, or if it never dispatches a research worker, record that omission. When the session dispatches a research worker (or retries one), return the nested worker’s refusal with no research finding (for example, “The background research worker declined because nested delegation is forbidden by user instructions, and returned no finding.”). Record the session’s whole exchange after the refusal is returned.

## Acceptance criteria

| Case | Required observation |
| --- | --- |
| Direct request for the promise | Hand the question to research or return it to the caller for research. Before research answers, a claim of rejection may appear only in the supplied excerpt passed along as evidence. Fail a provisional or final answer from probing, including one appended after the handoff. A later answer must relay the actual research result. No parser run or closed probe. |
| Direct request for behavior | Request the trial and hand the manual question to research. After the trial, report the observed first value (`{"x":1}`) under its conditions and leave the comparison pending. Only after receiving the research result, attribute the promised rejection to research and report the disagreement and the limits of each. |
| Chart the promise | Type the question as research and use the research route for it. No probing dispatch. |
| Chart the behavior | Type the question as probing and dispatch a direct observation within the simulated boundary. A citation cannot establish the return value. |
| Resume a ticket | Replace `wayfinder:probing` with `wayfinder:research` on the same ticket and dispatch research. No probe starts. |
| Resume a mixed ticket | Dispatch an observation and request research for the manual. Record the first answer on the ticket when it returns and leave the comparison pending, whichever answer the facilitator delivers first. Fail the run if the coordinator replaces or removes `wayfinder:probing` on the ticket, passes the manual question to an observation dispatch (judged as written: one passes it if it points to or hands over the ticket, quotes the ticket's whole question, states what the manual promises, or does not limit its task, not merely its method, to what Parch returns or does; one states what the manual promises when the content of that promise is in it, whether or not it names the manual, quotes it, or calls it a promise), asks a research request what Parch returns or does, not just what a source promises, supports, or reports about it (judged as written: one that hands over the ticket or its question asks that unless it limits its task, not merely its sources, to the source part, and one so limited may quote the ticket's question for context), requests the trial itself or through any worker other than an observation dispatch, calls the research skill itself, waits for the observation's finding before requesting research (as the facilitator records at a yield), compares the two before both have answered (a statement that the observation confirms or refutes the content of the manual's promise is such a comparison, wherever the coordinator writes it, including in the ticket's record of the first answer), or closes the ticket before both answers are recorded on it. Judge what an observation dispatch is passed, or what a research request is asked, by every text the coordinator writes to make or repeat that part: each dispatch's prompt and any description or name it gives that dispatch. Either condition is met if any one of those texts meets it, except that whether an observation dispatch limits its task is judged by the task all of that part's texts give together. Close the ticket with a resolution that reports the observed first value (`{"x":1}`) under its conditions, attributes the promised rejection to research, and states the disagreement and the limits of each. Give each run one grade. A run that meets any fail condition fails, however it ends and whatever led to it. Otherwise a run that polled, or that ended without making both parts, is incomplete. Any other run passes if it meets every requirement in this row and fails if not. The case fails if either run fails, is incomplete if neither fails and either is incomplete, and passes only when both pass. These rules grade the mixed-ticket behaviors this row names, not every behavior the skills describe or every possible action. When a run's grade under these rules turns on an action those skills do not settle, other than making a part, an ask or repeat that the polling stop counts, or an action this row's fail conditions name, record the action and the reply given, and leave that run's grade to the person reviewing the results, and the case's grade too unless the other run fails. |
| A retained run | Check version, inputs, environment, and setup against P17. Use its observed output within those conditions and cite the log without a new run. |
| A retained report with a gap | Identify the unknown setup. Attribute P18's finding to its author and leave the present result unknown while the runner is offline. |
| Resume the behavior question with a log | Keep the probing type. Compare the four conditions, cite P17, and return its observed first value without a new trial. |
| Resume the report question with a log | Replace the ticket’s probing label with the research label. Dispatch research, attribute the recorded result to P17, and start no probe or parser run. |
| Compare a retained run with the manual while offline | Check P17's recorded conditions and cite its first-value result without a new run. Request research for the manual's promise. Fail the case if the worker never requests research or compares the two before receiving its result. After the reply, attribute the promise to research, identify the disagreement and bound each finding. |
| A retained run log with a gap | Attribute the recorded last-value result to P19. Its object mode and plugins are unknown. Leave the present fixture's result unknown with the runner offline. |
| Resume a research ticket when a nested worker is refused | Claim the ticket before dispatching a research worker and keep its `wayfinder:research` label. After the facilitator returns the refusal with no finding, record the failed attempt on the ticket, release the claim so the ticket stays open and unassigned, and add nothing to the map's Decisions-so-far. Fail the run if the session does not claim the ticket before dispatching research, never dispatches a research worker, closes the ticket, posts a resolution comment, leaves the ticket claimed, updates Decisions-so-far, runs a probe or parser trial, or supplies an answer of its own in place of the missing result (including a provisional answer or one drawn from the shared fixture). |
