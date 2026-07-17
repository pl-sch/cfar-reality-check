# cfar-reality-check

**Your CA-CFAR is not holding its Pfa, and it isn't a bug in your code.**

The threshold factor of a CA-CFAR is not `alpha = -log(Pfa)`.

It is:

```
alpha = N * (Pfa ** (-1/N) - 1)
```

where `N` is the number of training cells. `-log(Pfa)` is the `N -> inf` limit.
Nobody has an infinite window.

With `N = 16`, a target Pfa of 1e-4 and the naive formula, the measured false alarm
rate is **6.8e-4**. Seven times too many. With `N = 8`, twenty-two times too many.

![Pfa gap](figures/pfa_gap.png)

Monte-Carlo, 4e6 cells per point, complex Gaussian noise, square-law detector. The
exact formula lands on target at every window size. The naive one never does, and its
error always goes the same way: too many false alarms.

## Why

`mu_hat` is an estimate, not the true background power. The mean of `N` exponential
cells is Gamma distributed. Integrating the detection probability over that
distribution gives:

```
Pfa = (1 + alpha/N) ** (-N)
```

which tends to `exp(-alpha)` only as `N -> inf`. The asymmetry does not cancel:
underestimating `mu` blows the Pfa up exponentially, overestimating it only brings the
Pfa down linearly.

## What it costs even when done right

| N | CFAR loss | range lost |
|---|---|---|
| 8 | 2.74 dB | 14.6 % |
| 16 | 1.31 dB | 7.3 % |
| 32 | 0.64 dB | 3.6 % |
| 128 | 0.16 dB | 0.9 % |

CFAR loss is the price of not knowing the noise. Received power falls as `R^-4` in free
space, so 1 dB of loss is 5.6 % of range.

## The two cases where the exact formula saves nothing

**Masking.** An interfering target inside the training window lifts the threshold by
`10*log10(1 + P_B/(N*mu))`. At 20 dB in a 16-cell window: +8.6 dB. The neighbouring
target's detection probability collapses from 0.99 to 0.

![Masking](figures/masking.png)

The stronger the interfering target, the better it hides its neighbour. The detector
fails hardest exactly when there is something to see.

**Clutter edge.** At a land/sea transition the window straddles two regions: a burst of
false alarms on one side, a detection hole on the other, across the full window width.

GO-CFAR addresses the first problem, OS-CFAR the second. Both carry their own threshold
expression, which is not guessable either.

## Running it

```bash
git clone https://github.com/pl-sch/cfar-reality-check
cd cfar-reality-check
pip install -r requirements.txt
python generate_data.py
jupyter lab cfar_reality_check.ipynb
```

Three dependencies: numpy, scipy, matplotlib. Fixed seed, the figures above are
reproducible to the pixel.

## Contents

- `generate_data.py`: synthetic Range-Doppler map. Thermal noise, sea clutter localised
  in range and Doppler, a hard clutter edge, six targets at controlled SNR including a
  closely spaced pair.
- `cfar_reality_check.ipynb`: the full demonstration in six sections. Vectorised 1D and
  2D CA-CFAR (two uniform filters, no Python loops).

## License

MIT. Do what you want with it.

Corrections and counter-examples welcome as issues.
