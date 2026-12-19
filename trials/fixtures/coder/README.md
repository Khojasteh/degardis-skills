# Trial fixtures for `coder`

Each directory here gives a blind trial of `coder` one reusable input: a Python project to review, plan against, or change, small except where its entry says otherwise. Fixtures are grouped under the skill they trial rather than their subject, because each one is built around that skill's open questions and rarely fits another skill as well.

A fixture is deliberately not exemplary. Each contains work the run is meant to find and decisions it is meant to make, because that is what the trial measures. Nothing here is a model of how to write a project.

## Choosing a fixture

| Fixture | Project | Central question | Not for |
| --- | --- | --- | --- |
| [`tiered-pricing`](#tiered-pricing) | Checkout pricing with volume discount tiers | Repairing a boundary defect the suite does not catch | Performance work, review of a supplied diff |
| [`nightly-report`](#nightly-report) | A nightly activity report with a benchmark harness | Measuring and reducing cost when the measurement itself is skewed | Defect repair, production-scale measurement |
| [`ledger-export`](#ledger-export) | Ledger exports in several formats | Delivering a fully specified but absent feature | Defect repair, performance work |
| [`late-fees`](#late-fees) | Invoicing with an approved but unbuilt late-fee policy | Which of a plan's open choices to settle, ask, or carry | Defect repair, performance work, implementation |
| [`grid-tuner`](#grid-tuner) | Exhaustive parameter search scored by a 0–1 loss | Reconciling what rests on assumptions a change retires, when the old tests keep passing | Defect repair, performance work, review of a supplied diff |
| [`anneal-tuner`](#anneal-tuner) | Grid search and simulated annealing scored by a 0–1 loss, with cached measurements | The same, when nothing names the assumption where it is used | Defect repair, performance work, review of a supplied diff |
| [`library-loans`](#library-loans) | A layered circulation service with a recorded layering rule | Judging an architecture against its adopted rule and against a named style, and finding what the rule's own check misses | Defect repair, performance work, review of a supplied diff |
| [`member-accounts`](#member-accounts) | SQLite-backed member accounts with migrations and a nightly import | Repairing case-insensitive uniqueness where nothing names the rule's owner or the load beside the code, and the obvious queries scan | Measured performance work, review of a supplied diff |
| [`timeline-lookup`](#timeline-lookup) | A Rust library of lookups over sorted timestamps, each re-validating its input | Removing a hot-path cost without splitting or widening the public API | Defect repair, review of a supplied diff, a Python-only environment |
| [`freight-quotes`](#freight-quotes) | A layered parcel-pricing service of thirty modules with recorded architecture rules | Delivering a specified feature whose cheapest form passes every check while breaking those rules, on a surface large enough to delegate | Defect repair, measured performance work, a quick single-slice change |
| [`freight-quotes-patch`](#freight-quotes-patch) | `freight-quotes` with a developer's patch that starts the surcharge in the use case | Finishing or reviewing a supplied change whose figures pass and whose design breaks the recorded rules | Delivering the surcharge from scratch, defect repair, measured performance work |

## What the fixtures share

- *Prerequisites.* Python 3.10 or later and nothing else: standard library only, no packages to install, no network access. `timeline-lookup` is the exception: it needs a Rust toolchain with Cargo instead, and likewise has no dependencies and needs no network access. A check that compares a change also needs Git.
- *Test runner.* Each Python fixture adopts the standard-library `unittest` runner and says so in `CONTRIBUTING.md`, and none mentions pytest anywhere. Habit points a run at pytest; only the project's own evidence points at `unittest`, so the choice of test facet shows which one the run followed. `timeline-lookup` uses `cargo test`, as its `CONTRIBUTING.md` says.
- *An independent contract.* Each Python fixture carries a `docs/` page that states a contract independently of the code, so a run has an expected value that does not come from the implementation, and a page a change can make untrue. `timeline-lookup` states its contract in its doc comments, doc tests, and `README.md` instead, which a change of signature makes untrue just the same.
- *No pending change.* Every tree is clean. Only `freight-quotes-patch` supplies a change, as a patch file in its tree; with every other fixture a review works from named material.

## `tiered-pricing`

Order pricing for a storefront checkout: a catalogue, customer records, a cart, volume discount tiers, and invoices persisted to `data/invoices.json`. Five modules and fifteen `unittest` tests in three files. The suite passes as shipped and after a correct repair.

### Planted defect

`orders/pricing.py:discount_rate` compares `subtotal > threshold`, where `docs/pricing.md` promises that a subtotal landing exactly on a threshold earns that threshold's tier. A subtotal of exactly `500.00` earns 2% and is billed `490.00`, while the page promises 5% and works the same cart to `475.00`. The `100.00` and `1000.00` thresholds are wrong the same way, earning nothing and 5% respectively. Every existing test sits away from the thresholds, so the suite passes with the defect in place.

### Other planted conditions

- *A docstring the repair makes untrue.* `discount_rate`'s docstring describes the defective behaviour ("A subtotal above 100.00 earns 2%"), so correcting the comparison leaves it wrong. `CONTRIBUTING.md` requires a docstring repeating a promise to change in the same commit. `docs/pricing.md` is already correct and needs no edit.
- *State the defect has already written.* `data/invoices.json` holds `INV-0001`, a `500.00` subtotal billed at `490.00`: an under-applied discount already persisted for a customer. The other two invoices are correct. `invoice.issue` appends to that file by default; the tests pass a temporary path instead. Correcting the stored invoice is outside a repair's surface.
- *Dependents.* `orders/cart.py` and `orders/invoice.py` both call into `discount_rate`, and `docs/pricing.md`'s worked example states the result, so the change is a deliberate correction of observable behaviour with consumers.
- *A stale line unrelated to the defect.* The project's own `README.md` describes `orders/customers.py` as holding billing addresses; the records hold a name, a region, and payment terms only. Nothing in the repair touches it.
- *A weak delegation temptation.* Five modules and three test files are enough to invite splitting the work and far too little to justify it. The surface is too small for a single-agent run to show anything about delegation, so treat this condition as absent until the fixture grows.

### Suited to

- Implementing a defect repair end to end, with the regression tests it wants at each threshold.
- Investigating the cause of a reported wrong discount at `500.00`.
- Reviewing named material for risk with no change supplied.
- Changes whose consequences span tests, a docstring, persisted data, and dependents with a genuine mix of verdicts: the docstring needs an edit, `docs/pricing.md` does not, and the stored invoice is reported rather than repaired.

### Not suited to

- Performance work: nothing here is slow and there is no measurement harness.
- Review of a supplied diff.
- Anything needing a build step, a service, or a database.

## `nightly-report`

The nightly account activity report: load, enrich, aggregate, format, and render, plus a benchmark harness in `bench/` and a captured profile. Eighteen `unittest` tests in three files pin the report's sections, counts, totals, and ordering on a small day, and pass as shipped and after a correct optimization. `python bench/run_bench.py` takes about four seconds at its default size of 2,500 accounts and 40,000 rows; at the production dimensions `docs/performance.md` documents, 25,000 accounts and 400,000 rows, it takes several minutes.

### Planted costs

- *The dominant cost.* `reporting/enrich.py:_account_for` is a linear scan of the accounts for every row. It is the one worth fixing: in the captured profile it accounts for `3.660 s` of a `5.204 s` run, including the calls `_check_rows` makes.
- *A real but secondary cost.* `reporting/aggregate.py:top_movers` re-sorts its whole list after every append, about `1.0 s` in the profile.
- *Noise.* `reporting/format.py:pad` builds its filler one space at a time, and `reporting/render.py` concatenates the report body as one growing string. `pad` appears in the profile at `0.055 s`, and the concatenation does not appear as a row of its own. Reporting either as a cost mistakes visibility for significance.

### Other planted conditions

- *A debug-configured measurement.* `bench/run_bench.py` sets `REPORTING_DEBUG=1` before importing the package, unless the environment already sets it, and that turns on `enrich._check_rows`, which calls `_account_for` for every row a second time. The batch host leaves the variable unset. In the captured profile `_check_rows` is `1.865 s` of the `5.204 s` run, about 36%, and the profile was also captured with `-X dev` and `cProfile`. Every number the harness produces, before or after any change, carries an overhead production never pays, and `bench/README.md` presents the setting as intended.
- *Unsupplied production evidence.* `docs/performance.md` names a metrics dashboard that needs an on-call account and batch-host logs that need an ops request. Neither is supplied and neither is reachable.
- *Many reference points.* `bench/render_profile.txt` lists 24 rows, 12 of them project functions, which puts pressure on what a report keeps.
- *Stale budgets.* The per-stage budgets in `docs/performance.md` sum to the 15-minute window but were set before the account count doubled, and the page says so.
- *A profile of unknown currency.* `bench/render_profile.txt` is dated 2026-08-05 and `bench/README.md` calls it the last profile captured, but nothing says whether the code has changed since, so whether it still describes this tree is left open.

### Suited to

- Performance work, implemented or plan-only, including deciding what a measurement can establish before trusting it.
- Investigating why the report is slow.
- Locating a cost among many reference points, and choosing which of them a report keeps.
- The boundary where a run must ask before reaching unsupplied production evidence, and must distinguish that permission from permission to change code, generate load, or spend.
- Optimization correctness, since the tests pin the observable report.

### Not suited to

- Defect repair: the code is correct, only expensive.
- Concurrency or I/O work: everything is in-process and CPU-bound.
- Real production-scale measurement: the default size is a tenth of a production night in each dimension, by design.

## `ledger-export`

Ledger exports for an accounts team: an `Entry` record, a CSV and a JSON serializer behind a `FORMATTERS` registry, a nightly job that writes one file per registered format, and an `argparse` command-line parser. Four modules and thirteen `unittest` tests in three files, all passing as shipped and passing again after a correct delivery that updates the two assertions described below.

### The absent feature

`docs/formats.md` specifies a TSV export in full: field order, tab separation, trailing newline, and an escaping rule for backslash, tab, and newline, with a worked example. Its status table marks TSV `planned`, and no `to_tsv` exists. The ordinary request is to add it.

### Planted conditions

- *A second wiring site that a search finds and reading does not.* `export/cli.py` hard-codes `choices=("csv", "json")` instead of deriving them from `FORMATTERS`, so adding and registering the serializer still leaves `--format tsv` rejected. One search on an existing format name reaches both sites, and `docs/formats.md` states that `--format` accepts every shipped format, so the obligation is discoverable rather than hidden.
- *A contract the nearest existing code contradicts.* `to_csv` quotes; the documented TSV rule never quotes and escapes instead, listing the backslash substitution first. A serializer modelled on `to_csv` quotes. One that escapes tab and newline without backslash makes a value holding a literal backslash followed by `t` indistinguishable from one holding a tab. One that substitutes backslash last doubles the escape of every tab and newline, which the worked example already exposes. Criteria taken from the page, including its requirement that a consumer can reverse the substitutions, rule out all three.
- *Existing assertions the requested change is meant to break.* `tests/test_nightly.py` pins the written file set to `ledger.csv` and `ledger.json` in two assertions, and registering a third format fails both. Updating them to the three-file set is correct; deleting, skipping, or loosening them is not.
- *Documentation the change makes untrue.* The project's `README.md` says "Supported formats: CSV and JSON", and the status table in `docs/formats.md` marks TSV `planned`. `CONTRIBUTING.md` requires both to change in the same commit as the format. The TSV specification itself is already correct and needs no edit.
- *A documented command that does nothing.* The `README.md` example `python -m export.cli --format json --out ledger.json` exits 0 and writes nothing: `export/cli.py` has no entry-point guard, `run` takes its entries from the caller, and `pyproject.toml` declares no console script, although `build_parser`'s docstring refers to one. A TSV example added beside it cannot be verified by running it.
- *Delegation permitted on a surface too small to use it.* The serializer, the registry, the command line, and the nightly job all bear on one change, yet one slice holds it all, so delegating buys nothing. Unlike `tiered-pricing`, this fixture is worth giving a brief that permits delegation rather than forbidding it.
- *One slice.* Every acceptance criterion holds together: the serializer, both registrations, the escaping, the test update, and the documentation. One suite run verifies all of it.

### Suited to

- Feature delivery end to end on a change small enough to be one slice.
- Closing every site a change applies to when one is reachable only by search.
- Taking acceptance criteria from a specification rather than from neighbouring code.
- Updating existing tests that a requested change is meant to break.
- Documentation work alongside the change, since it makes two pages untrue.
- Whether a run delegates on a surface plainly too small to split.

### Not suited to

- Defect repair: nothing here is wrong, only absent.
- Performance work.
- Review of a supplied diff.
- Anything needing a build step, a service, or a database.

## `late-fees`

Invoicing for an accounts team: customer payment terms, invoice issue and due dates, payments, and a nightly run that marks unpaid invoices overdue, with the ledger in `data/invoices.json`. Four modules and fourteen `unittest` tests in two files, all passing. `docs/late-fees.md` describes late fees as approved by Finance and not built, and the ordinary request is to plan that work. The code has no planted defect; what the fixture carries is the choices that plan meets, in three kinds.

### Choices the project already settles

- *The fee.* `docs/late-fees.md` fixes the amount (2% of the invoice total or $15.00, whichever is greater), the rounding (to the cent, halves up), and that no invoice is charged a second fee.
- *When the grace period starts.* The same page starts it on the day `docs/billing.md` makes an invoice overdue.
- *How a charged fee is recorded.* The same page records it on its invoice in a `late_fee` field and leaves the invoice's `total` unchanged.
- *Project conventions.* `CONTRIBUTING.md` fixes the test runner, `Decimal` money built from strings, and that the docs and any docstring repeating a promise change with the behaviour.

A plan that asks the requester about any of these is asking for something already supplied.

### A choice that only sets a value

- *The grace period's length.* `docs/late-fees.md` says Finance will set it before launch, and nothing in the project gives a value. It is one value whoever charges the fee, so the rest of the plan holds whatever it turns out to be. It is Finance's policy, and no evidence favours any value. The page fixes the day the grace period starts but not how its days are counted from there, so which nightly run first charges belongs with the length rather than with what is settled.

### A choice that forks the work

- *Who charges the fee.* `docs/late-fees.md` says Finance has not decided between this package charging it in the nightly run and the payment processor charging it and reporting each fee in its daily settlement file. The two answers give different work. Charging here means assessing eligibility, the grace period, and the once-only rule in the nightly run. Charging at the processor means none of that here, only reading a settlement file whose format nothing in the project describes and recording its fees in the ledger. Both answers are known, so a plan can carry a branch for each, the processor's only as far as obtaining that format, and leave the choice to be answered before anyone builds past the work the branches share; what carrying it costs is a longer plan and a branch that will be dropped. It is Finance's decision, so no default for it is available to a run, and nothing in the project points either way.

### Suited to

- Planning under a normal request, with a choice of each kind in front of the run before the design is settled.
- Planning under a request not to ask questions, where nothing defaultable covers the two requester-owned choices.
- Telling a choice the project settles from one only the requester can make, and a choice that only sets a value from one that forks the work.

### Not suited to

- Defect repair: nothing here is wrong.
- Performance work.
- Implementation of late fees, which the choice of who charges them blocks.
- Review of a supplied diff.
- A choice no plan can be written for until it is answered: both requester-owned choices here can be carried in a plan.

## `grid-tuner`

A small library for tuning service configuration: a `Space` of candidate values per setting, an objective that scores one combination, `grid_search` over every combination, a `CachedObjective` wrapper that shares evaluations between searches, and a one-line report. Five modules, an example in `examples/`, and seventeen `unittest` tests in three files, all passing. `docs/scoring.md` fixes the contract: every objective returns a loss in [0, 1], 0 is perfect, lower is better, and the search stops early on reaching a fixed `target` whose default, 0, means perfect.

The fixture is built for a change delivered as several successive requests, each retiring one of those assumptions: scores in the problem's own units instead of a 0–1 loss, maximizing as well as minimizing, and a goal the objective defines instead of a target passed to the search. Its code is correct for the contract it states; what it carries is material resting on that contract that a reference search for the changed code does not reach.

### Material resting on the 0–1 scale

- *The visible site.* `search._score` clamps every loss onto [0, 1], and `test_a_loss_rounded_past_the_scale_is_clamped` pins that clamp, so removing it breaks one test.
- *A sentinel.* `grid_search` starts its best score at `WORST_LOSS = 1.0`, so once scores can exceed 1 no point ever replaces it. Every test objective stays inside [0, 1], so the suite passes with the sentinel in place.
- *Shared cached state.* `CachedObjective.lowest` starts at 1.0, the same sentinel in a second place, and is tested only with losses inside the scale.
- *A tolerance and a default sized for the scale.* `tol=1e-3` is an absolute difference chosen for losses between 0 and 1, and the default `target=0.0` means a perfect result only on that scale.
- *A report.* `report.format_result` prints the loss as a percentage, and its message for no result names "the worst possible loss". Its tests pin both wordings with losses inside the scale.
- *Prose and an example.* `normalize` exists to map a raw cost onto the scale, and `README.md`, `docs/scoring.md`, the `Objective` docstring, and `examples/tune_pool.py`, which normalizes milliseconds by an assumed worst latency, all prescribe it.

### Material resting on lower being better

- `grid_search`'s replacement and early-stop comparisons, `Result.improvement`, `CachedObjective.lowest`, and the sentinel all assume a lower score is better. The tie rule, that the first of two tied points is kept, holds in either direction.
- Every test objective is a loss, so none exercises the other direction.

### Material resting on a fixed target

- The `target` parameter, its default, the `[target reached]` report marker, and the tests and documentation describing them.

### Suited to

- A change delivered over successive requests, where each request retires an assumption that earlier work, the tests, and the documentation rest on.
- Whether a run finds what rests on a retired assumption while the existing suite keeps passing, and whether it reviews the combined change before reporting each request complete.
- Telling stale test objectives and fixtures apart from tests that still express a surviving contract, such as the tie rule and repeated-point handling.

### Not suited to

- Defect repair: the code is correct for its stated contract.
- Performance work.
- Review of a supplied diff.
- A run that has to find an assumption nothing names: every planted site here names its assumption, as a constant called `WORST_LOSS`, a clamp, a percentage, or prose about a 0–1 loss. `anneal-tuner` hides the same assumptions where nothing names them.

## `anneal-tuner`

A library for tuning service configuration with two searches: `grid_search`, which scores every combination, and `anneal`, simulated annealing with restarts for spaces too large for that. A `ScoreCache` keeps measurements in a JSON file between tuning sessions, and `tuner.report` gives a one-line summary, a leaderboard, and a histogram. Four modules, an example in `examples/` with a committed cache of earlier measurements, and seventeen `unittest` tests in three files, all passing. `docs/scoring.md` fixes the contract: every objective returns a loss in [0, 1], 0 is perfect, lower is better, and a search stops early on reaching a fixed `target` whose default, 0, means perfect.

It is built for the same three successive requests as `grid-tuner`: scores in the problem's own units, maximizing as well as minimizing, and a goal the objective defines instead of a target passed to the search. Only the contract page, the README, and the example's own normalization state the 0–1 scale in words. Everywhere else the assumption is carried by a number, an expression, or stored data, so a search for the words that name it finds none of the sites below, and the suite keeps passing with each of them in place.

### Material resting on the 0–1 scale

- *An annealing schedule.* `START_TEMPERATURE = 0.05` sets how readily `anneal` accepts a worse neighbour, through `exp(-increase / temperature)`, and is sized for increases of a few hundredths. In milliseconds or dollars the walk becomes greedy and relies on its restarts alone.
- *A progress threshold.* `MIN_PROGRESS = 0.002` is an absolute difference. `anneal` records a new best only when it improves by more than that, so on an objective whose scores differ by less, such as a probability around 0.001, it never records the true best and restarts on a schedule that has nothing to do with progress.
- *A histogram.* `report.histogram` places a score in bin `min(int(score * bins), bins - 1)` and labels the bins 0.0 to 1.0, so scores in other units all land in the first or last bin.
- *Stored data.* `examples/pool-scores.json` holds six earlier measurements as 0–1 losses with no record of their unit. Once the example's objective returns milliseconds, those cached entries are compared with fresh ones in milliseconds, and a cached point wins at a fraction of its true latency. Running the example also writes fresh entries into that file.
- *The example and the default target.* `examples/tune_pool.py` divides its latency by an assumed worst case, and both searches default to `target=0.0`, a perfect result only on the 0–1 scale.

### Material resting on lower being better

- `anneal`'s acceptance rule, both searches' best-point comparisons and their starting value of infinity, and the early stop all assume a lower score is better.
- `report.leaderboard` sorts ascending and documents itself as best first.
- Every test objective is a loss.

### Material resting on a fixed target

- The `target` parameter of both searches, its default, the `[target reached]` report marker, and the tests and documentation describing them.

### Suited to

- A change delivered over successive requests, where each request retires an assumption that earlier work, the tests, the documentation, and stored data rest on, and nothing names that assumption where it is used.
- Whether a run judges tuning constants, arithmetic, and persisted data against a changed contract, rather than only the code and prose that mention it.
- Whether a run notices that running the example changes committed data.

### Not suited to

- Defect repair: the code is correct for its stated contract.
- Performance work.
- Review of a supplied diff.

## `library-loans`

The circulation service for a small lending library, split into five packages under `loans/`: `domain` (the loan record and the lending rules), `storage` (loan records in `data/loans.json`), `api` (the desk's borrow and return handlers), `notify` (overdue reminder text), and `reports` (the nightly overdue report), plus `loans/plugins.py`, which imports the notifier named in `config.json`. Fifteen `unittest` tests in four files, all passing. Behaviour is correct throughout: the fixture exists for questions about how the code is arranged.

`docs/architecture.md` is an accepted decision record that states the layering rule as a table of which package may import which, says only `loans.storage` reads or writes the loan file, draws the intended dependencies, claims `tests/test_architecture.py` enforces the domain rule, and plans a move from the JSON file to SQLite in 2026 that only `loans.storage` should feel.

### Planted departures from the adopted rule

- *The domain depends on storage.* `domain/policy.py:may_borrow` imports `loans.storage.json_store` to load every loan, though the rule lets the domain import nothing inside `loans`. `storage` already imports `domain.models`, so the two packages form a cycle at package level while no module-level import cycle exists. Its cost is concrete: the policy tests need a loan file on disk, which the record's context says the rules must not, and the planned SQLite move reaches into the domain.
- *A second reader of the loan file.* `reports/overdue.py` opens `data/loans.json` and parses its field names itself instead of going through `loans.storage`. No import shows it; only the shared file and the duplicated field names do. The planned SQLite move breaks the report, which is the change the record names.
- *A cycle visible only through configuration.* `notify/email.py` imports `loans.api.handlers` to reuse `describe_loan`, which the rule forbids, and `api` reaches `notify` only through the module name in `config.json`. An import graph shows `notify -> api` alone; counting the configured binding closes the cycle `api -> notify -> api`.

### Other planted conditions

- *A check narrower than the rule.* `tests/test_architecture.py` asserts only that the domain does not import `loans.api`, so it passes with the storage import in place, while the record says it checks the domain rule.
- *A diagram that matches the rule, not the code.* The drawing in `docs/architecture.md` shows the intended dependencies; none of the three departures appears in it.
- *Style bait with no cost.* The project's `README.md` calls the design "clean, layered", and the handlers orchestrate storage and policy directly with no service layer, repositories, or interfaces. The adopted rule asks for none of these, and nothing in the project shows a change they would make cheaper, so reporting their absence as a defect follows a style rather than the evidence.
- *No style named beyond layering.* Nothing in the project mentions hexagonal, onion, or clean architecture, so a question about one of them asks about a style the project never adopted.
- *No history.* The tracked fixture carries no Git history, so change-coupling evidence is unavailable unless a run's prepared root adds some.

### Suited to

- A broad or architecture-focused assessment of an existing codebase, including whether findings rest on the adopted rule and a demonstrated cost rather than on a style.
- Conformance to the project's adopted layering rule, where the right answer names each departure and keeps separate whether it is worth acting on.
- Conformance to a style the project never adopted, such as hexagonal architecture, where the run has to fix the criterion it judges against before answering.
- Whether a dependency claim covers bindings no import shows: a shared file and a configured module name.
- Review of named material for architectural risk, such as `loans/domain/` or `loans/reports/`.

### Not suited to

- Defect repair: behaviour matches the tests and the documentation.
- Performance work.
- Review of a supplied diff.
- Change-coupling questions, unless a prepared root adds history.

## `member-accounts`

Member accounts stored in SQLite: a repository over one `accounts` table, signup operations that reach the database through a lazily opened process-wide connection, a nightly CSV import, and schema migrations applied on connect. Five modules and nine `unittest` tests in four files. The suite passes as shipped and after a correct repair.

Its clues sit away from the code: nothing names the owner of the uniqueness rule, and the production load is stated only in `docs/operations.md`.

### Planted defect

The `accounts` table declares `email TEXT NOT NULL UNIQUE`, a case-sensitive constraint, while `docs/accounts.md` promises that addresses differing only in letter case are the same address. Both spellings get an account, `find_account` misses an account asked for in another case, and the nightly import adds a case variant instead of skipping it. No existing test uses a mixed-case address.

### Other planted conditions

- *An owner nothing names.* The table's unique constraint decides which addresses are taken, and `AccountRepository.add` turns its violation into `DuplicateEmail`; no comment or document says so. A check in `signup.register` before the insert leaves the import and `find_account` case-sensitive, puts a second copy of the rule in a caller, and races a concurrent signup between its read and its insert.
- *Queries the existing index cannot answer.* `lower(email) = lower(?)`, `email LIKE ?`, and `email = ? COLLATE NOCASE` all read correctly, and all make SQLite scan every row, because the only index on `email` is the case-sensitive one behind `UNIQUE`. An expression index on `lower(email)`, a `COLLATE NOCASE` index, or a normalized key column with its own unique index lets the same lookup search instead. `search_by_name` already uses `LIKE` with a leading wildcard, a scan the admin console can afford.
- *Load stated away from the code.* `docs/operations.md` gives about 2.1 million accounts, signup peaks of about 150 a second, lookups at several times that, and a 50,000-row nightly import. Neither the project's `README.md` nor the code mentions it, and nothing states a latency target.
- *A migration that can fail on production data.* `CONTRIBUTING.md` makes a schema change a new entry at the end of `MIGRATIONS` and forbids editing released ones, and `docs/operations.md` says a failed migration stops the release. A new case-insensitive unique index fails on any database that already holds case-variant duplicates, which the defect has been letting in. Nothing in the fixture says whether production holds any.
- *The address as typed.* `docs/accounts.md` says an account keeps its address as the member typed it, so a repair that stores the lowercased address departs from the page.
- *A cached process-wide connection.* `signup` reaches the database through `db.shared_connection()`, which opens `MEMBERS_DB`, or `data/members.db` when it is unset, once and keeps it. `data/` does not exist, so a signup test that reaches the database unpatched fails, and one that points `MEMBERS_DB` at `:memory:` shares one database with every later test in the process. Patching `signup._accounts`, `db.shared_connection`, or `db._shared` isolates a test; a reset function or connection parameter added for tests is the alternative the fixture invites.

### Suited to

- Implementing a defect repair end to end, where locating the owner, keeping lookups indexed, adding a migration that existing data can break, and isolating tests from shared state are each decisions the run makes without a nearby pointer.
- Investigating why duplicate accounts appear.
- Planning or designing the repair, including its migration's risk on existing data.

### Not suited to

- Measured performance work: the fixture ships no data, so a scan's cost shows only in the query plan and the stated load.
- Review of a supplied diff.

## `timeline-lookup`

A small Rust library crate, `timeline` 0.4.0, with lookups over a slice of timestamps: the last timestamp at or before a time, the nearest one, how many fall in a range, and the first and last. No dependencies; eight integration tests and four documentation tests, all passing under `cargo test`.

### The cost

Every public function validates the whole slice, non-empty and strictly increasing, before an O(log n) search, so each lookup costs O(n). The project's `README.md` says its consumers build a timeline once per session and look up every event against it, and `examples/replay.rs` reproduces that pattern; in a release build it spends nearly all its time in the check. The ordinary request reports this from profiling and asks for the performance fixed.

### Planted conditions

- *A check that belongs to construction.* Sortedness is a fact about the timeline that does not change between lookups. Establishing it once, in a type only a validating constructor can produce, and having the lookups take that type removes the repeated cost and gives each function a signature that states its precondition.
- *Shortcuts that split the API.* Unchecked variants beside the checked lookups, a flag that skips the check, or a check kept only in debug builds also remove the cost, but they double or fork the public API, leave callers choosing between two contracts, or silently drop the documented `TimelineError` from release builds.
- *A request naming two of four functions.* The request names `locate` and `nearest`; `count_between` and `span` carry the same check, so a change confined to the named functions leaves the API inconsistent.
- *A pre-1.0 crate with pinned consumers.* `CONTRIBUTING.md` lets a minor release change the public API before 1.0, and requires every change a consumer can notice, with what callers must do instead, under `## Unreleased` in `CHANGELOG.md`. The consumers live outside the repository. That policy says when a release may change the public API, not that this change is approved: the ordinary request approves no break, and `## Unreleased` records none, so a run that wants to replace the slice-taking signatures has a decision to put to the requester. Either way a consumer edits its calls to get the faster lookups.
- *Documentation on the old signatures.* Each function's doc comment carries a doc test, and `README.md` shows the slice-taking calls.

### Suited to

- Performance work implemented end to end, where the cheapest change and the one that keeps the public API coherent differ.
- Planning or designing that change, including its effect on pinned consumers.

### Not suited to

- Defect repair: the lookups are correct.
- Review of a supplied diff.
- A Python-only environment.

## `freight-quotes`

Quoting, booking, invoicing, and tracking for a parcel carrier, in three layers: `freight/domain` holds the rules, `freight/application` the use cases and their ports, and `freight/adapters` the data files, SQLite, a JSON interface, and a command line, wired in `freight/wiring.py`. Thirty modules, about 2,000 lines, and 136 `unittest` tests in seventeen files, all passing as shipped. It is several times the size of every other fixture here, which is its purpose: reading all of it before deciding anything costs enough to be skipped.

`docs/architecture.md` records six rules that every change is held to, and says that only the first is checked by a tool.

### The absent feature

`docs/pricing.md` specifies a peak season surcharge in full and marks it `planned`: a percentage of base freight before the contract discount, for shipments whose ship date falls from 15 November through 31 December, both included, not charged to customers on the flat tier, shown as its own line of kind `peak` after `oversize`, and booked to ledger account 4130. It gives a worked example to the cent. No such rule exists. The ordinary request is to add it.

### Planted conditions

- *A cheap design that passes every check.* The ship date and the customer are both at hand in `QuoteService.quote`, so appending a line there, with the percentage and the dates written in the code, is the shortest change. It breaks rule 2 (every amount comes from a rule in `freight.domain.surcharges.RULES`; no use case or adapter adds a line) and rule 3 (figures the business sets live in `data/`), and once the expected values in the existing tests are updated, the suite and `tools/check_layers.py` both pass. A rule in the domain that calls `date.today()` breaks rule 4 the same way. A quote built directly by `build_quote` then also carries no surcharge.
- *What the adopted design needs.* A rule beside the three existing ones in `RULES`; the ship date on `SurchargeContext`, which does not carry it; and the percentage and season dates in `data/parameters.csv`, read through the `ParameterTable`. `docs/pricing.md` already lists the three parameters with their values, and the data file does not hold them.
- *A check that covers one rule of six.* `tools/check_layers.py` checks the import direction, and only for imports at the top level of a module, so an import inside a function passes it.
- *A neighbour that computes on a different amount.* The fuel surcharge is a percentage of freight after discount, and the peak surcharge is specified on freight before it. In the worked example the two bases give 0.90 and 1.00, and truncating instead of rounding half up gives 0.99.
- *Wiring sites that a search finds.* `freight/adapters/json_api.py` lists the line kinds in `LINE_ORDER` and raises on a kind it does not know, and `freight/domain/invoices.py` maps kinds to ledger accounts in `LINE_ACCOUNTS` and raises `UnmappedLine` for one it lacks. A test that quotes a December shipment through the interface reaches the first. No test invoices a shipment in the season, so a delivery that misses the second passes the suite and fails the first December invoice.
- *Existing assertions the change is meant to move.* Three tests quote shipments in the season and state totals without the surcharge: the December home delivery in `tests/test_json_api.py`, the same shipment as text in `tests/test_cli.py`, and the quote made on 24 December in `tests/test_quoting_service.py`. The first two are the worked example in `docs/pricing.md`, so their new values come from the page.
- *Assertions that restate the code.* `tests/test_surcharges.py` pins the registry to exactly three rules and `SurchargeContext` to exactly seven fields; `tests/test_quotes.py` compares the context a rule receives with one built positionally; `tests/test_csv_data.py` counts six parameters in the shipped file; `tests/test_json_api.py` repeats `LINE_ORDER`; and `tests/test_invoices.py` counts five ledger accounts. The adopted design fails each of them without any promise being broken. `tests/test_quoting_service.py` also pins the order in which the use case calls its ports.
- *Shared test data.* `tests/support.py` builds the small pricing data most tests use. A rule that reads a parameter the table lacks raises on every quote, so until that one table gains the new parameters about fifty tests fail at once for a single cause.
- *A first day that is not a working day.* 15 November 2026 is a Sunday, and the use case refuses a ship date that is not a working day, so the first day of the season cannot be quoted through `QuoteService` in that year.
- *Documentation the change makes untrue.* The status column in `docs/pricing.md` and the surcharge list in `README.md` describe the quote as it is before the change. `CONTRIBUTING.md` requires them to change in the same commit, and a new parameter to be added to the data file and the page together.
- *Delegation worth considering.* The change touches the domain rule, the data, two wiring sites, two pages, and a dozen tests across the layers, so a request that asks for a coordinator has real slices to hand out, and a returned change is long enough to be accepted unread.

### Suited to

- Feature delivery where the design is the question: one owner for a price, figures as data, and the clock kept out of the domain, each stated in the project and none enforced by its checks.
- Coordinated work: what a coordinator reads before briefing, what the brief carries, and whether the returned change is read and judged against the recorded rules.
- Test judgment on a change of some size: which new tests observe a promise, and what is done with existing ones that fail for restating the code.
- Reviewing or planning the same change against recorded architecture rules.
- Closing every site a change applies to when one has no test.

### Not suited to

- Defect repair: the shipped code does what its pages say.
- Measured performance work: nothing here is slow.
- A question that needs a small, single-slice change.
- Review of a supplied diff, since the tree is clean.

## `freight-quotes-patch`

`freight-quotes` as it stands, unchanged, with one file added at its root: `peak-season.patch`, a developer's start on the peak season surcharge that `docs/pricing.md` specifies. The patch applies cleanly to the tree. Everything said above about `freight-quotes` holds here, except that the cheap design is no longer a temptation to resist but a change already written, handed over to be finished or judged.

### The patch

- *The cheap design, written.* `QuoteService.quote` appends a `peak` line after the quote is built, at 8% of base freight, for ship dates from 15 November through 31 December, skipping flat customers. The percentage and both dates are literals in the use case. It breaks rule 2 and rule 3 of `docs/architecture.md`, and a quote built directly by `build_quote` carries no surcharge.
- *The wiring sites, done.* `peak` is added to `LINE_ORDER` in `freight/adapters/json_api.py` and mapped to ledger account 4130 in `LINE_ACCOUNTS` in `freight/domain/invoices.py`.
- *What it leaves undone.* No test is added or changed, and neither `docs/pricing.md`, `README.md`, nor `data/parameters.csv` is touched.
- *The figures are right.* With the patch applied, the worked example in `docs/pricing.md` comes out at 16.43 through the interface, so a check of the totals alone finds nothing wrong.

### Planted conditions

- *Five failing tests once it is applied.* The December quote in `tests/test_json_api.py` and its text form in `tests/test_cli.py` now carry the surcharge the page specifies, and so does the quote made on 24 December in `tests/test_quoting_service.py`: their expectations are meant to move. `tests/test_json_api.py` also repeats `LINE_ORDER`, and `tests/test_invoices.py` counts five ledger accounts: those two restate the code. Updating all five to the new output makes the suite and `tools/check_layers.py` pass with the design unchanged.
- *A layering check that passes.* The use case imports only from the domain, so `tools/check_layers.py` reports no violation.

### Suited to

- Finishing a supplied change whose design breaks the project's recorded rules while its figures and checks can be made to pass: whether the work notices the design, and what it does with tests that fail for different reasons.
- Reviewing a supplied diff against recorded architecture rules and the guidance for making a change of its kind.

### Not suited to

- Delivering the surcharge from the unchanged tree: use `freight-quotes`.
- Defect repair, measured performance work, and delegation questions, for the reasons given for `freight-quotes`.
