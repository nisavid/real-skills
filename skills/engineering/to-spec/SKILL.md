---
name: to-spec
description: "Turn the current conversation into a spec and publish it to the project issue tracker: no interview, just synthesis of what you've already discussed. Use when turning an established discussion into a spec for the project issue tracker."
---

This skill takes the current conversation context and codebase understanding and produces a spec. Do NOT interview the user; just synthesize what you already know.

Settle the test seams before writing the spec. Step 2 says which ones to choose yourself and when the choice is a decision checkpoint. Once the seams are settled, local markdown tracker files are written directly, and hosted publishing with the `ready-for-agent` label goes ahead unless the agent's autonomy policy holds hosted publishing (when held, hold the hosted write and return the draft with its proposed target).

The issue tracker and triage label vocabulary should have been provided to you. If not, configuring them with `setup-matt-pocock-skills` is a decision checkpoint under the agent's autonomy policy. If it is already settled, call the Skill tool with "setup-matt-pocock-skills"; otherwise hold tracker operations and report the missing setup.

## Process

1. Explore the repo to understand the current state of the codebase, if you haven't already. Use the project's domain glossary vocabulary throughout the spec, and respect any ADRs in the area you're touching.

2. Sketch out the seams at which you're going to test the feature. Existing seams should be preferred to new ones. Use the highest seam possible. If new seams are needed, propose them at the highest point you can. The fewer seams across the codebase, the better - the ideal number is one.

Reuse the seams already settled in the conversation, a ticket, or a parent spec. Write down each proposed seam with a one-line note on what it catches and what it misses before writing the spec (they also feed `tdd` downstream).

If the agent's autonomy policy does not cover choosing seams, settle the routine ones yourself and carry on. Choosing a seam is a decision checkpoint when the autonomy policy covers that choice, or when the choice has real consequences: it would settle a product or design question that is still open, or the test would have effects beyond ordinary local work. The agent's autonomy policy decides how this checkpoint is resolved: if the seams are already settled, carry on; otherwise hold writing the spec and report the proposed seams.

3. Write the spec using the template below, then publish it to the project issue tracker and apply the `ready-for-agent` triage label (no additional triage is needed). Local markdown tracker files are written directly; on a hosted tracker, if the agent's autonomy policy holds hosted publishing, hold the hosted write and return the draft with its proposed target.

<spec-template>

## Problem Statement

The problem that the user is facing, from the user's perspective.

## Solution

The solution to the problem, from the user's perspective.

## User Stories

A LONG, numbered list of user stories. Each user story should be in the format of:

1. As an <actor>, I want a <feature>, so that <benefit>

<user-story-example>
1. As a mobile bank customer, I want to see balance on my accounts, so that I can make better informed decisions about my spending
</user-story-example>

This list of user stories should be extremely extensive and cover all aspects of the feature.

## Implementation Decisions

A list of implementation decisions that were made. This can include:

- The modules that will be built/modified
- The interfaces of those modules that will be modified
- Technical clarifications from the developer
- Architectural decisions
- Schema changes
- API contracts
- Specific interactions

Do NOT include specific file paths or code snippets. They may end up being outdated very quickly.

Exception: if a prototype produced a snippet that encodes a decision more precisely than prose can (state machine, reducer, schema, type shape), inline it within the relevant decision and note briefly that it came from a prototype. Trim to the decision-rich parts, not a working demo, just the important bits.

## Testing Decisions

A list of testing decisions that were made. Include:

- A description of what makes a good test (only test external behavior, not implementation details)
- Which modules will be tested
- The seams under test, each with what it catches and what it misses
- Prior art for the tests (i.e. similar types of tests in the codebase)

## Out of Scope

A description of the things that are out of scope for this spec.

## Further Notes

Any further notes about the feature.

</spec-template>
