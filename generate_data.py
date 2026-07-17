"""Generate a synthetic Range-Doppler map for the notebook.

Complex Gaussian thermal noise, sea clutter localised in both range and Doppler,
a hard clutter edge, and six targets at controlled SNR including a closely spaced
pair. Fixed seed: the output file is reproducible bit for bit.

Usage: python generate_data.py
Output: rd_map.npz
"""

import numpy as np

SEED = 20260716
N_RANGE = 256
N_DOPPLER = 128

# Clutter edge: clutter occupies range cells below RANGE_EDGE.
RANGE_EDGE = 96
CLUTTER_DB = 13.0
CLUTTER_DOPPLER_CENTER = N_DOPPLER // 2
CLUTTER_DOPPLER_WIDTH = 6.0

# (range, doppler, SNR_dB, label)
TARGETS = [
    (150, 30, 18.0, "isolated target, noise region"),
    (200, 95, 14.0, "isolated target, low SNR"),
    (40, 20, 22.0, "target buried in clutter"),
    (170, 60, 20.0, "close pair - target A"),
    (174, 60, 20.0, "close pair - target B"),
    (100, 75, 16.0, "target just past the clutter edge"),
]


def background_power():
    """Mean background power map (thermal noise + clutter), linear scale."""
    r = np.arange(N_RANGE)[:, None]
    d = np.arange(N_DOPPLER)[None, :]

    noise = np.ones((N_RANGE, N_DOPPLER))

    doppler_shape = np.exp(
        -0.5 * ((d - CLUTTER_DOPPLER_CENTER) / CLUTTER_DOPPLER_WIDTH) ** 2
    )
    range_shape = (r < RANGE_EDGE).astype(float)
    clutter = 10 ** (CLUTTER_DB / 10.0) * range_shape * doppler_shape

    return noise + clutter


def generate():
    rng = np.random.default_rng(SEED)
    background = background_power()

    # Circular complex background: per-component variance = power / 2.
    sigma = np.sqrt(background / 2.0)
    signal = sigma * (
        rng.standard_normal((N_RANGE, N_DOPPLER))
        + 1j * rng.standard_normal((N_RANGE, N_DOPPLER))
    )

    # Target SNR is defined against thermal noise alone (P = 1), not against the
    # local background. A target sitting in clutter therefore stays hard to see,
    # which is the physically honest behaviour.
    truth = np.zeros((N_RANGE, N_DOPPLER), dtype=bool)
    for rg, dp, snr_db, _ in TARGETS:
        amplitude = np.sqrt(10 ** (snr_db / 10.0))
        phase = rng.uniform(0, 2 * np.pi)
        signal[rg, dp] += amplitude * np.exp(1j * phase)
        truth[rg, dp] = True

    power = np.abs(signal) ** 2

    np.savez_compressed(
        "rd_map.npz",
        power=power,
        truth=truth,
        background=background,
        range_edge=RANGE_EDGE,
        targets=np.array([(r, d, s) for r, d, s, _ in TARGETS]),
    )
    return power, truth


if __name__ == "__main__":
    p, t = generate()
    print(f"rd_map.npz written: {p.shape}, {t.sum()} targets, "
          f"dynamic range {10 * np.log10(p.max() / p.mean()):.1f} dB")
