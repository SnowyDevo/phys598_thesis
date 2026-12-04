# From Discrete Power Grids to Continuous Fields

PHYS 598 research project, University of Calgary (Fall 2026 – Winter 2027).
Carl Aquino.

## The model

A line is split into N cells, each with a series inductor L and a shunt
capacitor C, driven by a source `Vs(t)` through `Rs` and terminated by a load `RL`.
Kirchhoff's laws give 2N first-order ODEs:

```
L dI_1/dt = Vs - Rs*I_1 - V_1          (KVL, first loop)
L dI_k/dt = V_{k-1} - V_k              (KVL, k = 2..N)
C dV_k/dt = I_k - I_{k+1}              (KCL, k = 1..N-1)
C dV_N/dt = I_N - V_N/RL               (KCL, load)
```

As the cell size goes to zero these become the telegrapher's equations and the
wave equation with speed `v = 1/sqrt(L'C')`. The chain's dispersion relation,
`omega = (2/sqrt(LC)) |sin(k dx / 2)|`, shows it only matches the continuum when
a wavelength spans many cells, and nothing propagates above the cutoff
`omega_c = 2/sqrt(LC)`. Full derivation: `docs/latex/notes/`.

## Repository layout

```
.
├── python/
│   ├── pyproject.toml
│   ├── run.py
│   └── src/transmission_model/
│       ├── lcladder.py     # model, solver, plots, animations, CLI
│       └── main.py
├── scripts/                # figure scripts for the reports
├── data/                   # generated figures and animations
├── docs/
│   ├── PLAN.md
│   └── latex/
│       ├── intro/          # introductory report
│       ├── interim/        # interim report (Dec 2026)
│       └── notes/          # full derivation of the model
├── rust/                   # planned Rust port
└── config/
```

## Setup

Requires Python 3.9+.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e python/
```

## Usage

```bash
# 3-cell example driven by a 1 V step
python -m transmission_model.lcladder

# 50 cells, matched source, open far end, with an animation
python -m transmission_model.lcladder --N 50 --tmax 150 --RS 1 --RL inf --animate

# sinusoidal source above the cutoff (omega_c = 2 when L = C = 1)
python -m transmission_model.lcladder --N 100 --tmax 150 --RS 1 --RL 1 --omega 2.5 --animate
```

| Option       | Meaning                                              | Default |
| ------------ | ---------------------------------------------------- | ------- |
| `--N`        | number of cells                                      | 3       |
| `--L`, `--C` | inductance and capacitance per cell                  | 1, 1    |
| `--RS`       | source resistance (0 = ideal source)                 | 0       |
| `--RL`       | load resistance (`inf` = open end)                   | 1       |
| `--V0`       | source amplitude                                     | 1       |
| `--omega`    | source angular frequency (0 = step)                  | 0       |
| `--tmax`     | end time, in units of `sqrt(LC)` when L = C = 1      | 20      |
| `--animate`  | also save an animation (`gif`, or `mp4` with ffmpeg) | off     |

Units are normalized: with L = C = 1 the characteristic impedance is 1 and one
time unit is the time for the wave to cross one cell.

To regenerate the report figures:

```bash
python scripts/make_figures.py
```
