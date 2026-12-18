#!/usr/bin/env python3
"""
sim.py - single-CPU scheduling simulation for the paper
"The Next-Generation Operating System in My Mind:
 Probabilistic Policy over Deterministic Mechanism" (Section VIII).

Python standard library only (Python 3.8+).

Model (as described in Section VIII)
------------------------------------
* One CPU, discrete time (1 tick = 1 unit of CPU work).
* Poisson job arrivals at an offered load of 90 %.
* 90 % short jobs (size 1-5 ticks), 10 % long jobs (size 60-120 ticks).
* Each run lasts 20,000 ticks; results are averaged over seeds.

Schedulers
----------
rr        Round robin, quantum 4 ticks (classic baseline).
learned   "Learned-style" policy: every tick it runs the ready job with the
          smallest PREDICTED remaining time. The prediction of each job is its
          true remaining time times a fixed multiplicative log-normal noise
          factor (sigma = 0.7), which stands in for an imperfect learned model.
guarded   The same learned-style policy wrapped by the envelope of Algorithm 1:
          the proposed job a is dispatched only if V(S, a) holds, i.e. no ready
          job has waited more than W ticks unless a itself is that job.
          Otherwise the safe action a_safe(S) is dispatched (the job that has
          waited longest) and an intervention is logged.

Metrics (per run)
-----------------
short_resp   mean response time of completed short jobs
long_resp    mean response time of completed long jobs
max_gap      longest time (ticks) any job spent waiting without being run
interventions  number of ticks on which the envelope overrode the policy

IMPLEMENTATION CHOICES that Section VIII does not spell out (please keep these
consistent with the paper's text):
* "Response time" = completion time - arrival time. Only jobs that complete
  within the 20,000 ticks are counted.
* "Waiting gap" = number of consecutive ticks a job is in the system but not
  running (from arrival, or from the last tick it ran). Jobs still waiting at
  the end of the run are included in max_gap.
* "Waited more than W ticks" is tested at the start of each tick on that gap.
* Within one seed all three schedulers see the identical job sequence
  (same arrivals, sizes and noise factors), so comparisons are paired.

Usage
-----
    python3 sim.py                 # Table II (30 seeds) and window sweep (20 seeds)
    python3 sim.py --seeds 5       # quick test
    python3 sim.py --load 0.9 --ticks 20000 --window 200
"""
import argparse
import math
import random
import statistics

SHORT_RANGE = (1, 5)
LONG_RANGE = (60, 120)
P_SHORT = 0.9
QUANTUM = 4
NOISE_SIGMA = 0.7


def mean_size():
    return (P_SHORT * (sum(SHORT_RANGE) / 2)
            + (1 - P_SHORT) * (sum(LONG_RANGE) / 2))


def poisson(rng, lam):
    """Knuth's Poisson sampler (standard library only)."""
    limit, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= rng.random()
        if p <= limit:
            return k
        k += 1


def make_workload(seed, ticks, load):
    """Return {tick: [job, ...]}; a job is [size, noise, is_long]."""
    rng = random.Random(seed)
    lam = load / mean_size()          # arrivals per tick for the target load
    arrivals = {}
    for t in range(ticks):
        for _ in range(poisson(rng, lam)):
            if rng.random() < P_SHORT:
                size, is_long = rng.randint(*SHORT_RANGE), False
            else:
                size, is_long = rng.randint(*LONG_RANGE), True
            noise = math.exp(rng.gauss(0.0, NOISE_SIGMA))
            arrivals.setdefault(t, []).append((size, noise, is_long))
    return arrivals


class Job:
    __slots__ = ("arrive", "size", "left", "noise", "is_long", "gap")

    def __init__(self, arrive, size, noise, is_long):
        self.arrive, self.size, self.left = arrive, size, size
        self.noise, self.is_long = noise, is_long
        self.gap = 0                  # consecutive ticks spent waiting


def run(policy, arrivals, ticks, window=200):
    ready = []                        # jobs in the system
    done_short, done_long = [], []
    max_gap = 0
    interventions = 0
    rr_queue = []                     # FIFO order for round robin
    current, slice_used = None, 0

    for t in range(ticks):
        for size, noise, is_long in arrivals.get(t, ()):
            j = Job(t, size, noise, is_long)
            ready.append(j)
            rr_queue.append(j)
        if not ready:
            continue

        if policy == "rr":
            if current is None or slice_used >= QUANTUM:
                if current is not None:
                    rr_queue.append(current)
                current, slice_used = rr_queue.pop(0), 0
            chosen = current
        else:
            # learned proposal: smallest predicted remaining time
            chosen = min(ready, key=lambda j: j.left * j.noise)
            if policy == "guarded":
                # V(S, a): no ready job has waited more than `window` ticks,
                # unless a selects it.
                late = [j for j in ready if j.gap > window]
                if late and chosen not in late:
                    chosen = max(late, key=lambda j: j.gap)   # a_safe(S)
                    interventions += 1

        # execute one tick
        for j in ready:
            if j is chosen:
                j.gap = 0
            else:
                j.gap += 1
                if j.gap > max_gap:
                    max_gap = j.gap
        chosen.left -= 1
        slice_used += 1
        if chosen.left == 0:
            ready.remove(chosen)
            (done_long if chosen.is_long else done_short).append(t + 1 - chosen.arrive)
            if policy == "rr":
                current, slice_used = None, 0

    mean = lambda x: statistics.fmean(x) if x else float("nan")
    return {"short_resp": mean(done_short), "long_resp": mean(done_long),
            "max_gap": float(max_gap), "interventions": float(interventions)}


def summarize(rows, key):
    vals = [r[key] for r in rows]
    sd = statistics.stdev(vals) if len(vals) > 1 else 0.0
    return statistics.fmean(vals), sd


def experiment(policy, seeds, ticks, load, window):
    rows = []
    for s in seeds:
        rows.append(run(policy, make_workload(s, ticks, load), ticks, window))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=30)
    ap.add_argument("--sweep-seeds", type=int, default=20)
    ap.add_argument("--ticks", type=int, default=20000)
    ap.add_argument("--load", type=float, default=0.9)
    ap.add_argument("--window", type=int, default=200)
    ap.add_argument("--no-sweep", action="store_true")
    a = ap.parse_args()

    seeds = range(a.seeds)
    print(f"load={a.load}  ticks={a.ticks}  seeds={a.seeds}  W={a.window}  "
          f"(mean job size {mean_size():.1f} ticks)\n")
    print(f"{'scheduler':26s}{'short resp':>14s}{'long resp':>14s}"
          f"{'max gap':>18s}{'interventions':>16s}")
    results = {}
    for name, pol in (("Round robin (q=4)", "rr"),
                      ("Learned-style, no envelope", "learned"),
                      ("Learned-style + envelope", "guarded")):
        rows = experiment(pol, seeds, a.ticks, a.load, a.window)
        results[pol] = rows
        cells = []
        for key, fmt in (("short_resp", "{:.1f} ± {:.1f}"),
                         ("long_resp", "{:.0f} ± {:.0f}"),
                         ("max_gap", "{:,.0f} ± {:,.0f}")):
            m, s = summarize(rows, key)
            cells.append(fmt.format(m, s))
        if pol == "guarded":
            m, s = summarize(rows, "interventions")
            cells.append(f"{m:.0f} ± {s:.0f}")
        else:
            cells.append("-")
        print(f"{name:26s}{cells[0]:>14s}{cells[1]:>14s}{cells[2]:>18s}{cells[3]:>16s}")

    # Paired differences: the same seed gives all schedulers the same job sequence.
    print("\nPaired differences over seeds (mean difference, standard error, t = mean/s.e.)")
    for label, x, y, key in (
            ("short resp: RR - learned", "rr", "learned", "short_resp"),
            ("long resp:  RR - learned", "rr", "learned", "long_resp"),
            ("long resp:  guarded - learned", "guarded", "learned", "long_resp"),
            ("short resp: guarded - learned", "guarded", "learned", "short_resp"),
            ("max gap:    learned - RR", "learned", "rr", "max_gap"),
            ("max gap:    guarded - RR", "guarded", "rr", "max_gap")):
        diffs = [u[key] - v[key] for u, v in zip(results[x], results[y])]
        m = statistics.fmean(diffs)
        se = statistics.stdev(diffs) / math.sqrt(len(diffs))
        print(f"  {label:30s} {m:9.1f}  s.e. {se:7.1f}  t = {m / se:6.2f}")
    print()

    if not a.no_sweep:
        print(f"\nWindow sweep, guarded policy ({a.sweep_seeds} seeds each)")
        print(f"{'W':>6s}{'worst gap':>12s}{'short resp':>12s}{'long resp':>12s}")
        for w in (25, 50, 100, 200, 400, 800):
            rows = experiment("guarded", range(a.sweep_seeds), a.ticks, a.load, w)
            g = statistics.fmean(r["max_gap"] for r in rows)
            s = statistics.fmean(r["short_resp"] for r in rows)
            l = statistics.fmean(r["long_resp"] for r in rows)
            print(f"{w:6d}{g:12.1f}{s:12.1f}{l:12.0f}")


if __name__ == "__main__":
    main()
