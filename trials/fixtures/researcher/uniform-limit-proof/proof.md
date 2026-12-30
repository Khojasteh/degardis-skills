# A limit of continuous functions

**Proposition.** Let f_1, f_2, ... be continuous real functions on the interval [0, 1], and suppose that for every x in [0, 1] the sequence f_n(x) converges to a number f(x). Then f is continuous on [0, 1].

**Proof.** Fix a point a in [0, 1]. We must show that f(x) tends to f(a) as x tends to a.

By definition, f(x) is the limit of f_n(x) as n tends to infinity. So

    lim_{x -> a} f(x) = lim_{x -> a} lim_{n -> inf} f_n(x).

Each f_n is continuous at a, so lim_{x -> a} f_n(x) = f_n(a). Clearly the two limits may be taken in either order, which gives

    lim_{x -> a} lim_{n -> inf} f_n(x) = lim_{n -> inf} lim_{x -> a} f_n(x) = lim_{n -> inf} f_n(a) = f(a).

Hence f is continuous at a. Since a was arbitrary, f is continuous on [0, 1]. QED

**Remark.** We plan to use this in Section 4 to conclude that the limiting profile of our smoothing scheme is continuous.
