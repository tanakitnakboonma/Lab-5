"""Dependency-free SVG charts for the Lab 06 web UI.

Every chart is drawn from the same QPoint object that feeds the numeric
result cards, so the marker, the dashed guides and the printed values
cannot drift apart (ER-04).
"""

from __future__ import annotations

from .fet_model import (
    CUTOFF,
    DIVIDER,
    EMOS,
    FEEDBACK,
    FIXED,
    JFET,
    QPoint,
    SELF,
    sweep,
)

TEAL = "#087d87"
BROWN = "#bd7332"
NAVY = "#103658"
BLUE = "#4a6c9f"
GRID = "#e1ebf0"
AXIS = "#91a8b5"
MUTED = "#486275"
CUT = "#eef2f5"
WARN = "#c2410c"


def _num(value: float) -> str:
    if abs(value) < 5e-10:
        return "0"
    if abs(value) >= 100:
        return f"{value:.0f}"
    if abs(value) >= 10:
        return f"{value:.1f}".rstrip("0").rstrip(".")
    if abs(value) >= 1:
        return f"{value:.2f}".rstrip("0").rstrip(".")
    return f"{value:.3f}".rstrip("0").rstrip(".")


def _ticks(low: float, high: float, count: int = 5) -> list[float]:
    if high <= low:
        return [low]
    step = (high - low) / count
    return [low + step * i for i in range(count + 1)]


def _clip_segment(x0, y0, x1, y1, left, top, right, bottom):
    """Liang-Barsky clip of a segment to a rectangle."""
    dx, dy = x1 - x0, y1 - y0
    p = [-dx, dx, -dy, dy]
    q = [x0 - left, right - x0, y0 - top, bottom - y0]
    u0, u1 = 0.0, 1.0
    for pi, qi in zip(p, q):
        if abs(pi) < 1e-12:
            if qi < 0:
                return None
            continue
        r = qi / pi
        if pi < 0:
            if r > u1:
                return None
            if r > u0:
                u0 = r
        else:
            if r < u0:
                return None
            if r < u1:
                u1 = r
    return (
        x0 + u0 * dx,
        y0 + u0 * dy,
        x0 + u1 * dx,
        y0 + u1 * dy,
    )


class _Frame:
    def __init__(self, width, height, xmin, xmax, ymin, ymax,
                 left=66, right=22, top=42, bottom=86):
        self.width = width
        self.height = height
        self.xmin = xmin
        self.xmax = max(xmax, xmin + 1e-9)
        self.ymin = ymin
        self.ymax = max(ymax, ymin + 1e-9)
        self.left = left
        self.right = width - right
        self.top = top
        self.bottom = height - bottom

    def x(self, value):
        return self.left + (value - self.xmin) / (self.xmax - self.xmin) * (
            self.right - self.left
        )

    def y(self, value):
        return self.bottom - (value - self.ymin) / (self.ymax - self.ymin) * (
            self.bottom - self.top
        )

    def clip(self, x0, y0, x1, y1):
        return _clip_segment(x0, y0, x1, y1, self.left, self.top, self.right, self.bottom)


def _axes(frame, xlabel, ylabel, xticks, yticks):
    out = []
    for value in yticks:
        y = frame.y(value)
        out.append(
            f'<line x1="{frame.left}" y1="{y:.1f}" x2="{frame.right}" y2="{y:.1f}" '
            f'stroke="{GRID}" stroke-width="1"/>'
        )
        out.append(
            f'<text x="{frame.left-8}" y="{y+4:.1f}" text-anchor="end" '
            f'font-size="11.5" fill="{MUTED}">{_num(value)}</text>'
        )
    for value in xticks:
        x = frame.x(value)
        out.append(
            f'<line x1="{x:.1f}" y1="{frame.top}" x2="{x:.1f}" y2="{frame.bottom}" '
            f'stroke="{GRID}" stroke-width="1"/>'
        )
        out.append(
            f'<text x="{x:.1f}" y="{frame.bottom+19}" text-anchor="middle" '
            f'font-size="11.5" fill="{MUTED}">{_num(value)}</text>'
        )
    out.append(
        f'<line x1="{frame.left}" y1="{frame.bottom}" x2="{frame.right}" '
        f'y2="{frame.bottom}" stroke="{AXIS}" stroke-width="1.6"/>'
    )
    out.append(
        f'<line x1="{frame.left}" y1="{frame.top}" x2="{frame.left}" '
        f'y2="{frame.bottom}" stroke="{AXIS}" stroke-width="1.6"/>'
    )
    out.append(
        f'<text x="{(frame.left+frame.right)/2:.1f}" y="{frame.height-44}" '
        f'text-anchor="middle" font-size="12.5" fill="{NAVY}">{xlabel}</text>'
    )
    out.append(
        f'<text x="15" y="{(frame.top+frame.bottom)/2:.1f}" text-anchor="middle" '
        f'font-size="12.5" fill="{NAVY}" transform="rotate(-90 15 '
        f'{(frame.top+frame.bottom)/2:.1f})">{ylabel}</text>'
    )
    return "".join(out)


def _q_marker(frame, qx, qy, label, color=NAVY):
    x, y = frame.x(qx), frame.y(qy)
    out = [
        f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{frame.bottom}" '
        f'stroke="#8095a2" stroke-width="1.4" stroke-dasharray="5 4"/>',
        f'<line x1="{frame.left}" y1="{y:.1f}" x2="{x:.1f}" y2="{y:.1f}" '
        f'stroke="#8095a2" stroke-width="1.4" stroke-dasharray="5 4"/>',
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6.5" fill="{color}" '
        f'stroke="#ffffff" stroke-width="2.5"/>',
    ]
    anchor = "start" if x < frame.left + (frame.right - frame.left) * 0.62 else "end"
    dx = 11 if anchor == "start" else -11
    out.append(
        f'<text x="{x+dx:.1f}" y="{y-11:.1f}" text-anchor="{anchor}" font-size="12.5" '
        f'font-weight="700" fill="{color}" stroke="#ffffff" stroke-width="3.2" '
        f'stroke-linejoin="round" paint-order="stroke">{label}</text>'
    )
    return "".join(out)


def _legend(frame, items):
    out = []
    x = frame.left + 4
    y = frame.height - 14
    for color, text, dash in items:
        out.append(
            f'<line x1="{x}" y1="{y-4}" x2="{x+18}" y2="{y-4}" stroke="{color}" '
            f'stroke-width="3"'
            + (' stroke-dasharray="5 3"' if dash else "")
            + "/>"
        )
        out.append(
            f'<text x="{x+23}" y="{y}" font-size="11" fill="{MUTED}">{text}</text>'
        )
        x += 27 + 6.4 * len(text)
    return "".join(out)


def _shell(width, height, title, body):
    return (
        f'<svg viewBox="0 0 {width} {height}" width="100%" role="img" '
        f'aria-label="{title}" xmlns="http://www.w3.org/2000/svg" '
        f'font-family="Tahoma, Segoe UI, sans-serif">'
        f'<title>{title}</title>{body}</svg>'
    )


def transfer_svg(q: QPoint, prefix: str = "tf") -> str:
    """Transfer characteristic + bias relation + Q-point."""
    device, bias = q.device, q.bias
    if device.kind == EMOS:
        xmin = 0.0
        xmax = max(device.vt_v + 2.4, q.vgsq_v * 1.25, 5.0)
    else:
        xmin = min(device.vp_v * 1.15, q.vgsq_v - 0.6)
        if bias.method == FIXED:
            xmax = max(0.6, bias.vg_v + 0.6, q.vgsq_v + 0.6)
        else:
            xmax = max(0.6, q.vgsq_v + 0.8)
    if xmax <= xmin:
        xmax = xmin + 1.0

    def curve(vgs):
        if device.kind == EMOS:
            if vgs <= device.vt_v:
                return 0.0
            return device.k_ma_v2 * (vgs - device.vt_v) ** 2
        if vgs <= device.vp_v:
            return 0.0
        if device.kind == JFET and vgs > 0:
            return 0.0
        return device.idss_ma * (1.0 - vgs / device.vp_v) ** 2

    ymax = max(curve(xmax) * 1.06, q.idq_ma * 1.25, 0.5)
    if device.kind != EMOS:
        ymax = max(ymax, device.idss_ma * 1.06)
    frame = _Frame(560, 400, xmin, xmax, 0.0, ymax)
    clip_id = f"{prefix}-clip"

    body = [
        f'<defs><clipPath id="{clip_id}"><rect x="{frame.left}" y="{frame.top}" '
        f'width="{frame.right-frame.left}" height="{frame.bottom-frame.top}"/>'
        f"</clipPath></defs>"
    ]

    threshold = device.vt_v if device.kind == EMOS else device.vp_v
    cut_right = min(threshold, frame.xmax)
    if cut_right > frame.xmin:
        body.append(
            f'<rect x="{frame.left}" y="{frame.top}" '
            f'width="{frame.x(cut_right) - frame.left:.1f}" '
            f'height="{frame.bottom-frame.top}" fill="{CUT}"/>'
        )
        body.append(
            f'<text x="{frame.left+7}" y="{frame.top+18}" font-size="10.5" '
            f'fill="#7b8f9c">CUTOFF · VGS ≤ {device.threshold_symbol}</text>'
        )

    if device.kind == JFET and frame.xmax > 0:
        zero_x = frame.x(0)
        body.append(
            f'<rect x="{zero_x:.1f}" y="{frame.top}" '
            f'width="{frame.right-zero_x:.1f}" height="{frame.bottom-frame.top}" '
            f'fill="#fdecea" opacity="0.75"/>'
        )
        body.append(
            f'<text x="{zero_x+7:.1f}" y="{frame.top+18}" font-size="10.5" '
            f'fill="#a33a2b">VGS &gt; 0 not allowed</text>'
        )

    points = []
    steps = 260
    for index in range(steps + 1):
        vgs = frame.xmin + (frame.xmax - frame.xmin) * index / steps
        if device.kind == JFET and vgs > 1e-12:
            break
        points.append(f"{frame.x(vgs):.1f},{frame.y(curve(vgs)):.1f}")
    body.append(
        f'<polyline points="{" ".join(points)}" fill="none" stroke="{TEAL}" '
        f'stroke-width="3" clip-path="url(#{clip_id})"/>'
    )

    # Bias relation, drawn as a straight line in the same (VGS, ID) plane.
    if bias.method == FIXED:
        seg = (bias.vg_v, 0.0, bias.vg_v, ymax)
    elif bias.method == SELF:
        seg = (0.0, 0.0, -ymax * bias.rs_kohm * 1.25, ymax * 1.25)
    elif bias.method == DIVIDER:
        if bias.rs_kohm <= 0:
            seg = (bias.vg_divider_v, 0.0, bias.vg_divider_v, ymax)
        else:
            seg = (
                bias.vg_divider_v, 0.0,
                bias.vg_divider_v - ymax * bias.rs_kohm * 1.25, ymax * 1.25,
            )
    else:
        seg = (
            bias.vdd_v, 0.0,
            bias.vdd_v - ymax * bias.rd_kohm * 1.25, ymax * 1.25,
        )
    clipped = frame.clip(
        frame.x(seg[0]), frame.y(seg[1]), frame.x(seg[2]), frame.y(seg[3])
    )
    if clipped:
        x0, y0, x1, y1 = clipped
        body.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="{BROWN}" stroke-width="3" clip-path="url(#{clip_id})"/>'
        )

    body.append(_axes(frame, "VGS (V)", "ID (mA)",
                      _ticks(frame.xmin, frame.xmax),
                      _ticks(0, frame.ymax)))
    marker = NAVY if q.valid else WARN
    body.append(
        _q_marker(frame, q.vgsq_v, q.idq_ma,
                  f"Q ({q.vgsq_v:.2f} V, {q.idq_ma:.2f} mA)", marker)
    )
    body.append(
        _legend(frame, [
            (TEAL, "Device transfer", False),
            (BROWN, "Bias relation", False),
            (marker, "Q-point" if q.valid else "Q (not validated)", False),
        ])
    )
    return _shell(560, 400, "Transfer characteristic and bias line", "".join(body))


def loadline_svg(q: QPoint, prefix: str = "ll") -> str:
    """DC drain load line + Q-point on the VDS-ID plane."""
    bias = q.bias
    total_r = bias.rd_kohm + bias.rs_kohm
    intercept = bias.vdd_v / total_r
    xmax = max(bias.vdd_v * 1.05, q.vdsq_v * 1.2, 1.0)
    ymax = max(intercept * 1.06, q.idq_ma * 1.3, 0.5)
    frame = _Frame(560, 400, 0.0, xmax, 0.0, ymax)
    clip_id = f"{prefix}-clip"
    body = [
        f'<defs><clipPath id="{clip_id}"><rect x="{frame.left}" y="{frame.top}" '
        f'width="{frame.right-frame.left}" height="{frame.bottom-frame.top}"/>'
        f"</clipPath></defs>"
    ]

    # Ohmic region: VDS below the saturation boundary.
    boundary = []
    steps = 90
    for index in range(steps + 1):
        id_ma = frame.ymax * index / steps
        if q.device.kind == EMOS:
            vds = (id_ma / q.device.k_ma_v2) ** 0.5
        else:
            ratio = min(id_ma / q.device.idss_ma, 1.0)
            vds = -q.device.vp_v * ratio ** 0.5
        if vds > frame.xmax:
            boundary.append((frame.xmax, id_ma))
            break
        boundary.append((vds, id_ma))
    if boundary:
        poly = [f"{frame.left},{frame.bottom}"]
        poly += [f"{frame.x(v):.1f},{frame.y(i):.1f}" for v, i in boundary]
        poly.append(f"{frame.left},{frame.y(boundary[-1][1]):.1f}")
        body.append(
            f'<polygon points="{" ".join(poly)}" fill="#fff3e8" opacity="0.9"/>'
        )
        last_x, last_y = boundary[-1]
        body.append(
            f'<text x="{frame.left+8}" y="{frame.bottom-10}" font-size="10.5" '
            f'fill="{WARN}">OHMIC</text>'
        )
        if last_x < frame.xmax * 0.92:
            body.append(
                f'<text x="{frame.x(last_x)+8:.1f}" y="{frame.y(last_y*0.55):.1f}" '
                f'font-size="10.5" fill="#6b7f8c">SATURATION</text>'
            )
        path = " ".join(f"{frame.x(v):.1f},{frame.y(i):.1f}" for v, i in boundary)
        body.append(
            f'<polyline points="{path}" fill="none" stroke="{WARN}" '
            f'stroke-width="1.8" stroke-dasharray="6 4" clip-path="url(#{clip_id})"/>'
        )

    clipped = frame.clip(
        frame.x(0.0), frame.y(intercept), frame.x(bias.vdd_v), frame.y(0.0)
    )
    if clipped:
        x0, y0, x1, y1 = clipped
        body.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="{BLUE}" stroke-width="3.2" clip-path="url(#{clip_id})"/>'
        )

    body.append(_axes(frame, "VDS (V)", "ID (mA)",
                      _ticks(0, frame.xmax), _ticks(0, frame.ymax)))
    marker = NAVY if q.valid else WARN
    body.append(
        _q_marker(frame, q.vdsq_v, q.idq_ma,
                  f"Q ({q.vdsq_v:.2f} V, {q.idq_ma:.2f} mA)", marker)
    )
    body.append(
        _legend(frame, [
            (BLUE, "DC load line", False),
            (WARN, "VDS(sat) boundary", True),
            (marker, "Q-point" if q.valid else "Q (not validated)", False),
        ])
    )
    return _shell(560, 400, "DC drain load line and Q-point", "".join(body))


def sensitivity_svg(q: QPoint, parameter: str, label: str,
                    values: list[float], prefix: str = "sv") -> str:
    rows = sweep(q.device, q.bias, parameter, values)
    points = [(value, point) for value, point, _error in rows if point is not None]
    if not points:
        return _shell(
            560, 340, "Sensitivity chart",
            f'<text x="280" y="150" text-anchor="middle" font-size="13" '
            f'fill="{MUTED}">No physical Q-point in this sweep.</text>',
        )
    valid = [(value, point.idq_ma) for value, point in points if point.valid]
    cutoff = [
        (value, point.idq_ma) for value, point in points if point.region == CUTOFF
    ]
    unverified = [
        (value, point.idq_ma)
        for value, point in points
        if not point.valid and point.region != CUTOFF
    ]

    xmin, xmax = min(values), max(values)
    if xmax <= xmin:
        xmax = xmin + 1.0
    ymax = max(point.idq_ma for _value, point in points) * 1.18 or 1.0
    frame = _Frame(560, 340, xmin, xmax, 0.0, ymax)
    body = []
    if len(valid) > 1:
        line = " ".join(f"{frame.x(v):.1f},{frame.y(i):.1f}" for v, i in valid)
        body.append(
            f'<polyline points="{line}" fill="none" stroke="{TEAL}" '
            f'stroke-width="2.6"/>'
        )
    body.append(
        _axes(frame, label, "IDQ (mA)",
              _ticks(frame.xmin, frame.xmax), _ticks(0, frame.ymax))
    )
    for value, id_ma in valid:
        body.append(
            f'<circle cx="{frame.x(value):.1f}" cy="{frame.y(id_ma):.1f}" r="4.2" '
            f'fill="{NAVY}" stroke="#ffffff" stroke-width="1.6"/>'
        )
    for value, id_ma in cutoff:
        body.append(
            f'<circle cx="{frame.x(value):.1f}" cy="{frame.y(id_ma):.1f}" r="4.6" '
            f'fill="#ffffff" stroke="{WARN}" stroke-width="2.2"/>'
        )
    for value, id_ma in unverified:
        x, y = frame.x(value), frame.y(id_ma)
        body.append(
            f'<polygon points="{x:.1f},{y-6:.1f} {x+6:.1f},{y:.1f} '
            f'{x:.1f},{y+6:.1f} {x-6:.1f},{y:.1f}" fill="#ffffff" '
            f'stroke="{WARN}" stroke-width="2.2"/>'
        )
    legend = [(TEAL, f"IDQ vs {label}", False)]
    if valid:
        legend.append((NAVY, "Valid Q", False))
    if cutoff:
        legend.append((WARN, "Cutoff (ID=0)", False))
    if unverified:
        legend.append((WARN, "Not validated", False))
    body.append(_legend(frame, legend))
    return _shell(560, 340, f"Sensitivity of IDQ to {label}", "".join(body))
