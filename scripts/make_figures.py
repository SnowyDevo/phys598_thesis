import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # .../Thesis

sys.path.insert(0, str(ROOT / "python" / "src"))  # .../Thesis/python/src

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from transmission_model.lcladder import LadderParams, hand_steps, simulate

SAVE = ROOT / "data"
SAVE.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({"font.size": 8, "axes.titlesize": 8, "font.family": "serif"})
fig, ax = plt.subplots(1, 3, figsize=(7.1, 1.95))

# (a) 3-cell verification
p3 = LadderParams(N=3)
t, I, V = simulate(p3, 6, 1201)
for k, c in enumerate(["C0", "C1", "C2"]):
    ax[0].plot(t, V[k], c, lw=1.2, label=f"$V_{k+1}$ (solver)")
tt = np.linspace(0, 2.2, 400)
for k, (c, s) in enumerate(
    zip(["C0", "C1", "C2"], [tt**2 / 2, tt**4 / 24, tt**6 / 720])
):
    m = s < 1.2
    ax[0].plot(tt[m], s[m], c, ls=":", lw=1.2)
hs = hand_steps(p3, 0.25, 2)
ax[0].plot([h[0] for h in hs], [h[2][0] for h in hs], "kx", ms=4, label="hand steps")
ax[0].plot([], [], "k:", label="series $t^{2k}/(2k)!$")
ax[0].set_ylim(0, 1.75)
ax[0].set_xlim(0, 6)
ax[0].set_xlabel(r"$t/\sqrt{LC}$")
ax[0].set_ylabel("$V_k$ [V]")
ax[0].set_title("(a) 3-cell check, 1 V step")
ax[0].legend(
    fontsize=6,
    loc="upper center",
    ncol=2,
    frameon=False,
    columnspacing=0.8,
    handlelength=1.5,
)

# (b) space-time, N=50, matched source, open end
p = LadderParams(N=50, RS=1.0, RL=np.inf)
t, I, V = simulate(p, 150, 1501)
pc = ax[1].pcolormesh(
    np.arange(1, 51),
    t,
    V.T,
    shading="nearest",
    cmap="RdBu_r",
    vmin=-1.2,
    vmax=1.2,
    rasterized=True,
)
fig.colorbar(pc, ax=ax[1], pad=0.02).set_label("$V$ [V]")
ax[1].set_xlabel("node $k$")
ax[1].set_ylabel(r"$t/\sqrt{LC}$")
ax[1].set_title(r"(b) $N=50$, $R_s=Z_0$, open end")

# front speed: first time each node crosses 0.25 V
arr = np.array([t[np.argmax(V[k] > 0.25)] for k in range(50)])
slope = np.polyfit(np.arange(10, 41), arr[9:40], 1)[0]
print("cells per unit time:", 1 / slope)

# (c) dispersion
kd = np.linspace(0, np.pi, 300)
ax[2].plot(kd / np.pi, 2 * np.sin(kd / 2) / 2, lw=1.4, label="LC ladder")
ax[2].plot(kd / np.pi, kd / 2, "k--", lw=1, label=r"continuum $\omega = vk$")
ax[2].axhline(1, color="gray", lw=0.6, ls=":")
ax[2].set_xlabel(r"$k\Delta x/\pi$")
ax[2].set_ylabel(r"$\omega/\omega_c$")
ax[2].set_title(r"(c) dispersion, $\omega_c=2/\sqrt{LC}$")
ax[2].set_xlim(0, 1)
ax[2].set_ylim(0, 1.6)
ax[2].legend(fontsize=6, frameon=False, loc="upper left")

fig.tight_layout(pad=0.4, w_pad=0.8)
fig.savefig(SAVE / "interim_fig.pdf")
fig.savefig(SAVE / "interim_fig.png", dpi=200)
