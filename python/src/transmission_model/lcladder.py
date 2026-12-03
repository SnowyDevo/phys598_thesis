import argparse
from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp

OUT = Path("data")
OUT.mkdir(exist_ok=True)


# Parameters: one immutable bundle passed to every function
@dataclass(frozen=True)
class LadderParams:
    N: int = 3  # number of cells
    L: float = 1.0  # inductance per cell
    C: float = 1.0  # capacitance per cell
    RS: float = 0.0  # source resistance (0 = ideal source)
    RL: float = 1.0  # load resistance (np.inf = open end)
    V0: float = 1.0  # step amplitude
    omega: float = 0.0  # source angular frequency (0 = step)

    @property
    def Z0(self):
        """Characteristic impedance sqrt(L/C)."""
        return np.sqrt(self.L / self.C)

    @property
    def t_cell(self):
        """Time for the wave to cross one cell, sqrt(LC)."""
        return np.sqrt(self.L * self.C)

    @property
    def omega_c(self):
        """Cutoff frequency of the ladder, 2/sqrt(LC)."""
        return 2 / np.sqrt(self.L * self.C)

    def Vs(self, t):
        if t < 0:
            return 0.0
        if self.omega == 0:
            return self.V0  # step, as before
        return self.V0 * np.sin(self.omega * t)  # sine burst switched on at t = 0

    def steady_state(self):
        """(V, I) found by setting every derivative to zero. None if open-ended."""
        if not np.isfinite(self.RL):
            return None
        return self.V0 * self.RL / (self.RS + self.RL), self.V0 / (self.RS + self.RL)


# The same equations for any N, using arrays
#    State vector y = [I_1 .. I_N, V_1 .. V_N]
def rhs_ladder(t, y, p: LadderParams):
    I, V = y[: p.N], y[p.N :]

    # KVL: voltage on the left of inductor k minus the voltage on its right.
    # For k = 1 the "left voltage" is the source minus the drop across RS.
    V_left = np.empty(p.N)
    V_left[0] = p.Vs(t) - p.RS * I[0]
    V_left[1:] = V[:-1]
    dI = (V_left - V) / p.L

    # KCL: current in from the left inductor minus current out to the right.
    # For the last node the "current out" goes through the load RL.
    I_out = np.empty(p.N)
    I_out[:-1] = I[1:]
    I_out[-1] = V[-1] / p.RL  # V/inf = 0 gives an open end
    dV = (I - I_out) / p.C

    return np.concatenate([dI, dV])


# Solvers
def simulate(p: LadderParams, tmax, npts=1001):
    """Accurate solution. Returns t, I (N x nt), V (N x nt)."""
    # Initial conditions: circuit at rest. Inductor currents and capacitor
    # voltages cannot jump, so they are still zero at t = 0+.
    y0 = np.zeros(2 * p.N)
    sol = solve_ivp(
        rhs_ladder,
        (0, tmax),
        y0,
        args=(p,),
        method="DOP853",
        rtol=1e-10,
        atol=1e-12,
        t_eval=np.linspace(0, tmax, npts),
    )
    return sol.t, sol.y[: p.N], sol.y[p.N :]


def hand_steps(p: LadderParams, dt, nsteps):
    """Paper-style stepping: update currents with old voltages, then voltages with new currents."""
    I, V, t = np.zeros(p.N), np.zeros(p.N), 0.0
    history = []
    for _ in range(nsteps):
        V_left = np.concatenate([[p.Vs(t) - p.RS * I[0]], V[:-1]])
        I = I + dt * (V_left - V) / p.L
        I_out = np.concatenate([I[1:], [V[-1] / p.RL]])
        V = V + dt * (I - I_out) / p.C
        t += dt
        history.append((t, I.copy(), V.copy()))
    return history


# Reporting and plotting
def print_summary(p: LadderParams, t, V):
    print(
        f"N = {p.N} cells, L = {p.L}, C = {p.C}, Z0 = {p.Z0:.3g}, RS = {p.RS}, RL = {p.RL}"
    )
    print(f"Time per cell sqrt(LC) = {p.t_cell:.3g},  cutoff w_c = {p.omega_c:.3g}")

    print("\n   t    " + "  ".join(f"V{k + 1:<6}" for k in range(min(p.N, 6))))
    for tt in [0.5, 1, 2, 3, 5, 10, t[-1]]:
        if tt <= t[-1]:
            i = np.argmin(abs(t - tt))
            print(f"{t[i]:6.2f}  " + "  ".join(f"{v:7.4f}" for v in V[:6, i]))

    ss = p.steady_state()
    if ss is None:
        print(
            "\nOpen end, lossless: no steady state, the line rings forever (energy is conserved)."
        )
    else:
        print(f"\nPredicted steady state: V = {ss[0]:.4f}, I = {ss[1]:.4f}")

    if p.N <= 10:
        print("\nHand-style steps, dt = 0.25:")
        for k, (tk, I, V) in enumerate(hand_steps(p, dt=0.25, nsteps=2), start=1):
            print(
                f"  step {k} (t = {tk:.2f}):  I = {np.round(I, 4)}   V = {np.round(V, 4)}"
            )


def plot_results(p: LadderParams, t, V, fname=None):
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))

    ax = axes[0]
    show = range(p.N) if p.N <= 6 else np.linspace(0, p.N - 1, 5).astype(int)
    for k in show:
        ax.plot(t, V[k], label=f"V{k + 1}")
    ax.set_xlabel(r"time  [units of $\sqrt{LC}$ if L = C = 1]")
    ax.set_ylabel("node voltage")
    ax.set_title(f"Node voltages, N = {p.N}, RS = {p.RS}, RL = {p.RL}")
    ax.legend()
    ax.grid(alpha=0.3)

    ax = axes[1]
    pc = ax.pcolormesh(
        np.arange(1, p.N + 1),
        t,
        V.T,
        shading="nearest",
        cmap="RdBu_r",
        vmin=-2 * p.V0,
        vmax=2 * p.V0,
    )
    fig.colorbar(pc, ax=ax, label="V")
    ax.set_xlabel("node number (position along the line)")
    ax.set_ylabel("time")
    ax.set_title("Space-time diagram V(x, t)")

    fig.tight_layout()
    fname = OUT / (fname or f"lc_ladder_N{p.N}.png")
    fig.savefig(fname, dpi=150)
    print(f"\nSaved figure: {fname}")
    return fig


def animate_results(p: LadderParams, t, V, fname=None, frames=200, fps=60):
    """Animate V along the line (top) with the space-time diagram and a time cursor (bottom).

    Saves a .gif (needs only Pillow) or an .mp4 (needs ffmpeg), chosen by the file extension.
    """
    from matplotlib.animation import FuncAnimation

    nodes = np.arange(1, p.N + 1)
    idx = np.linspace(0, len(t) - 1, frames).astype(int)  # which time samples to show
    vmax = 1.1 * max(np.max(np.abs(V)), p.V0)

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(8, 7), gridspec_kw={"height_ratios": [1, 1.3]}
    )

    # Top: snapshot of the voltage along the line at the current time
    (line,) = ax1.plot(nodes, V[:, 0], "o-", ms=4 if p.N <= 60 else 0, lw=1.5)
    ax1.axhline(0, color="gray", lw=0.5)
    ss = p.steady_state()
    if ss is not None:
        ax1.axhline(ss[0], color="gray", lw=0.8, ls="--", label="steady state")
        ax1.legend(loc="upper right")
    ax1.set_xlim(0.5, p.N + 0.5)
    ax1.set_ylim(-vmax, vmax)
    ax1.set_xlabel("node number (position along the line)")
    ax1.set_ylabel("V")
    title = ax1.set_title(f"N = {p.N}, RS = {p.RS}, RL = {p.RL}     t = {t[0]:6.2f}")

    # Bottom: full space-time diagram with a cursor at the current time
    ax2.pcolormesh(
        nodes, t, V.T, shading="nearest", cmap="RdBu_r", vmin=-2 * p.V0, vmax=2 * p.V0
    )
    cursor = ax2.axhline(t[0], color="k", lw=1.2)
    ax2.set_xlabel("node number (position along the line)")
    ax2.set_ylabel("time")
    ax2.set_title("Space-time diagram V(x, t)")
    fig.tight_layout()

    def update(f):
        i = idx[f]
        line.set_ydata(V[:, i])
        cursor.set_ydata([t[i], t[i]])
        title.set_text(f"N = {p.N}, RS = {p.RS}, RL = {p.RL}     t = {t[i]:6.2f}")
        return line, cursor, title

    anim = FuncAnimation(fig, update, frames=frames, interval=1000 / fps, blit=False)
    fname = fname or f"lc_ladder_N{p.N}.gif"
    writer = "pillow" if fname.endswith(".gif") else "ffmpeg"
    anim.save(OUT / fname, writer=writer, fps=fps, dpi=100)
    print(f"Saved animation: {fname}")
    return anim


# ---------------------------------------------------------------------------
# 5. Command line
# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(
        description="Simulate an N-cell LC ladder driven by a step."
    )
    ap.add_argument("--N", type=int, default=3, help="number of cells")
    ap.add_argument("--L", type=float, default=1.0, help="inductance per cell")
    ap.add_argument("--C", type=float, default=1.0, help="capacitance per cell")
    ap.add_argument(
        "--RS", type=float, default=0.0, help="source resistance (0 = ideal source)"
    )
    ap.add_argument(
        "--RL", type=float, default=1.0, help="load resistance ('inf' for open end)"
    )
    ap.add_argument("--V0", type=float, default=1.0, help="step amplitude")
    ap.add_argument("--tmax", type=float, default=20.0, help="end time")
    ap.add_argument(
        "--animate",
        nargs="?",
        const="gif",
        choices=["gif", "mp4"],
        help="also save an animation (gif by default, mp4 needs ffmpeg)",
    )
    ap.add_argument(
        "--omega",
        type=float,
        default=0.0,
        help="source angular frequency (0 = step); cutoff is 2/sqrt(LC)",
    )
    a = ap.parse_args()

    p = LadderParams(N=a.N, L=a.L, C=a.C, RS=a.RS, RL=a.RL, V0=a.V0, omega=a.omega)
    t, I, V = simulate(p, a.tmax)
    print_summary(p, t, V)
    plot_results(p, t, V)
    if a.animate:
        animate_results(p, t, V, fname=f"lc_ladder_N{p.N}.{a.animate}", fps=30)
    plt.show()


if __name__ == "__main__":
    main()
