---
title: GitHub Actions
category: Infrastructure and delivery
x-claim-provenance:
- claim: The pull_request_target event runs in the context of the default branch of the base repository; running untrusted code on this trigger may lead to security vulnerabilities; secrets are not passed to the runner when a workflow is triggered from a forked repository, and GITHUB_TOKEN has read-only permissions in pull requests from forked repositories.
  source: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows
- claim: The preferred approach to handling untrusted input in an inline script is to set the value to an intermediate environment variable, as a defence against script injection; an action lockfile supersedes SHA pinning for repositories that adopt it, and SHA pinning is offered for repositories that cannot.
  source: https://docs.github.com/en/actions/reference/security/secure-use
- claim: Events triggered by the GITHUB_TOKEN will not create a new workflow run, except that workflow_dispatch and repository_dispatch events always create workflow runs and certain pull_request events create runs that need approval.
  source: https://docs.github.com/en/actions/concepts/security/github_token
---

A workflow runs on an event, and the event decides whose code runs with whose access. A workflow triggered by `pull_request` from a fork runs the fork's code, receives no secrets, and gets a read-only token. One triggered by `pull_request_target` runs in the context of the base repository's default branch, where secrets are available, so a workflow on that trigger that fetches and runs the pull request's code hands the base repository's access to whoever opened the pull request. The same question, which revision's workflow file and which revision's code, applies to `workflow_run`, scheduled, and manually dispatched workflows.

Text from an event is input. A title, branch name, comment, or commit message expanded with `${{ }}` directly inside a `run:` script becomes part of the script before the shell sees it, which lets its author inject commands; passing the value through an environment variable keeps it data. The same holds for values written to the environment or output files that later steps read.

An action referenced by a tag or a branch runs whatever that reference points to on the day of the run, with the job's token and secrets. A full commit SHA, or an action lockfile where the repository has adopted one, fixes the code that runs. The job's `permissions` set what its token may do, and what it gets when none are declared depends on repository and organization settings.

Some behavior is easy to assume wrongly. A push or other event made with the workflow's own `GITHUB_TOKEN` does not start new workflow runs, with `workflow_dispatch` and `repository_dispatch` as exceptions, so a workflow that commits or tags does not trigger the checks that event would otherwise start. A step that fails stops its job unless conditions say otherwise, and `continue-on-error` or an `if: always()` step can leave a failed run reporting success. Jobs start on fresh runners and share nothing unless artifacts, caches, or outputs carry it, and a cache key that omits an input restores stale results.

A workflow file is exercised only by running it. Syntax checks and local runners cover expression and schema errors, but triggers, permissions, secrets, runner images, concurrency groups, and required-check settings take effect only on the hosting service, in the repository and branch they are configured for. Evidence about a workflow change is a run of that workflow on the event it is meant for, and a change to a workflow that gates merges, publishes artifacts, or deploys reaches beyond the repository's code.
