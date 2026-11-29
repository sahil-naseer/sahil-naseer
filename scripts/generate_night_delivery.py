#!/usr/bin/env python3
"""Generate Reijo 'Night Delivery' inspired 3D isometric SVG diorama and nocturnal skyline."""

from __future__ import annotations

import html
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)

SANS = '-apple-system, BlinkMacSystemFont, "SF Pro Display", "Inter", "Segoe UI", Helvetica, Arial, sans-serif'
MONO = 'ui-monospace, SFMono-Regular, "JetBrains Mono", Menlo, Monaco, Consolas, monospace'

# Isometric projection parameters:
# +u: NW -> SE (down-right)
# +v: NE -> SW (down-left)
# +z: vertical up
CX, CY = 480.0, 268.0
UX, UY = 48.0, 24.5
VX, VY = -48.0, 24.5
KZ = 42.0


def iso(u: float, v: float, z: float = 0.0) -> tuple[float, float]:
    x = CX + u * UX + v * VX
    y = CY + u * UY + v * VY - z * KZ
    return (round(x, 2), round(y, 2))


def pts_str(pts: list[tuple[float, float]]) -> str:
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)


def poly(pts: list[tuple[float, float]], fill: str, stroke: str = "none", sw: float = 0.0, opacity: str = "") -> str:
    op = f' fill-opacity="{opacity}"' if opacity else ""
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke != "none" else ""
    return f'<polygon points="{pts_str(pts)}" fill="{fill}"{op}{st}/>'


def iso_box(
    u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
    top_fill: str, se_fill: str, sw_fill: str, stroke: str = "none", stroke_w: float = 0.0
) -> list[str]:
    """Return polygons for an isometric rectangular prism (top, +u SE face, +v SW face)."""
    top = [iso(u0, v0, z1), iso(u1, v0, z1), iso(u1, v1, z1), iso(u0, v1, z1)]
    se = [iso(u1, v0, z1), iso(u1, v1, z1), iso(u1, v1, z0), iso(u1, v0, z0)]
    sw = [iso(u0, v1, z1), iso(u1, v1, z1), iso(u1, v1, z0), iso(u0, v1, z0)]
    return [
        poly(se, se_fill, stroke, stroke_w),
        poly(sw, sw_fill, stroke, stroke_w),
        poly(top, top_fill, stroke, stroke_w),
    ]


def build_building(
    u0: float, u1: float, v0: float, v1: float, height: float,
    se_wall: str, sw_wall: str, roof_fill: str,
    win_cols_u: int = 0, win_cols_v: int = 0, stories: int = 3,
    lit_windows: set[tuple[str, int, int]] | None = None,
    pitched_ridge: str | None = None,
) -> list[str]:
    """Build a detailed multi-story isometric building with recessed windows, cornice, and dark roof."""
    els: list[str] = []
    lit = lit_windows or set()
    # Main massing
    els.extend(iso_box(u0, u1, v0, v1, 0.12, height, roof_fill, se_wall, sw_wall, stroke="#0a0b0e", stroke_w=0.7))

    # Subtle architectural cornice band near roof
    cornice_z0 = height - 0.14
    els.extend(iso_box(u0 - 0.04, u1 + 0.04, v0 - 0.04, v1 + 0.04, cornice_z0, height, roof_fill, "#1d1f26", "#15171d"))

    # Recessed window bays on +u (SE) wall
    if win_cols_u > 0:
        span_v = v1 - v0
        margin_v = 0.35
        usable_v = span_v - 2 * margin_v
        step_v = usable_v / win_cols_u
        w_v = step_v * 0.46
        for s in range(stories):
            wz0 = 0.45 + s * ((height - 0.78) / stories)
            wz1 = wz0 + ((height - 0.78) / stories) * 0.56
            for c in range(win_cols_u):
                wv0 = v0 + margin_v + c * step_v + (step_v - w_v) * 0.5
                wv1 = wv0 + w_v
                is_lit = ("se", s, c) in lit
                wfill = "#c8b375" if is_lit else "#090a0d"
                wop = "0.75" if is_lit else "0.95"
                els.append(poly(
                    [iso(u1 + 0.01, wv0, wz1), iso(u1 + 0.01, wv1, wz1), iso(u1 + 0.01, wv1, wz0), iso(u1 + 0.01, wv0, wz0)],
                    wfill, opacity=wop
                ))

    # Recessed window bays on +v (SW) wall
    if win_cols_v > 0:
        span_u = u1 - u0
        margin_u = 0.35
        usable_u = span_u - 2 * margin_u
        step_u = usable_u / win_cols_v
        w_u = step_u * 0.46
        for s in range(stories):
            wz0 = 0.45 + s * ((height - 0.78) / stories)
            wz1 = wz0 + ((height - 0.78) / stories) * 0.56
            for c in range(win_cols_v):
                wu0 = u0 + margin_u + c * step_u + (step_u - w_u) * 0.5
                wu1 = wu0 + w_u
                is_lit = ("sw", s, c) in lit
                wfill = "#bfa86b" if is_lit else "#07080b"
                wop = "0.7" if is_lit else "0.95"
                els.append(poly(
                    [iso(wu0, v1 + 0.01, wz1), iso(wu1, v1 + 0.01, wz1), iso(wu1, v1 + 0.01, wz0), iso(wu0, v1 + 0.01, wz0)],
                    wfill, opacity=wop
                ))

    # Optional pitched roof ridge (adds silhouette variety like in Night Delivery)
    if pitched_ridge == "u":
        vm = (v0 + v1) * 0.5
        rh = height + 0.75
        p_se_gable = [iso(u1, v0, height), iso(u1, vm, rh), iso(u1, v1, height)]
        p_slope_sw = [iso(u0, vm, rh), iso(u1, vm, rh), iso(u1, v1, height), iso(u0, v1, height)]
        p_slope_ne = [iso(u0, v0, height), iso(u1, v0, height), iso(u1, vm, rh), iso(u0, vm, rh)]
        els.append(poly(p_slope_ne, "#040507"))
        els.append(poly(p_slope_sw, "#07080b"))
        els.append(poly(p_se_gable, "#0b0c10"))
    elif pitched_ridge == "v":
        um = (u0 + u1) * 0.5
        rh = height + 0.75
        p_sw_gable = [iso(u0, v1, height), iso(um, v1, rh), iso(u1, v1, height)]
        p_slope_se = [iso(um, v0, rh), iso(u1, v0, height), iso(u1, v1, height), iso(um, v1, rh)]
        p_slope_nw = [iso(u0, v0, height), iso(um, v0, rh), iso(um, v1, rh), iso(u0, v1, height)]
        els.append(poly(p_slope_nw, "#040507"))
        els.append(poly(p_slope_se, "#08090c"))
        els.append(poly(p_sw_gable, "#0c0d11"))

    return els


def build_tree(u: float, v: float, kind: str, shadow_du: float, shadow_dv: float) -> list[str]:
    """Render a stylized clay tree (sphere or cone) with a dramatic nocturnal cast shadow."""
    els: list[str] = []
    # Long cast shadow on the sidewalk/asphalt
    bx, by = iso(u, v, 0.12)
    sx, sy = iso(u + shadow_du, v + shadow_dv, 0.12)
    # Tapered shadow polygon
    perp_x, perp_y = -(sy - by), (sx - bx)
    norm = math.hypot(perp_x, perp_y) or 1.0
    px, py = perp_x / norm * 6.5, perp_y / norm * 6.5
    els.append(
        f'<polygon points="{bx - px:.2f},{by - py:.2f} {bx + px:.2f},{by + py:.2f} {sx:.2f},{sy:.2f}" '
        f'fill="#040507" fill-opacity="0.72"/>'
    )
    # Slender dark trunk
    tx0, ty0 = iso(u, v, 0.12)
    tx1, ty1 = iso(u, v, 0.38)
    els.append(f'<line x1="{tx0}" y1="{ty0}" x2="{tx1}" y2="{ty1}" stroke="#1c1e24" stroke-width="3" stroke-linecap="round"/>')

    if kind == "sphere":
        cx, cy = iso(u, v, 0.56)
        els.append(f'<circle cx="{cx}" cy="{cy}" r="11.5" fill="url(#clay-sphere)"/>')
    else:
        apex = iso(u, v, 0.92)
        left = iso(u - 0.14, v + 0.14, 0.30)
        mid = iso(u + 0.16, v + 0.16, 0.30)
        right = iso(u + 0.14, v - 0.14, 0.30)
        els.append(poly([apex, left, mid], "#c9c6be"))
        els.append(poly([apex, mid, right], "#85847f"))
    return els


def build_bench(u: float, v: float, axis: str) -> list[str]:
    if axis == "u":
        return iso_box(u - 0.28, u + 0.28, v - 0.10, v + 0.10, 0.12, 0.24, "#d6d4cc", "#8e8d87", "#6f6e69")
    return iso_box(u - 0.10, u + 0.10, v - 0.28, v + 0.28, 0.12, 0.24, "#d6d4cc", "#8e8d87", "#6f6e69")


def build_bus_shelter(u: float, v: float, facing: str) -> list[str]:
    """Glowing warm-gold glass bus shelter like in Night Delivery."""
    els: list[str] = []
    if facing == "se":  # sits on NW sidewalk along Ave 1
        # Soft warm floor spill
        lx, ly = iso(u, v + 0.25, 0.12)
        els.append(f'<ellipse cx="{lx}" cy="{ly}" rx="48" ry="25" fill="url(#shelter-glow)"/>')
        # Back & side glowing panels
        els.extend(iso_box(u - 0.52, u + 0.52, v - 0.22, v + 0.18, 0.12, 0.68, "#d4bc7c", "#c8b070", "#a6925c"))
        # Dark roof canopy
        els.extend(iso_box(u - 0.58, u + 0.58, v - 0.26, v + 0.26, 0.68, 0.76, "#252830", "#16181d", "#111318"))
    else:  # sits on NE sidewalk along Ave 2
        lx, ly = iso(u - 0.25, v, 0.12)
        els.append(f'<ellipse cx="{lx}" cy="{ly}" rx="48" ry="25" fill="url(#shelter-glow)"/>')
        els.extend(iso_box(u - 0.22, u + 0.18, v - 0.52, v + 0.52, 0.12, 0.68, "#d4bc7c", "#b59f64", "#c8b070"))
        els.extend(iso_box(u - 0.26, u + 0.26, v - 0.58, v + 0.58, 0.68, 0.76, "#252830", "#16181d", "#111318"))
    return els


def build_streetlamp(u: float, v: float, arm_du: float, arm_dv: float, shadow_du: float, shadow_dv: float) -> list[str]:
    """Slender dark streetlamp with warm light pool on ground and glowing bulb."""
    els: list[str] = []
    # Ground light pool
    px, py = iso(u + arm_du * 1.4, v + arm_dv * 1.4, 0.02)
    els.append(f'<ellipse cx="{px}" cy="{py}" rx="86" ry="45" fill="url(#lamp-pool)"/>')
    # Shadow of pole
    bx, by = iso(u, v, 0.12)
    sx, sy = iso(u + shadow_du, v + shadow_dv, 0.12)
    els.append(f'<line x1="{bx}" y1="{by}" x2="{sx}" y2="{sy}" stroke="#040507" stroke-opacity="0.65" stroke-width="3"/>')
    # Pole & overhanging arm
    tx, ty = iso(u, v, 1.38)
    ax, ay = iso(u + arm_du, v + arm_dv, 1.38)
    els.append(f'<polyline points="{bx},{by} {tx},{ty} {ax},{ay}" fill="none" stroke="#1e2026" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')
    # Glowing luminaire
    els.append(f'<circle cx="{ax}" cy="{ay + 1.5}" r="4.5" fill="#fff5cc" fill-opacity="0.45"/>')
    els.append(f'<ellipse cx="{ax}" cy="{ay + 1.5}" rx="3.2" ry="1.8" fill="#fff8dc"/>')
    return els


def build_traffic_signal(u: float, v: float, phase: str) -> list[str]:
    """Corner traffic signal pole with synchronized 12s red/green cycle."""
    els: list[str] = []
    bx, by = iso(u, v, 0.12)
    tx, ty = iso(u, v, 0.96)
    els.append(f'<line x1="{bx}" y1="{by}" x2="{tx}" y2="{ty}" stroke="#181a20" stroke-width="2.4" stroke-linecap="round"/>')
    els.append(f'<rect x="{tx - 3.2}" y="{ty - 12}" width="6.4" height="13" rx="2" fill="#0d0e12" stroke="#262932" stroke-width="0.6"/>')

    # Phase A (NW-SE): Green 0..0.46, Amber 0.46..0.52, Red 0.52..1.0
    # Phase B (NE-SW): Red 0..0.52, Green 0.52..0.94, Amber 0.94..1.0
    if phase == "nwse":
        red_vals = "0.18;0.18;1;1;0.18"
        red_times = "0;0.51;0.52;0.99;1"
        grn_vals = "1;1;0.18;0.18;1"
        grn_times = "0;0.47;0.48;0.99;1"
    else:
        red_vals = "1;1;0.18;0.18;1"
        red_times = "0;0.51;0.52;0.98;1"
        grn_vals = "0.18;0.18;1;1;0.18"
        grn_times = "0;0.51;0.52;0.96;1"

    els.append(
        f'<circle cx="{tx}" cy="{ty - 8.5}" r="2.1" fill="#e03c28">'
        f'<animate attributeName="opacity" values="{red_vals}" keyTimes="{red_times}" calcMode="discrete" dur="12s" repeatCount="indefinite"/>'
        f'</circle>'
    )
    els.append(
        f'<circle cx="{tx}" cy="{ty - 3.2}" r="2.1" fill="#35c459">'
        f'<animate attributeName="opacity" values="{grn_vals}" keyTimes="{grn_times}" calcMode="discrete" dur="12s" repeatCount="indefinite"/>'
        f'</circle>'
    )
    return els


def build_vehicle(kind: str, direction: str, u_center: float, v_center: float) -> list[str]:
    """Construct an isometric 3D vehicle centered at (u_center, v_center) with headlight cone & taillights."""
    els: list[str] = []

    # Palette by vehicle type
    if kind in ("van", "truck"):
        top_c, se_c, sw_c = "#e6e4dc", "#bdbbb3", "#9b9a93"
        cab_top, cab_se, cab_sw = "#dedcd4", "#b2b0a8", "#8e8d87"
    else:  # dark compact car
        top_c, se_c, sw_c = "#2c2f37", "#1e2026", "#16181d"
        cab_top, cab_se, cab_sw = "#252830", "#1a1c22", "#121318"

    if direction in ("+u", "-u"):
        sgn = 1.0 if direction == "+u" else -1.0
        half_len = 0.44 if kind == "truck" else (0.38 if kind == "van" else 0.30)
        half_w = 0.21 if kind in ("van", "truck") else 0.18
        u0, u1 = u_center - half_len, u_center + half_len
        v0, v1 = v_center - half_w, v_center + half_w

        # Headlight beam projected forward on the road
        uf = u1 if sgn > 0 else u0
        ub = u0 if sgn > 0 else u1
        beam_tip_u = uf + sgn * 1.95
        beam_pts = [
            iso(uf, v0 + 0.03, 0.03),
            iso(uf, v1 - 0.03, 0.03),
            iso(beam_tip_u, v1 + 0.36, 0.02),
            iso(beam_tip_u, v0 - 0.36, 0.02),
        ]
        grad_id = f"beam_{'pu' if sgn > 0 else 'mu'}"
        els.append(poly(beam_pts, f"url(#{grad_id})"))

        # Ground contact shadow
        sh_pts = [iso(u0 - 0.04, v0 - 0.04, 0.01), iso(u1 + 0.04, v0 - 0.04, 0.01), iso(u1 + 0.04, v1 + 0.04, 0.01), iso(u0 - 0.04, v1 + 0.04, 0.01)]
        els.append(poly(sh_pts, "#040507", opacity="0.72"))

        # Body & cab + windshield
        if kind == "truck":
            if sgn > 0:
                els.extend(iso_box(u0, u1 - 0.22, v0, v1, 0.08, 0.56, top_c, se_c, sw_c, "#101216", 0.5))
                els.extend(iso_box(u1 - 0.22, u1, v0 + 0.01, v1 - 0.01, 0.06, 0.40, cab_top, cab_se, cab_sw, "#101216", 0.5))
                els.append(poly([iso(u1 + 0.005, v0 + 0.04, 0.36), iso(u1 + 0.005, v1 - 0.04, 0.36), iso(u1 + 0.005, v1 - 0.04, 0.24), iso(u1 + 0.005, v0 + 0.04, 0.24)], "#14161c"))
            else:
                els.extend(iso_box(u0, u0 + 0.22, v0 + 0.01, v1 - 0.01, 0.06, 0.40, cab_top, cab_se, cab_sw, "#101216", 0.5))
                els.extend(iso_box(u0 + 0.22, u1, v0, v1, 0.08, 0.56, top_c, se_c, sw_c, "#101216", 0.5))
        elif kind == "van":
            els.extend(iso_box(u0, u1, v0, v1, 0.06, 0.42, top_c, se_c, sw_c, "#101216", 0.5))
            if sgn > 0:
                els.append(poly([iso(u1 + 0.005, v0 + 0.04, 0.37), iso(u1 + 0.005, v1 - 0.04, 0.37), iso(u1 + 0.005, v1 - 0.04, 0.24), iso(u1 + 0.005, v0 + 0.04, 0.24)], "#14161c"))
        else:
            els.extend(iso_box(u0, u1, v0, v1, 0.05, 0.24, top_c, se_c, sw_c, "#090a0d", 0.5))
            els.extend(iso_box(u0 + 0.08, u1 - 0.09, v0 + 0.02, v1 - 0.02, 0.24, 0.34, cab_top, cab_se, cab_sw, "#090a0d", 0.4))

        # Headlights (when facing camera, sgn > 0) & taillights (when rear faces camera, sgn < 0)
        for tv in (v0 + 0.05, v1 - 0.05):
            if sgn > 0:
                hx, hy = iso(uf + 0.005, tv, 0.14)
                els.append(f'<circle cx="{hx}" cy="{hy}" r="2.3" fill="#fff7d1"/>')
            else:
                rx, ry = iso(ub + 0.005, tv, 0.14)
                els.append(f'<circle cx="{rx}" cy="{ry}" r="2.1" fill="#e03c28"/>')

    else:  # "+v" or "-v"
        sgn = 1.0 if direction == "+v" else -1.0
        half_len = 0.44 if kind == "truck" else (0.38 if kind == "van" else 0.30)
        half_w = 0.21 if kind in ("van", "truck") else 0.18
        u0, u1 = u_center - half_w, u_center + half_w
        v0, v1 = v_center - half_len, v_center + half_len

        vf = v1 if sgn > 0 else v0
        vb = v0 if sgn > 0 else v1
        beam_tip_v = vf + sgn * 1.95
        beam_pts = [
            iso(u0 + 0.03, vf, 0.03),
            iso(u1 - 0.03, vf, 0.03),
            iso(u1 + 0.36, beam_tip_v, 0.02),
            iso(u0 - 0.36, beam_tip_v, 0.02),
        ]
        grad_id = f"beam_{'pv' if sgn > 0 else 'mv'}"
        els.append(poly(beam_pts, f"url(#{grad_id})"))

        sh_pts = [iso(u0 - 0.04, v0 - 0.04, 0.01), iso(u1 + 0.04, v0 - 0.04, 0.01), iso(u1 + 0.04, v1 + 0.04, 0.01), iso(u0 - 0.04, v1 + 0.04, 0.01)]
        els.append(poly(sh_pts, "#040507", opacity="0.72"))

        if kind == "truck":
            if sgn > 0:
                els.extend(iso_box(u0, u1, v0, v1 - 0.22, 0.08, 0.56, top_c, se_c, sw_c, "#101216", 0.5))
                els.extend(iso_box(u0 + 0.01, u1 - 0.01, v1 - 0.22, v1, 0.06, 0.40, cab_top, cab_se, cab_sw, "#101216", 0.5))
                els.append(poly([iso(u0 + 0.04, v1 + 0.005, 0.36), iso(u1 - 0.04, v1 + 0.005, 0.36), iso(u1 - 0.04, v1 + 0.005, 0.24), iso(u0 + 0.04, v1 + 0.005, 0.24)], "#14161c"))
            else:
                els.extend(iso_box(u0 + 0.01, u1 - 0.01, v0, v0 + 0.22, 0.06, 0.40, cab_top, cab_se, cab_sw, "#101216", 0.5))
                els.extend(iso_box(u0, u1, v0 + 0.22, v1, 0.08, 0.56, top_c, se_c, sw_c, "#101216", 0.5))
        elif kind == "van":
            els.extend(iso_box(u0, u1, v0, v1, 0.06, 0.42, top_c, se_c, sw_c, "#101216", 0.5))
            if sgn > 0:
                els.append(poly([iso(u0 + 0.04, v1 + 0.005, 0.37), iso(u1 - 0.04, v1 + 0.005, 0.37), iso(u1 - 0.04, v1 + 0.005, 0.24), iso(u0 + 0.04, v1 + 0.005, 0.24)], "#14161c"))
        else:
            els.extend(iso_box(u0, u1, v0, v1, 0.05, 0.24, top_c, se_c, sw_c, "#090a0d", 0.5))
            els.extend(iso_box(u0 + 0.02, u1 - 0.02, v0 + 0.08, v1 - 0.09, 0.24, 0.34, cab_top, cab_se, cab_sw, "#090a0d", 0.4))

        for tu in (u0 + 0.05, u1 - 0.05):
            if sgn > 0:
                hx, hy = iso(tu, vf + 0.005, 0.14)
                els.append(f'<circle cx="{hx}" cy="{hy}" r="2.3" fill="#fff7d1"/>')
            else:
                rx, ry = iso(tu, vb + 0.005, 0.14)
                els.append(f'<circle cx="{rx}" cy="{ry}" r="2.1" fill="#e03c28"/>')

    return els


def anim_vehicle(
    kind: str, direction: str, u_base: float, v_base: float,
    du_vals: list[float], dv_vals: list[float], key_times: list[float], dur: str = "12s"
) -> str:
    """Wrap a vehicle in an animated <g> with synchronized isometric translation."""
    inner = "\n      ".join(build_vehicle(kind, direction, u_base, v_base))
    trans_vals = ";".join(
        f"{du * UX + dv * VX:.2f} {du * UY + dv * VY:.2f}"
        for du, dv in zip(du_vals, dv_vals)
    )
    kt_str = ";".join(f"{k:.2f}" for k in key_times)
    return (
        f'  <g>\n'
        f'    <animateTransform attributeName="transform" type="translate" '
        f'values="{trans_vals}" keyTimes="{kt_str}" dur="{dur}" repeatCount="indefinite"/>\n'
        f'      {inner}\n'
        f'  </g>'
    )


def build_night_delivery_svg() -> str:
    layers: list[str] = []

    # 1. Ground Asphalt Crossroad
    layers.append(poly([iso(-12, -12), iso(12, -12), iso(12, 12), iso(-12, 12)], "#0b0c10"))
    layers.append(poly([iso(-12, -1.7), iso(12, -1.7), iso(12, 1.7), iso(-12, 1.7)], "#24272e"))
    layers.append(poly([iso(-1.7, -12), iso(1.7, -12), iso(1.7, 12), iso(-1.7, 12)], "#24272e"))

    # Center dashed lane dividers
    for s in range(-10, 11):
        if -2 <= s <= 1:
            continue
        layers.append(poly([iso(s + 0.15, -0.04, 0.01), iso(s + 0.68, -0.04, 0.01), iso(s + 0.68, 0.04, 0.01), iso(s + 0.15, 0.04, 0.01)], "#686b72", opacity="0.65"))
        layers.append(poly([iso(-0.04, s + 0.15, 0.01), iso(0.04, s + 0.15, 0.01), iso(0.04, s + 0.68, 0.01), iso(-0.04, s + 0.68, 0.01)], "#686b72", opacity="0.65"))

    # Zebra crosswalks on all 4 intersection mouths
    for stripe in range(-4, 5):
        sv = stripe * 0.33
        layers.append(poly([iso(-2.55, sv - 0.09, 0.01), iso(-1.90, sv - 0.09, 0.01), iso(-1.90, sv + 0.09, 0.01), iso(-2.55, sv + 0.09, 0.01)], "#9a9991", opacity="0.72"))
        layers.append(poly([iso(1.90, sv - 0.09, 0.01), iso(2.55, sv - 0.09, 0.01), iso(2.55, sv + 0.09, 0.01), iso(1.90, sv + 0.09, 0.01)], "#9a9991", opacity="0.72"))
        layers.append(poly([iso(sv - 0.09, -2.55, 0.01), iso(sv + 0.09, -2.55, 0.01), iso(sv + 0.09, -1.90, 0.01), iso(sv - 0.09, -1.90, 0.01)], "#9a9991", opacity="0.72"))
        layers.append(poly([iso(sv - 0.09, 1.90, 0.01), iso(sv + 0.09, 1.90, 0.01), iso(sv + 0.09, 2.55, 0.01), iso(sv - 0.09, 2.55, 0.01)], "#9a9991", opacity="0.72"))

    # 2. Raised Sidewalk Curbs (all 4 corners)
    sidewalks = [
        (-12.0, -1.7, -12.0, -1.7),  # North
        (-12.0, -1.7, 1.7, 12.0),    # West
        (1.7, 12.0, -12.0, -1.7),    # East
        (1.7, 12.0, 1.7, 12.0),      # South
    ]
    for su0, su1, sv0, sv1 in sidewalks:
        layers.extend(iso_box(su0, su1, sv0, sv1, 0.0, 0.12, "#464952", "#2a2d34", "#22242a"))

    # 3. Streetlamps & Dramatic Light Pools (back sidewalks first)
    lamps_back = [
        (-4.5, -1.9, 0.0, 0.55, -0.9, -0.6),
        (-7.6, -1.9, 0.0, 0.55, -0.9, -0.6),
        (-1.9, -4.5, 0.55, 0.0, -0.6, -0.9),
        (-1.9, -7.6, 0.55, 0.0, -0.6, -0.9),
        (3.4, -1.9, 0.0, 0.55, 0.6, -0.9),
        (6.8, -1.9, 0.0, 0.55, 0.6, -0.9),
        (-1.9, 3.4, 0.55, 0.0, -0.9, 0.6),
        (-1.9, 6.8, 0.55, 0.0, -0.9, 0.6),
    ]
    # Add light pools first so road & trees sit inside them
    for lu, lv, adu, adv, _, _ in lamps_back:
        px, py = iso(lu + adu * 1.35, lv + adv * 1.35, 0.04)
        layers.append(f'<ellipse cx="{px}" cy="{py}" rx="94" ry="48" fill="url(#lamp-pool)"/>')

    # Intersection warm central haze
    ix, iy = iso(0, 0, 0.04)
    layers.append(f'<ellipse cx="{ix}" cy="{iy}" rx="115" ry="60" fill="url(#center-haze)"/>')

    # 4. Back Architectural Blocks (North, West, East)
    lit_north = {("se", 0, 1), ("se", 1, 3), ("sw", 0, 2), ("sw", 1, 0)}
    layers.extend(build_building(-10.5, -2.95, -10.5, -2.95, 3.45, "#23262e", "#1a1c23", "#050507", win_cols_u=6, win_cols_v=6, stories=3, lit_windows=lit_north))
    layers.extend(build_building(-10.5, -2.95, 2.95, 10.5, 3.10, "#272a33", "#171920", "#050507", win_cols_u=6, win_cols_v=0, stories=3, pitched_ridge="u"))
    layers.extend(build_building(2.95, 10.5, -10.5, -2.95, 3.20, "#1d1f26", "#23262e", "#050507", win_cols_u=0, win_cols_v=6, stories=3, pitched_ridge="v"))

    # 5. Glowing Glass Bus Shelters
    layers.extend(build_bus_shelter(-5.8, -2.30, "se"))
    layers.extend(build_bus_shelter(-2.30, -5.8, "sw"))

    # 6. Sidewalk Miniature Clay Trees, Benches & Lamp Posts
    trees = [
        (-3.6, -2.2, "sphere", -0.85, -0.55),
        (-3.1, -2.35, "cone", -0.85, -0.55),
        (-2.2, -3.6, "sphere", -0.55, -0.85),
        (-2.35, -3.1, "cone", -0.55, -0.85),
        (2.4, -2.2, "cone", 0.65, -0.75),
        (2.8, -2.3, "sphere", 0.65, -0.75),
        (4.6, -2.2, "sphere", 0.65, -0.75),
        (-2.2, 2.5, "sphere", -0.75, 0.65),
        (-2.35, 3.9, "cone", -0.75, 0.65),
    ]
    for tu, tv, tk, sdu, sdv in trees:
        layers.extend(build_tree(tu, tv, tk, sdu, sdv))

    layers.extend(build_bench(-4.1, -2.4, "u"))
    layers.extend(build_bench(4.1, -2.4, "u"))
    layers.extend(build_bench(-2.4, 4.3, "v"))

    for lu, lv, adu, adv, sdu, sdv in lamps_back:
        # Pole + bulb (light pool already placed beneath)
        bx, by = iso(lu, lv, 0.12)
        sx, sy = iso(lu + sdu, lv + sdv, 0.12)
        tx, ty = iso(lu, lv, 1.38)
        ax, ay = iso(lu + adu, lv + adv, 1.38)
        layers.append(f'<line x1="{bx}" y1="{by}" x2="{sx}" y2="{sy}" stroke="#040507" stroke-opacity="0.58" stroke-width="2.5"/>')
        layers.append(f'<polyline points="{bx},{by} {tx},{ty} {ax},{ay}" fill="none" stroke="#1e2026" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
        layers.append(f'<circle cx="{ax}" cy="{ay + 1.5}" r="4.5" fill="#fff5cc" fill-opacity="0.45"/>')
        layers.append(f'<ellipse cx="{ax}" cy="{ay + 1.5}" rx="3.2" ry="1.8" fill="#fff8dc"/>')

    # Back two corner traffic signals (behind vehicles passing South/East)
    layers.extend(build_traffic_signal(-1.90, -1.90, "nwse"))
    layers.extend(build_traffic_signal(1.90, -1.90, "nesw"))

    # 7. Animated 3D Isometric Vehicles (12s seamless loop synchronized with traffic signals)
    # NW -> SE White Delivery Van 1 (starts offscreen, crosses on green 0..0.48)
    layers.append(anim_vehicle("van", "+u", 0.0, 0.82, [-12.5, -3.5, 0.5, 12.5, 12.5], [0.0]*5, [0.0, 0.14, 0.27, 0.52, 1.0]))
    # NW -> SE White Delivery Van 2 (seamless wrap: starts at stop line u=-2.75 at t=0, clears, returns & brakes at u=-2.75 by t=0.88)
    layers.append(anim_vehicle("van", "+u", 0.0, 0.82, [-2.75, 2.0, 12.5, 12.5, -12.5, -2.75, -2.75], [0.0]*7, [0.0, 0.16, 0.42, 0.56, 0.57, 0.88, 1.0]))
    # SE -> NW Dark Compact Car (crosses during NW-SE green)
    layers.append(anim_vehicle("car", "-u", 0.0, -0.82, [12.5, 12.5, 1.0, -12.5, -12.5], [0.0]*5, [0.0, 0.08, 0.28, 0.52, 1.0]))
    # NE -> SW White Delivery Van (queues at NE bus shelter stop line v=-2.75 on red, rolls through on green 0.52..0.95)
    layers.append(anim_vehicle("van", "+v", -0.82, 0.0, [0.0]*6, [-12.5, -2.75, -2.75, 1.5, 12.5, 12.5], [0.0, 0.24, 0.52, 0.72, 0.96, 1.0]))
    # NE -> SW White Box Truck (queues behind NE Van at v=-5.0, rolls through on green)
    layers.append(anim_vehicle("truck", "+v", -0.82, 0.0, [0.0]*6, [-14.0, -5.0, -5.0, 0.0, 12.5, 12.5], [0.0, 0.28, 0.54, 0.78, 0.99, 1.0]))
    # SW -> NE White Van (approaches & crosses on NE-SW green 0.50..0.96)
    layers.append(anim_vehicle("van", "-v", 0.82, 0.0, [0.0]*5, [12.5, 12.5, 0.0, -12.5, -12.5], [0.0, 0.48, 0.72, 0.96, 1.0]))

    # Front two corner traffic signals
    layers.extend(build_traffic_signal(-1.90, 1.90, "nesw"))
    layers.extend(build_traffic_signal(1.90, 1.90, "nwse"))

    # 8. Foreground South Pitch-Black Block (occludes exiting traffic cleanly + frames title)
    layers.extend(build_building(2.95, 11.5, 2.95, 11.5, 2.95, "#08090c", "#08090c", "#050507", pitched_ridge="u"))

    # Foreground edge vignette for cinematic depth
    vignette = '<rect width="960" height="540" fill="url(#vignette)" pointer-events="none"/>'

    # Minimal editorial title nestled inside the pitch-black foreground rooftop negative space (zero box/border)
    title_block = """
  <g>
    <text x="480" y="492" text-anchor="middle" class="nd-title">SAHIL NASEER</text>
    <text x="480" y="514" text-anchor="middle" class="nd-sub">FORWARD DEPLOYED ENGINEER  ·  CO-FOUNDER @ TAMYIZ</text>
  </g>"""

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="960" height="540" viewBox="0 0 960 540" role="img" aria-label="Night Delivery — Sahil Naseer Isometric Diorama">
  <style>
    .nd-title {{ font-family: {SANS}; font-size: 23px; font-weight: 800; fill: #eae8e0; letter-spacing: 3.5px; }}
    .nd-sub {{ font-family: {MONO}; font-size: 11px; font-weight: 500; fill: #c8b375; letter-spacing: 2.2px; }}
  </style>
  <defs>
    <radialGradient id="lamp-pool" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fff4c2" stop-opacity="0.46"/>
      <stop offset="45%" stop-color="#e8d38a" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#e8d38a" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="center-haze" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#e8d38a" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#e8d38a" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="shelter-glow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#f2dc98" stop-opacity="0.44"/>
      <stop offset="65%" stop-color="#c8b070" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#c8b070" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="clay-sphere" cx="38%" cy="30%" r="65%">
      <stop offset="0%" stop-color="#e8e6de"/>
      <stop offset="58%" stop-color="#a8a7a0"/>
      <stop offset="100%" stop-color="#4e5057"/>
    </radialGradient>
    <linearGradient id="beam_pu" x1="0%" y1="0%" x2="100%" y2="52%">
      <stop offset="0%" stop-color="#fff6cc" stop-opacity="0.62"/>
      <stop offset="45%" stop-color="#e8d38a" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#e8d38a" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="beam_mu" x1="100%" y1="100%" x2="0%" y2="48%">
      <stop offset="0%" stop-color="#fff6cc" stop-opacity="0.62"/>
      <stop offset="45%" stop-color="#e8d38a" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#e8d38a" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="beam_pv" x1="100%" y1="0%" x2="0%" y2="52%">
      <stop offset="0%" stop-color="#fff6cc" stop-opacity="0.62"/>
      <stop offset="45%" stop-color="#e8d38a" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#e8d38a" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="beam_mv" x1="0%" y1="100%" x2="100%" y2="48%">
      <stop offset="0%" stop-color="#fff6cc" stop-opacity="0.62"/>
      <stop offset="45%" stop-color="#e8d38a" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#e8d38a" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="vignette" cx="50%" cy="45%" r="68%">
      <stop offset="60%" stop-color="#040507" stop-opacity="0"/>
      <stop offset="100%" stop-color="#040507" stop-opacity="0.68"/>
    </radialGradient>
    <clipPath id="scene-clip">
      <rect width="960" height="540" rx="16"/>
    </clipPath>
  </defs>

  <g clip-path="url(#scene-clip)">
    <rect width="960" height="540" fill="#060709"/>
{chr(10).join("    " + ln for ln in layers)}
    {vignette}
{title_block}
  </g>
</svg>
"""


def build_night_skyline_svg() -> str:
    """Build a 30-day contribution skyline with lit amber windows and a cruising delivery van."""
    days = [
        ("Oct 31", 4), ("Nov 01", 0), ("Nov 02", 30), ("Nov 03", 22), ("Nov 04", 4),
        ("Nov 05", 0), ("Nov 06", 0), ("Nov 07", 1), ("Nov 08", 14), ("Nov 09", 2),
        ("Nov 10", 0), ("Nov 11", 8), ("Nov 12", 2), ("Nov 13", 0), ("Nov 14", 33),
        ("Nov 15", 0), ("Nov 16", 26), ("Nov 17", 0), ("Nov 18", 4), ("Nov 19", 6),
        ("Nov 20", 8), ("Nov 21", 0), ("Nov 22", 0), ("Nov 23", 24), ("Nov 24", 0),
        ("Nov 25", 9), ("Nov 26", 15), ("Nov 27", 27), ("Nov 28", 0), ("Nov 29", 43),
    ]
    els: list[str] = []
    road_y = 128.0
    x_start = 42.0
    slot_w = (960.0 - 84.0) / len(days)

    for i, (label, cnt) in enumerate(days):
        bx = x_start + i * slot_w + 2.5
        bw = slot_w - 5.0
        bh = 8.0 if cnt == 0 else (16.0 + (cnt / 43.0) * 64.0)
        by = road_y - bh
        b_fill = "#12141a" if cnt == 0 else "#1a1d24"
        top_edge = "#242730" if cnt == 0 else "#333742"
        els.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="1.5" fill="{b_fill}"/>')
        els.append(f'<line x1="{bx:.1f}" y1="{by:.1f}" x2="{bx + bw:.1f}" y2="{by:.1f}" stroke="{top_edge}" stroke-width="1"/>')

        if cnt > 0:
            rows = max(1, int((bh - 8) // 8))
            for r in range(rows):
                for c in range(2):
                    wx = bx + 5.0 + c * (bw * 0.44)
                    wy = by + 5.0 + r * 8.0
                    if wy + 4 < road_y - 2:
                        lit = (i + r + c) % 2 == 0 or cnt >= 24
                        w_col = "#e8d38a" if lit else "#0b0c10"
                        w_op = "0.85" if lit else "0.9"
                        els.append(f'<rect x="{wx:.1f}" y="{wy:.1f}" width="4.5" height="3.8" rx="0.5" fill="{w_col}" fill-opacity="{w_op}"/>')

        if cnt == 43:
            cx = bx + bw / 2.0
            els.append(f'<circle cx="{cx:.1f}" cy="{by - 6:.1f}" r="3.2" fill="#e8d38a"><animate attributeName="opacity" values="0.35;1;0.35" dur="2.2s" repeatCount="indefinite"/></circle>')
            els.append(f'<text x="{cx:.1f}" y="{by - 14:.1f}" text-anchor="middle" class="sky-peak">43</text>')

    # Roadway + dashed lane + cruising bone-white delivery van
    els.append(f'<rect x="0" y="{road_y}" width="960" height="27" fill="#16181e"/>')
    els.append(f'<line x1="0" y1="{road_y}" x2="960" y2="{road_y}" stroke="#282b33" stroke-width="1"/>')
    for dx in range(18, 960, 44):
        els.append(f'<rect x="{dx}" y="{road_y + 12}" width="20" height="1.8" fill="#4f525b" fill-opacity="0.65"/>')

    # Cruising delivery van (seamless left-to-right loop)
    van_svg = """
    <g>
      <animateTransform attributeName="transform" type="translate" from="-140 0" to="1040 0" dur="10s" repeatCount="indefinite"/>
      <polygon points="46,133 142,123 142,147 46,141" fill="url(#sky-beam)"/>
      <rect x="0" y="139" width="46" height="4" rx="2" fill="#040507" fill-opacity="0.7"/>
      <path d="M 2 126 H 34 L 44 132 V 140 H 2 Z" fill="#dcdad2"/>
      <polygon points="33,128 40,132 33,132" fill="#23262e"/>
      <circle cx="11" cy="140" r="3.2" fill="#14161b" stroke="#6d7078" stroke-width="1"/>
      <circle cx="36" cy="140" r="3.2" fill="#14161b" stroke="#6d7078" stroke-width="1"/>
      <circle cx="44" cy="136" r="1.8" fill="#fff7d1"/>
      <circle cx="2" cy="135" r="1.8" fill="#e03c28"/>
    </g>"""

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="960" height="155" viewBox="0 0 960 155" role="img" aria-label="30-Day Contribution Skyline">
  <defs>
    <linearGradient id="sky-beam" x1="0%" y1="50%" x2="100%" y2="50%">
      <stop offset="0%" stop-color="#fff4c2" stop-opacity="0.58"/>
      <stop offset="55%" stop-color="#e8d38a" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#e8d38a" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="sky-clip">
      <rect width="960" height="155" rx="14"/>
    </clipPath>
  </defs>
  <style>
    .sky-eyebrow {{ font-family: {MONO}; font-size: 11px; font-weight: 600; fill: #e8d38a; letter-spacing: 1.8px; }}
    .sky-stat {{ font-family: {MONO}; font-size: 11px; fill: #8c8e94; }}
    .sky-peak {{ font-family: {MONO}; font-size: 10px; font-weight: 700; fill: #e8d38a; }}
  </style>
  <g clip-path="url(#sky-clip)">
    <rect width="960" height="155" fill="#060709"/>
    <text x="24" y="25" class="sky-eyebrow">NIGHT SHIFT  ·  30-DAY ACTIVITY</text>
    <text x="936" y="25" text-anchor="end" class="sky-stat">371 contributions  ·  331 commits  ·  32 PRs</text>
{chr(10).join("    " + e for e in els)}
{van_svg}
  </g>
</svg>
"""


def main() -> None:
    (OUT_DIR / "night-delivery.svg").write_text(build_night_delivery_svg(), encoding="utf-8")
    (OUT_DIR / "night-skyline.svg").write_text(build_night_skyline_svg(), encoding="utf-8")
    print("Generated assets/night-delivery.svg and assets/night-skyline.svg")


if __name__ == "__main__":
    main()
