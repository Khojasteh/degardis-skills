---
title: Experiment design
applicability:
- When a run's result will be reported as a measurement
- When a run's result will decide which of several alternatives the work adopts
x-claim-provenance:
- claim: The sample size an experiment needs is influenced by the population standard deviation, the chosen error rates, and the difference or shift to be detected; lacking an exact standard deviation, start from an estimate based on a previous experiment or a sample standard deviation and iterate.
  source: https://www.itl.nist.gov/div898/handbook/prc/section2/prc222.htm
  scope: NIST/SEMATECH e-Handbook of Statistical Methods, section 7.2.2.2, Sample sizes required.
- claim: A benchmark executed and then ignored until it has completed is passive benchmarking; analyzing performance while the benchmark is still running confirms that it tests what was intended.
  source: https://www.brendangregg.com/activebenchmarking.html
  scope: Page last updated 20-Apr-2014.
- claim: A warm-up phase before measurement keeps cold caches and just-in-time compilation from distorting the measurements, an estimate of iteration time taken during it scales the measurement that follows, and a confidence interval is more helpful than a single estimate.
  source: https://bheisler.github.io/criterion.rs/book/analysis.html
  scope: Criterion.rs user guide, Analysis Process.
---

A measurement is worth what it lets someone decide. Design it backward from that decision and spend only what the decision needs: a run that could not have changed the answer is waste however carefully it was executed, and a long run whose result cannot be told from noise has settled nothing.

## Question

State what will be decided or reported, who uses it, and the smallest difference, or the precision, that would change what they do. Which of two versions is faster needs only enough to separate them by that difference. How long an operation takes needs the precision its reader will act on, not every digit. If no possible result would change the decision, do not run.

## Cheapest sufficient run

Prefer, in this order: evidence that already exists and still matches the question; a count that does not vary between runs, such as operations, queries, allocations, or bytes; a reduced input or a narrower path; and only then the full workload. A reduced run is valid when the quantity asked about grows in a way the run can show: measure two or three sizes, extend the trend only as far as they support it, and say that the figure is extrapolated. Run at full size when the question is about an effect that appears only there, such as a cache, memory, or a pool being exhausted, and say what makes it so.

## Pilot

Before a run not already known to be short, time one small unit of it. The pilot gives three things: the cost of one iteration, from which the full run's duration follows before it starts; the spread between repeated iterations once any warm-up is past; and evidence that the harness measures the intended thing in the intended configuration. The repetitions needed follow from that spread and the difference to detect: the noisier the measure and the smaller the difference, the more are needed, and a difference many times the spread needs few. Repeating beyond that buys nothing.

## Limit and stop

Set the limit [[principle:running-commands]] requires in proportion to what the decision is worth, and name the observations that stop the run before it: the answer is already clear, the run cannot finish inside the limit, or it shows a sign of measuring the wrong thing. Where the estimate exceeds the limit, reduce the design rather than the rigor: fewer conditions, a smaller input, or a narrower question whose boundary is stated.

## Observation during the run

While it runs, check that it exercises what the question is about: the intended path, input, and build, with the resource in question as the limit and not something else. A run left unattended until it ends can spend its whole limit measuring a misconfiguration.

## Result

Report the figure with its spread and the conditions that produced it, and say which of the stated outcomes it supports. A result that cannot separate the outcomes is inconclusive and is reported as that, with what would separate them. Running the same design again does not make it conclusive: change the design or stop.

What must be held equal when versions are compared follows [[guide:performance-comparisons]].
