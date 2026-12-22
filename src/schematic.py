"""Simple, consistent schematic drawings for the four bias families.

The drawing follows the same equations the solver uses: RD from VDD to the
drain, RS from source to ground, R1/R2 as the gate divider, RG from gate to
drain for feedback, and the gate at VG for fixed bias.
"""

from __future__ import annotations

from .fet_model import DIVIDER, EMOS, FEEDBACK, FIXED, JFET, QPoint, SELF

INK = "#17344b"
NAVY = "#103658"
MUTED = "#486275"
TEAL = "#087d87"


def _wire(*points):
    return (
        f'<polyline points="{" ".join(f"{x},{y}" for x, y in points)}" '
        f'fill="none" stroke="{INK}" stroke-width="2"/>'
    )


def _resistor(x, y, label, side="right", vertical=True):
    """Draw a resistor box centred at (x, y) with a value label."""
    if vertical:
        rect = (
            f'<rect x="{x-13}" y="{y-22}" width="26" height="44" rx="3" '
            f'fill="#ffffff" stroke="{INK}" stroke-width="2"/>'
        )
        if side == "right":
            text = (
                f'<text x="{x+20}" y="{y+4}" font-size="11.5" fill="{MUTED}">'
                f"{label}</text>"
            )
        else:
            text = (
                f'<text x="{x-20}" y="{y+4}" text-anchor="end" font-size="11.5" '
                f'fill="{MUTED}">{label}</text>'
            )
    else:
        rect = (
            f'<rect x="{x-22}" y="{y-13}" width="44" height="26" rx="3" '
            f'fill="#ffffff" stroke="{INK}" stroke-width="2"/>'
        )
        text = (
            f'<text x="{x}" y="{y-20}" text-anchor="middle" font-size="11.5" '
            f'fill="{MUTED}">{label}</text>'
        )
    return rect + text


def _ground(x, y):
    return (
        f'<line x1="{x-14}" y1="{y}" x2="{x+14}" y2="{y}" stroke="{INK}" stroke-width="2"/>'
        f'<line x1="{x-9}" y1="{y+6}" x2="{x+9}" y2="{y+6}" stroke="{INK}" stroke-width="2"/>'
        f'<line x1="{x-4}" y1="{y+12}" x2="{x+4}" y2="{y+12}" stroke="{INK}" stroke-width="2"/>'
    )


def _fet_symbol(kind):
    """N-channel FET symbol: JFET, depletion MOSFET or enhancement MOSFET."""
    out = [
        f'<circle cx="320" cy="170" r="42" fill="#ffffff" stroke="{INK}" stroke-width="2"/>'
    ]
    if kind == JFET:
        out.append(
            f'<line x1="292" y1="150" x2="292" y2="190" stroke="{INK}" stroke-width="3"/>'
        )
        out.append(
            f'<line x1="304" y1="148" x2="304" y2="192" stroke="{INK}" stroke-width="3"/>'
        )
        out.append(
            f'<polygon points="292,170 302,165 302,175" fill="{TEAL}"/>'
        )
        out.append(
            f'<text x="390" y="164" font-size="12" font-weight="700" fill="{NAVY}">JFET</text>'
        )
    elif kind == EMOS:
        out.append(
            f'<line x1="286" y1="150" x2="286" y2="190" stroke="{INK}" stroke-width="3"/>'
        )
        out.append(
            f'<line x1="294" y1="148" x2="294" y2="192" stroke="{INK}" '
            f'stroke-width="2" stroke-dasharray="2 3"/>'
        )
        for y0, y1 in ((148, 160), (164, 176), (180, 192)):
            out.append(
                f'<line x1="304" y1="{y0}" x2="304" y2="{y1}" stroke="{INK}" '
                f'stroke-width="3"/>'
            )
        out.append(f'<polygon points="318,170 308,165 308,175" fill="{TEAL}"/>')
        out.append(
            f'<text x="390" y="164" font-size="12" font-weight="700" fill="{NAVY}">e-MOSFET</text>'
        )
        out.append(
            f'<text x="390" y="180" font-size="10.5" fill="{MUTED}">enhancement</text>'
        )
    else:
        out.append(
            f'<line x1="286" y1="150" x2="286" y2="190" stroke="{INK}" stroke-width="3"/>'
        )
        out.append(
            f'<line x1="294" y1="148" x2="294" y2="192" stroke="{INK}" '
            f'stroke-width="2" stroke-dasharray="2 3"/>'
        )
        out.append(
            f'<line x1="304" y1="148" x2="304" y2="192" stroke="{INK}" stroke-width="3"/>'
        )
        out.append(f'<polygon points="318,170 308,165 308,175" fill="{TEAL}"/>')
        out.append(
            f'<text x="390" y="164" font-size="12" font-weight="700" fill="{NAVY}">d-MOSFET</text>'
        )
        out.append(
            f'<text x="390" y="180" font-size="10.5" fill="{MUTED}">depletion</text>'
        )
    out.append(
        f'<text x="315" y="108" font-size="10.5" fill="{MUTED}">D</text>'
        f'<text x="284" y="240" text-anchor="end" font-size="10.5" fill="{MUTED}">S</text>'
        f'<text x="272" y="162" font-size="10.5" fill="{MUTED}">G</text>'
    )
    return "".join(out)


def schematic_svg(q: QPoint) -> str:
    device, bias = q.device, q.bias
    parts = []

    # Supply rail and drain resistor.
    parts.append(_wire((80, 46), (480, 46)))
    parts.append(
        f'<text x="80" y="35" font-size="12" font-weight="700" fill="{NAVY}">'
        f"VDD = {bias.vdd_v:g} V</text>"
    )
    parts.append(_wire((300, 46), (300, 64)))
    parts.append(_resistor(300, 86, f"RD = {bias.rd_kohm:g} kΩ"))
    parts.append(_wire((300, 108), (300, 148)))

    # Source leg.
    if bias.rs_kohm > 0:
        parts.append(_wire((300, 192), (300, 218)))
        parts.append(_resistor(300, 240, f"RS = {bias.rs_kohm:g} kΩ"))
        parts.append(_wire((300, 262), (300, 286)))
    else:
        parts.append(_wire((300, 192), (300, 286)))
    parts.append(_ground(300, 286))

    # Gate network.
    parts.append(_wire((286, 170), (200, 170)))
    if bias.method == FIXED:
        parts.append(_wire((200, 170), (200, 211)))
        parts.append(
            f'<line x1="184" y1="211" x2="216" y2="211" stroke="{INK}" stroke-width="2.5"/>'
            f'<line x1="191" y1="221" x2="209" y2="221" stroke="{INK}" stroke-width="2.5"/>'
        )
        parts.append(_wire((200, 221), (200, 286)))
        parts.append(_ground(200, 286))
        parts.append(
            f'<text x="176" y="204" text-anchor="end" font-size="11.5" fill="{MUTED}">'
            f"VG = {bias.vg_v:g} V</text>"
        )
        parts.append(
            f'<text x="176" y="219" text-anchor="end" font-size="10.5" fill="{MUTED}">'
            "gate supply</text>"
        )
    elif bias.method == SELF:
        parts.append(_wire((200, 170), (200, 210)))
        parts.append(_resistor(200, 232, f"RG = {bias.rg_kohm:g} kΩ", side="left"))
        parts.append(_wire((200, 254), (200, 286)))
        parts.append(_ground(200, 286))
        parts.append(
            f'<text x="176" y="162" text-anchor="end" font-size="11.5" fill="{MUTED}">'
            "VG = 0 V</text>"
        )
    elif bias.method == DIVIDER:
        parts.append(_wire((200, 46), (200, 76)))
        parts.append(_resistor(200, 98, f"R1 = {bias.r1_kohm:g} kΩ", side="left"))
        parts.append(_wire((200, 120), (200, 170)))
        parts.append(
            f'<circle cx="200" cy="170" r="3.4" fill="{INK}"/>'
        )
        parts.append(_wire((200, 170), (200, 208)))
        parts.append(_resistor(200, 230, f"R2 = {bias.r2_kohm:g} kΩ", side="left"))
        parts.append(_wire((200, 252), (200, 286)))
        parts.append(_ground(200, 286))
        parts.append(
            f'<text x="80" y="150" font-size="10.5" fill="{MUTED}">'
            f"VG = {bias.vg_divider_v:.2f} V</text>"
        )
    else:  # feedback
        parts.append(_wire((200, 170), (200, 168)))
        parts.append(_resistor(200, 146, f"RG = {bias.rg_kohm:g} kΩ", side="left"))
        parts.append(_wire((200, 124), (200, 122), (300, 122)))
        parts.append(
            f'<circle cx="300" cy="122" r="3.4" fill="{INK}"/>'
        )
        parts.append(
            f'<text x="80" y="195" font-size="10.5" fill="{MUTED}">'
            "IG ≈ 0, VG = VD</text>"
        )

    # Drain/source labels and FET symbol.
    parts.append(_fet_symbol(device.kind))

    if bias.method == DIVIDER:
        note = "Gate divider R1/R2 sets VG; RS sets the VGS drop."
    elif bias.method == FEEDBACK:
        note = "Gate tied to drain through RG; VGS = VD = VDD − ID·RD."
    elif bias.method == SELF:
        note = "Gate at 0 V; RS feeds back VGS = −ID·RS."
    else:
        note = "Gate supply sets VGS directly; source is grounded."
    parts.append(
        f'<text x="80" y="326" font-size="11" fill="{MUTED}">{note}</text>'
    )

    return (
        f'<svg viewBox="0 0 560 340" width="100%" role="img" '
        f'aria-label="Schematic of {bias.method} bias for {device.kind}" '
        f'xmlns="http://www.w3.org/2000/svg" '
        f'font-family="Tahoma, Segoe UI, sans-serif">{ "".join(parts) }</svg>'
    )
