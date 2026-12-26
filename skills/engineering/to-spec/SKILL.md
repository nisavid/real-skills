---
name: to-spec
description: "Turn the current conversation into a spec and publish it to the project issue tracker: no interview, just synthesis of what you've already discussed. Use when turning an established discussion into a spec for the project issue tracker."
---

This skill takes the current conversation context and codebase understanding and produces a spec. Do NOT interview the user; just synthesize what you already know.

Settling the proposed test seams and publishing and labeling the spec on a hosted tracker (naming the target tracker and issue) are decision checkpoints. Settling the seams does not by itself settle hosted publishing. For a local markdown tracker, write the spec file directly once the seams are settled. The agent's autonomy policy decides how each checkpoint is resolved. If a checkpoint is already settled, carry on; hold only what it leaves open, and report what is waiting.

The issue tracker and triage label vocabulary should have been provided to you. If not, configuring them with `setup-matt-pocock-skills` is a decision checkpoint under the agent's autonomy policy. If it is already settled, call the Skill tool with "setup-matt-pocock-skills"; otherwise hold tracker operations and report the missing setup.

## Process

1. Explore the repo to understand the current state of the codebase, if you haven't already. Use the project's domain glossary vocabulary throughout the spec, and respect any ADRs in the area you're touching.

2. Sketch out the seams at which you're going to test the feature. Existing seams should be preferred to new ones. Use the highest seam possible. If new seams are needed, propose them at the highest point you can. The fewer seams across the codebase, the better - the ideal number is one.

Present these proposed seams as a decision checkpoint before writing the spec (they also feed `tdd` downstream). If the agent's autonomy policy already settles them, carry on; otherwise hold writing the spec and report the proposed seams.

3. Write the spec using the template below. On a local markdown tracker, write the spec file directly once the seams are settled. On a hosted tracker, publishing the spec and applying the `ready-for-agent` triage label to the selected target is a decision checkpoint; if the agent's autonomy policy already settles it, carry on, and otherwise hold publishing and return the draft with its proposed target. Once written or published with the `ready-for-agent` triage label, no additional triage is needed.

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
- Prior art for the tests (i.e. similar types of tests in the codebase)

## Out of Scope

A description of the things that are out of scope for this spec.

## Further Notes

Any further notes about the feature.

</spec-template>
