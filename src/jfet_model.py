"""N-channel JFET DC transfer model (Shockley, ideal).

Convention used across this project (same as the Lab 05 sheet):

    VP   = VGS(off) < 0 V
    IDSS > 0 mA
    ID   = IDSS * (1 - VGS / VP)^2      for VP <= VGS <= 0
    ID   = 0                            for VGS <= VP   (cutoff)
    VGS  > 0 is outside the scope of this model.

Units: current in mA, voltage in V.  Resistance is only used in
``self_bias.py`` and is expressed in kOhm so that mA * kOhm = V.
"""

from __future__ import annotations

from dataclasses import dataclass

import matplotlib

matplotlib.use("Agg")  # headless backend: save PNG files, never open a window
import matplotlib.pyplot as plt


ACTIVE = "ACTIVE"
CUTOFF = "CUTOFF"


@dataclass(frozen=True)
class TransferPoint:
    """One sample of the transfer characteristic."""

    vgs_v: float
    id_ma: float
    status: str


def validate_device(idss_ma: float, vp_v: float) -> None:
    """Reject device parameters that the Shockley model cannot describe."""
    if idss_ma <= 0:
        raise ValueError(f"IDSS must be > 0 mA (got {idss_ma:g} mA).")
    if vp_v >= 0:
        raise ValueError(
            f"VP must be < 0 V for an N-channel JFET (got {vp_v:g} V). "
            "This project defines VP = VGS(off)."
        )


def drain_current(idss_ma: float, vp_v: float, vgs_v: float) -> float:
    """Return drain current ID in mA for one VGS.

    Input : IDSS [mA] > 0, VP [V] < 0, VGS [V]
    Output: ID [mA], 0.0 at or below cutoff
    Raises: ValueError for invalid parameters or VGS > 0
    """
    validate_device(idss_ma, vp_v)
    if vgs_v > 0:
        raise ValueError(
            f"VGS = {vgs_v:g} V is outside the model range (VP <= VGS <= 0). "
            "Forward gate bias is not covered by Lab 05."
        )
    if vgs_v <= vp_v:
        return 0.0
    ratio = 1.0 - vgs_v / vp_v
    return idss_ma * ratio * ratio


def transfer_point(idss_ma: float, vp_v: float, vgs_v: float) -> TransferPoint:
    """Return a TransferPoint (VGS, ID, status) for one operating voltage."""
    id_ma = drain_current(idss_ma, vp_v, vgs_v)
    status = CUTOFF if vgs_v <= vp_v else ACTIVE
    return TransferPoint(vgs_v=vgs_v, id_ma=id_ma, status=status)


def transfer_curve(
    idss_ma: float, vp_v: float, points: int = 81
) -> list[TransferPoint]:
    """Build a list of samples from VP to 0 V (both ends included).

    Input : IDSS [mA], VP [V], number of samples >= 2
    Output: list[TransferPoint] with VGS in [VP, 0]
    """
    validate_device(idss_ma, vp_v)
    if points < 2:
        raise ValueError(f"points must be >= 2 (got {points}).")
    step = (0.0 - vp_v) / (points - 1)
    samples = []
    for index in range(points):
        if index == 0:
            vgs_v = vp_v
        elif index == points - 1:
            vgs_v = 0.0
        else:
            vgs_v = vp_v + index * step
        samples.append(transfer_point(idss_ma, vp_v, vgs_v))
    return samples


def plot_transfer_curve(
    idss_ma: float,
    vp_v: float,
    path: str,
    points: int = 81,
    qpoint: tuple[float, float] | None = None,
) -> str:
    """Draw ID (mA) vs VGS (V) and save it as a PNG.

    Input : IDSS [mA], VP [V], output path, sample count,
            optional (VGSQ [V], IDQ [mA]) marker
    Output: the path that was written
    """
    samples = transfer_curve(idss_ma, vp_v, points)
    vgs = [sample.vgs_v for sample in samples]
    id_ma = [sample.id_ma for sample in samples]

    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    ax.plot(vgs, id_ma, color="#07766e", linewidth=2.6, label="Shockley model")

    ax.axhline(idss_ma, color="#94b7c8", linestyle=":", linewidth=1.2)
    ax.annotate(
        f"IDSS = {idss_ma:g} mA",
        xy=(vp_v / 2.0, idss_ma),
        xytext=(0, 6),
        textcoords="offset points",
        ha="center",
        fontsize=9,
        color="#254d67",
    )
    ax.axvline(vp_v, color="#94b7c8", linestyle=":", linewidth=1.2)
    ax.annotate(
        f"VP = {vp_v:g} V",
        xy=(vp_v, 0),
        xytext=(4, 10),
        textcoords="offset points",
        fontsize=9,
        color="#254d67",
    )

    if qpoint is not None:
        vgsq, idq = qpoint
        ax.plot([vgsq], [idq], marker="o", markersize=8, color="#a65a2c",
                markeredgecolor="white", markeredgewidth=1.5, zorder=5)
        ax.plot([vgsq, vgsq], [0, idq], color="#a65a2c", linestyle="--",
                linewidth=1.3)
        ax.plot([vp_v, vgsq], [idq, idq], color="#a65a2c", linestyle="--",
                linewidth=1.3)
        ax.annotate(
            f"Q ({vgsq:.2f} V, {idq:.2f} mA)",
            xy=(vgsq, idq),
            xytext=(14, -30),
            textcoords="offset points",
            fontsize=9.5,
            color="#815025",
            fontweight="bold",
        )

    ax.set_xlim(vp_v - 0.25, 0.25)
    ax.set_ylim(0, idss_ma * 1.08)
    ax.set_xlabel("VGS (V)")
    ax.set_ylabel("ID (mA)")
    ax.set_title(
        f"N-channel JFET transfer characteristic  "
        f"(IDSS = {idss_ma:g} mA, VP = {vp_v:g} V)"
    )
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper left", frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path
