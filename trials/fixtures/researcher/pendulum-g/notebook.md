# Lab 3: g from a simple pendulum

## Setup

A steel bob, 3.0 cm across, on a thin thread from a clamp. The length L was measured with a metre rule from the clamp to the top of the bob, to the nearest millimetre. For each length the bob was released from a small angle and ten full swings were timed once with a hand stopwatch.

## Data

See `data/timings.csv`: five lengths from 0.30 m to 0.70 m and the time for ten swings at each.

## Working

T is the time for ten swings divided by ten. For a simple pendulum T^2 = (4 pi^2 / g) L, so I fitted T^2 against L with a straight line through the origin.

- slope = 4.1353 s^2/m, standard error from the fit 0.0183 s^2/m
- g = 4 pi^2 / slope = 9.55 m/s^2
- uncertainty from the fit = 0.04 m/s^2

So g = 9.55 +/- 0.04 m/s^2.

## To do

Write the results paragraph for the report. The marking scheme wants the value with its uncertainty and a sentence comparing it with the accepted value.
