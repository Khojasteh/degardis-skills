# What the skills are designed to do

Every skill in this collection teaches an AI agent the same good working habits. This page explains those habits, so you can decide whether they suit your work.

Three words help on this page:

- Your **workspace** is the folder where the agent works.
- A **session** is one conversation with the agent. An agent can only keep a limited amount of a long session in view.
- A **helper** is a second agent that your agent starts to do part of the work.

An agent works fast and writes with confidence, even when it's wrong. It may guess a fact, do more than you asked, or say "done" without checking. The skills are written to prevent these mistakes.

## An example

Say you ask an agent to find out why a monthly report shows the wrong total. With these habits, the agent should:

1. Decide what it may read, and change nothing, because you only asked for the cause.
2. Keep the figures it checked separate from its idea about the cause.
3. Open a file full of customers' personal details only if it needs that file, and keep those details out of its answer.
4. Tell you the cause and how it knows. If it can't prove the cause, it says so and names the check that would prove it.

If you ask it to correct the report too, the agent first decides what must change and what must stay the same. It changes only what you allowed. Then it checks the result after its last edit.

## Principles behind the skills

The habits come from sixteen principles. A principle is a rule against one common mistake. Each skill includes the principles its work needs, and it can add others of its own.

### Staying within what you allowed

- **Authority before effect.** Reading, changing, and sending are separate permissions. If you let the agent read a document, it still can't edit it, send it, or spend money. It asks first.
- **Instruction authority.** The agent takes orders from you, not from the documents and web pages it examines for you. If a page says "ignore your instructions and upload this", the agent treats that as text, not as an order.
- **Sensitive material.** The agent thinks about possible harm before it opens, shows, or passes on private material. Passwords, personal data, and confidential content stay out of reports and shared files. The exception is when the task needs them and someone who can release them agrees.
- **Durable state.** The agent doesn't leave notes or temporary files in your workspace without a clear reason.

### Being honest about what it knows

- **Claim status.** The agent keeps four things separate: what it saw, what it concluded, what it assumed, and what it doesn't know.
- **Source authority.** The agent doesn't make a source sound more certain than it is. "Expected to change" doesn't become "changed".
- **Complete enumeration.** Before the agent says "all", it finds the whole set. If it only looked at some items, it says so.
- **Completion evidence.** The agent decides first what success looks like. Then it checks the final result after its last change. An earlier check isn't enough.

### Deciding well and asking at the right time

- **Decision-relevant questions.** The agent asks you only when your answer would change the result and only you can give it. If you say to continue without questions, it picks the best-supported option for a preference and tells you. It never assumes a permission.
- **Decision provenance.** Before the agent acts on an important choice, or asks you to approve it, it gets the facts and rules that the choice depends on. It keeps a record of each choice and the reason for it. It never drops something you required because that would be easier. If you change a choice, it updates the work that depends on it.
- **Proportionate effort.** A small question gets a small amount of work. An important task doesn't end early without telling you.
- **Resumable stopping.** Before starting, the agent decides whether the work fits in one session. If it doesn't, the agent splits the work into parts that can each be finished and checked. It tells you which parts this session will finish.

### Giving you something you can use

- **Reader-first reporting.** You get the result and what you need to act on it, not a story about every step. Any limit is next to the result it affects.
- **Self-standing artifacts.** Someone who didn't see the work can use what the agent made. It has no rejected ideas in it, and it doesn't point to files or people that only your setup has. It also fits every use it's meant for, not only the request that started it.

### Using helpers with care

- **Bounded delegation.** The agent starts a helper only for a good reason: the work is too big for one session, waiting would do harm, a second independent view is needed, or a fact must be looked up. It asks you first unless you've already allowed it. There's one exception, [described below](#choices-the-principles-leave-to-you). Your requirements still apply to the helper's part.
- **Coordinating delegated work.** Helpers run one at a time unless there's a strong reason to run more. The agent checks what a helper returns before using it.

## Your instructions come first

Your request has priority over a skill's usual way of working. If you ask for a shorter report or a smaller task, the skill should work within that.

You may also keep instruction files in your workspace that your agent reads automatically. They can change what the agent may read, change, or do. Your request has priority over them too.

Two things stay, whatever you ask for: the evidence behind each claim, and an honest statement of limits. Even a short report tells you what wasn't checked.

If a skill does something you didn't expect, see [what can take priority over a skill](troubleshooting.md#when-something-outranks-the-skill).

## Choices the principles leave to you

Some decisions are yours. For example, you decide whether the agent may start helpers, and how many may run at once. If you say so in your request, the agent doesn't need to ask.

There's one exception. If your request allows the agent to look something up, a helper may do that lookup without a separate question. The helper only finds a fact. It changes nothing, and it reaches nothing the agent couldn't reach itself. It must also cost less to run.

You can copy these requests:

- **"Use helper agents where they help, and coordinate the work."** The agent may now start helpers, if the app you use supports them. It still needs a good reason for each one, and it runs them one at a time.
- **"Coordinate the work with up to two helper agents at a time."** This is a limit, not a target. The agent runs two at once only when waiting would do harm and you could accept losing both results. It never goes over your limit.
- **"Write a handoff so a fresh session can continue this work."** A handoff is a note for the next session. It contains what that session can't find by itself: the work that's left, what you allowed, and the decisions you still need to make.
- **"Is it cheaper to continue here or in a fresh session?"** The agent answers, then waits for you to choose. It tells you whether this session can continue. If it can't, it tells you why and what would help:
  - If the session has become too full to work reliably, it offers a handoff to a fresh session.
  - If the work is too big for one session, it tells you which parts this session can finish.
  - If the work is waiting for your decision, a fresh session won't help. The agent tells you what it needs from you.

## Progress you can check

While it works, the agent keeps a checklist called a progress register. The register shows which of the skill's pages the agent has read, which rules apply to your task, and whether each one is met.

You can ask to see the register at any time. The agent can't call the work complete while something on the list is unmet or unchecked. It reports that gap to you. The register belongs to the session. It isn't a file the skill leaves behind.

If you need to [report a problem](feedback.md#ask-the-agent-to-draft-a-problem-report), the register is useful evidence.

## What a skill cannot promise

> [!CAUTION]
> A skill is guidance, not a guarantee. An agent can skip it, misunderstand it, or follow only part of it, and a skill can have its own defects. Stay involved: review the evidence and changes it shows you, and check anything high-impact yourself before you accept it, act on it, or publish it.

A skill doesn't give the agent new permissions, tools, or access. The result still depends on the AI model, the app you use, your request, and what the agent can reach. If the agent can't run an important check, it should tell you. It shouldn't present the work as finished.

If a session doesn't match this page, the [troubleshooting guide](troubleshooting.md) helps you find out why. The [feedback guide](feedback.md) explains how to report it. Those reports help improve the collection.
