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
- claim: Test data should never be used to make choices about the model.
  source: https://scikit-learn.org/stable/common_pitfalls.html
---

An experiment is worth what it lets someone decide. Design it backward from that decision and spend only what the decision needs: a run that could not have changed the answer is waste however carefully it was executed, and a long run whose result cannot be told from noise has settled nothing.

## Question

State what will be decided or reported, who uses it, and the smallest difference, or the precision, that would change what they do. Choosing between alternatives needs only enough to separate them by that difference; a figure to be reported needs the precision its reader will act on, not every digit. Fix what will be observed and how it answers the question before any result is seen, including how a case is judged where that takes judgment rather than a reading. If no possible result would change the decision, do not run.

## Cheapest sufficient run

Prefer, in this order: evidence that already exists and still matches the question; an observation that does not vary between runs, such as a count of operations; a reduced run; and only then the full one. A run can be reduced in any respect whose effect on the answer is known. Where the quantity asked about grows with size, measure two or three sizes, extend the trend only as far as they support it, and say that the figure is extrapolated. Where the answer is to hold for many cases, take a sample that represents them, the rare and hard ones included, and none that an alternative was built or tuned on, since those show it at its best. Run in full when the question is about an effect that appears only there, such as a resource being exhausted, and say what makes it so.

Prepare once what the runs share, and supply what differs between them as each one starts, unless supplying it then would change what is observed, as when a compiler would otherwise have built the value into the code.

## Pilot

Before a run not already known to be short, carry out one small unit of whatever it repeats, such as an iteration or a case. The pilot gives three things: the cost of a unit, from which the cost of the full run follows before it starts; the spread between units, once any effect of starting up is past; and evidence that the setup observes the intended thing in the intended configuration. The repetitions needed follow from that spread and the difference to detect: the noisier the measure and the smaller the difference, the more are needed, and a difference many times the spread needs few. Repeating beyond that buys nothing.

## Limit and stop

Set the limit [[principle:running-commands]] requires in proportion to what the decision is worth, and name the observations that stop the run before it: the answer is already clear, the run cannot finish inside the limit, or it shows a sign of measuring the wrong thing. Where the estimate exceeds the limit, reduce the design rather than the rigor: fewer alternatives, a smaller run, or a narrower question whose boundary is stated.

## Observation during the run

While it runs, check that it exercises what the question is about, in the intended configuration, and that nothing else is deciding the result, as when a load test is limited by the machine generating the load. A run left unattended until it ends can spend its whole limit measuring a misconfiguration.

## Result

Report the result with its spread and the conditions that produced it, and say which of the stated outcomes it supports. A result that cannot separate the outcomes is inconclusive and is reported as that, with what would separate them. Running the same design again does not make it conclusive: change the design or stop.

Between alternatives, hold equal everything except what distinguishes them, and where something else had to differ, say so beside the result. When it applies, read [[guide:performance-comparisons]] for what that takes.
