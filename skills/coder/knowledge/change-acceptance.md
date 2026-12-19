---
kind: guidance
title: What a finished change is held to
---

A change is finished only when it passes every check below. They are read against the final diff and its evidence, as a whole and including increments already reported complete to earlier requests, by whoever answers for the change: the agent reporting it complete reads the diff itself, including every part another agent wrote, and a review applies the same checks to the change it was given. Checks that tools run establish the behavior they exercise, not these.

- **Contract:** every acceptance criterion has decisive current evidence or is reported unverified beside the missing check.
- **In place:** what an existing surface already did was changed in that surface, with no second surface beside it.
- **Scope:** every movement in the diff belongs to the requested outcome, its verification, or the correction of something this change broke.
- **Structure:** each added unit, abstraction, boundary, selector, and dependency is required by something that can be named; no fact, rule, or responsibility gained a second owner or a parallel mechanism; and the project's adopted dependency direction and ownership boundaries hold, or the departure is a decision someone made and stated.
- **Names:** each added or changed name tells a reader who has not seen the definition what the thing is.
- **Style:** the added code matches the code around it and the diagnostics reported on it.
- **Tests:** each added or changed assertion observes something a consumer is promised and would still pass if the code were rebuilt with every consumer seeing the same, and no production code exists only so that a test can reach in.
- **Consequences:** each premise the change retired was followed to everything resting on it; nothing it superseded survives beside its replacement, such as a mechanism, a second representation of one fact, or state kept for a superseded design; no consumer was missed; and no compatibility or migration work is left unfinished.
- **Residue:** nothing temporary remains, such as a probe, debug output, a focused or skipped test, or a comment or document the change made untrue.

The pages this task lists own the rule behind each check; the check is only whether the finished change meets it. For a change this work makes, decide each check on its own, against the rule its owning page states, and record it in re-readable working state with one disposition, passed, corrected, retained with a stated reason, or reported open beside the claim it limits, together with the parts of the final diff it was decided on, such as each added or changed test with the promise it observes. A disposition shared by several checks, or naming no part of the diff, decides none of them. A check without a disposition bars reporting the change complete. In a review, a failed check is a candidate finding.
