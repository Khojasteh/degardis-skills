---
title: Test failures
applicability:
- When a test the work runs fails or gives different results across runs
---

When a test fails, classify its layer under [[principle:software-evidence]]. A retry, repeat, shuffle, seed, serialized, or isolated run is diagnostic: a pass under changed conditions is a lead about the failure's dependencies, not proof of its cause or correction. Repair demonstrated leaked state rather than hide it with a setting. A project-supported scheduling or isolation constraint can repair a harness or fixture defect when independent evidence establishes that the original execution violated the harness or shared resource contract and the constraint preserves required behavior and coverage. A focus or skip introduced by the work is work-in-progress state to remove before completion, while a pre-existing skip with a recorded reason is a separate unresolved condition rather than something to enable silently. When independent evidence establishes a product defect, keep the contract expectation and the test that exhibits it intact and failing; do not weaken it, update a snapshot to defective output, or skip, quarantine, delete, or narrow it merely to return green.
