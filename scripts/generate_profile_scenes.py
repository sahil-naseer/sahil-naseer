#!/usr/bin/env python3
"""Generate Sahil Naseer's curated Night Shift District & Telemetry SVGs."""

from __future__ import annotations

import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)

SANS = '-apple-system, BlinkMacSystemFont, "SF Pro Display", "Inter", "Segoe UI", Helvetica, Arial, sans-serif'
MONO = 'ui-monospace, SFMono-Regular, "JetBrains Mono", Menlo, Monaco, Consolas, monospace'

CX, CY = 480.0, 196.0
UX, UY = 48.0, 23.0
VX, VY = -48.0, 23.0
KZ = 40.0


def iso(u: float, v: float, z: float = 0.0) -> tuple[float, float]:
    x = CX + u * UX + v * VX
    y = CY + u * UY + v * VY - z * KZ
    return (round(x, 2), round(y, 2))


def pts_str(pts: list[tuple[float, float]]) -> str:
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)


def poly(pts: list[tuple[float, float]], fill: str, stroke: str = "none", stroke_w: float = 0.0, opacity: str = "") -> str:
    op = f' fill-opacity="{opacity}"' if opacity else ""
    st = f' stroke="{stroke}" stroke-width="{stroke_w}"' if stroke != "none" else ""
    return f'<polygon points="{pts_str(pts)}" fill="{fill}"{op}{st}/>'


def iso_box(
    u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
    top_fill: str, se_fill: str, sw_fill: str, stroke: str = "none", stroke_w: float = 0.0
) -> list[str]:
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
    lit_color: str = "#c8b375",
    pitched_ridge: str | None = None,
) -> list[str]:
    els: list[str] = []
    lit = lit_windows or set()
    els.extend(iso_box(u0, u1, v0, v1, 0.12, height, roof_fill, se_wall, sw_wall))

    cornice_z0 = height - 0.14
    els.extend(iso_box(u0 - 0.04, u1 + 0.04, v0 - 0.04, v1 + 0.04, cornice_z0, height, roof_fill, "#191c23", "#13151b"))
    if height > 1.8:
        els.extend(iso_box(u0 - 0.02, u1 + 0.02, v0 - 0.02, v1 + 0.02, 0.92, 0.99, roof_fill, "#262a33", "#1e2129"))

    if win_cols_u > 0:
        span_v = v1 - v0
        margin_v = 0.35
        step_v = (span_v - 2 * margin_v) / win_cols_u
        w_v = step_v * 0.45
        for s in range(stories):
            wz0 = 0.42 + s * ((height - 0.72) / stories)
            wz1 = wz0 + ((height - 0.72) / stories) * 0.54
            for c in range(win_cols_u):
                wv0 = v0 + margin_v + c * step_v + (step_v - w_v) * 0.5
                wv1 = wv0 + w_v
                is_lit = ("se", s, c) in lit
                wfill = lit_color if is_lit else "#090a0e"
                wop = "0.78" if is_lit else "0.94"
                els.append(poly(
                    [iso(u1 + 0.01, wv0, wz1), iso(u1 + 0.01, wv1, wz1), iso(u1 + 0.01, wv1, wz0), iso(u1 + 0.01, wv0, wz0)],
                    wfill, opacity=wop
                ))

    if win_cols_v > 0:
        span_u = u1 - u0
        margin_u = 0.35
        step_u = (span_u - 2 * margin_u) / win_cols_v
        w_u = step_u * 0.45
        for s in range(stories):
            wz0 = 0.42 + s * ((height - 0.72) / stories)
            wz1 = wz0 + ((height - 0.72) / stories) * 0.54
            for c in range(win_cols_v):
                wu0 = u0 + margin_u + c * step_u + (step_u - w_u) * 0.5
                wu1 = wu0 + w_u
                is_lit = ("sw", s, c) in lit
                wfill = lit_color if is_lit else "#07080b"
                wop = "0.74" if is_lit else "0.94"
                els.append(poly(
                    [iso(wu0, v1 + 0.01, wz1), iso(wu1, v1 + 0.01, wz1), iso(wu1, v1 + 0.01, wz0), iso(wu0, v1 + 0.01, wz0)],
                    wfill, opacity=wop
                ))

    if pitched_ridge == "u":
        vm = (v0 + v1) * 0.5
        rh = height + 0.60
        els.append(poly([iso(u0, v0, height), iso(u1, v0, height), iso(u1, vm, rh), iso(u0, vm, rh)], "#040507"))
        els.append(poly([iso(u0, vm, rh), iso(u1, vm, rh), iso(u1, v1, height), iso(u0, v1, height)], "#07080b"))
        els.append(poly([iso(u1, v0, height), iso(u1, vm, rh), iso(u1, v1, height)], "#0b0c10"))
    elif pitched_ridge == "v":
        um = (u0 + u1) * 0.5
        rh = height + 0.60
        els.append(poly([iso(u0, v0, height), iso(um, v0, rh), iso(um, v1, rh), iso(u0, v1, height)], "#040507"))
        els.append(poly([iso(um, v0, rh), iso(u1, v0, height), iso(u1, v1, height), iso(um, v1, rh)], "#08090c"))
        els.append(poly([iso(u0, v1, height), iso(um, v1, rh), iso(u1, v1, height)], "#0b0c10"))

    return els


def build_tree(u: float, v: float, kind: str, shadow_du: float, shadow_dv: float) -> list[str]:
    els: list[str] = []
    bx, by = iso(u, v, 0.12)
    sx, sy = iso(u + shadow_du, v + shadow_dv, 0.12)
    perp_x, perp_y = -(sy - by), (sx - bx)
    norm = math.hypot(perp_x, perp_y) or 1.0
    px, py = perp_x / norm * 6.0, perp_y / norm * 6.0
    els.append(
        f'<polygon points="{bx - px:.2f},{by - py:.2f} {bx + px:.2f},{by + py:.2f} {sx:.2f},{sy:.2f}" '
        f'fill="#040507" fill-opacity="0.72"/>'
    )
    tx0, ty0 = iso(u, v, 0.12)
    tx1, ty1 = iso(u, v, 0.36)
    els.append(f'<line x1="{tx0}" y1="{ty0}" x2="{tx1}" y2="{ty1}" stroke="#1a1c22" stroke-width="2.8" stroke-linecap="round"/>')

    if kind == "sphere":
        cx, cy = iso(u, v, 0.53)
        els.append(f'<circle cx="{cx}" cy="{cy}" r="10.8" fill="url(#clay-sphere)"/>')
    else:
        apex = iso(u, v, 0.88)
        left = iso(u - 0.13, v + 0.13, 0.28)
        mid = iso(u + 0.15, v + 0.15, 0.28)
        right = iso(u + 0.13, v - 0.13, 0.28)
        els.append(poly([apex, left, mid], "url(#clay-cone-lit)"))
        els.append(poly([apex, mid, right], "#6a6b70"))
    return els


def build_bench(u: float, v: float, axis: str) -> list[str]:
    if axis == "u":
        return iso_box(u - 0.26, u + 0.26, v - 0.09, v + 0.09, 0.12, 0.23, "#dedcd4", "#8e8d87", "#6b6a65")
    return iso_box(u - 0.09, u + 0.09, v - 0.26, v + 0.26, 0.12, 0.23, "#dedcd4", "#8e8d87", "#6b6a65")


def build_kiosk(u: float, v: float, facing: str) -> list[str]:
    """Warm-gold architectural edge kiosk / storefront pod."""
    els: list[str] = []
    if facing == "se":
        lx, ly = iso(u, v + 0.25, 0.12)
        els.append(f'<ellipse cx="{lx}" cy="{ly}" rx="46" ry="24" fill="url(#shelter-glow)"/>')
        els.extend(iso_box(u - 0.48, u + 0.48, v - 0.20, v + 0.16, 0.12, 0.64, "#d8c284", "#cab272", "#a48e58"))
        els.extend(iso_box(u - 0.54, u + 0.54, v - 0.24, v + 0.24, 0.64, 0.72, "#22252d", "#14161b", "#0f1115"))
    else:
        lx, ly = iso(u - 0.25, v, 0.12)
        els.append(f'<ellipse cx="{lx}" cy="{ly}" rx="46" ry="24" fill="url(#shelter-glow)"/>')
        els.extend(iso_box(u - 0.20, u + 0.16, v - 0.48, v + 0.48, 0.12, 0.64, "#d8c284", "#b49e64", "#cab272"))
        els.extend(iso_box(u - 0.24, u + 0.24, v - 0.54, v + 0.54, 0.64, 0.72, "#22252d", "#14161b", "#0f1115"))
    return els


def build_traffic_signal(u: float, v: float, phase: str) -> list[str]:
    els: list[str] = []
    bx, by = iso(u, v, 0.12)
    tx, ty = iso(u, v, 0.92)
    els.append(f'<line x1="{bx}" y1="{by}" x2="{tx}" y2="{ty}" stroke="#16181e" stroke-width="2.3" stroke-linecap="round"/>')
    els.append(f'<rect x="{tx - 3.2}" y="{ty - 12}" width="6.4" height="13" rx="2" fill="#0b0c10" stroke="#242730" stroke-width="0.6"/>')

    if phase == "nwse":
        red_vals, red_times = "0.18;0.18;1;1;0.18", "0;0.51;0.52;0.99;1"
        grn_vals, grn_times = "1;1;0.18;0.18;1", "0;0.47;0.48;0.99;1"
    else:
        red_vals, red_times = "1;1;0.18;0.18;1", "0;0.51;0.52;0.98;1"
        grn_vals, grn_times = "0.18;0.18;1;1;0.18", "0;0.51;0.52;0.96;1"

    els.append(
        f'<circle cx="{tx}" cy="{ty - 8.5}" r="2.2" fill="#e03c28" filter="url(#led-glow)">'
        f'<animate attributeName="opacity" values="{red_vals}" keyTimes="{red_times}" calcMode="discrete" dur="12s" repeatCount="indefinite"/>'
        f'</circle>'
    )
    els.append(
        f'<circle cx="{tx}" cy="{ty - 3.2}" r="2.2" fill="#35c459" filter="url(#led-glow)">'
        f'<animate attributeName="opacity" values="{grn_vals}" keyTimes="{grn_times}" calcMode="discrete" dur="12s" repeatCount="indefinite"/>'
        f'</circle>'
    )
    return els


def build_vehicle(kind: str, direction: str, u_center: float, v_center: float) -> list[str]:
    """Isometric deploy shuttles & agent transit pods routing between Sahil's systems."""
    els: list[str] = []
    if kind in ("shuttle", "pod"):
        top_c, se_c, sw_c = "url(#clay-top)", "url(#clay-se)", "url(#clay-sw)"
        cab_top, cab_se, cab_sw = "url(#clay-top)", "#b0aea6", "#878680"
    else:
        top_c, se_c, sw_c = "#2c2f38", "#1e2027", "#15171c"
        cab_top, cab_se, cab_sw = "#242730", "#191b21", "#111318"

    if direction in ("+u", "-u"):
        sgn = 1.0 if direction == "+u" else -1.0
        half_len = 0.44 if kind == "shuttle" else (0.37 if kind == "pod" else 0.30)
        half_w = 0.21 if kind in ("shuttle", "pod") else 0.18
        u0, u1 = u_center - half_len, u_center + half_len
        v0, v1 = v_center - half_w, v_center + half_w

        uf = u1 if sgn > 0 else u0
        ub = u0 if sgn > 0 else u1
        beam_tip_u = uf + sgn * 2.05
        beam_pts = [
            iso(uf, v0 + 0.03, 0.03),
            iso(uf, v1 - 0.03, 0.03),
            iso(beam_tip_u, v1 + 0.38, 0.02),
            iso(beam_tip_u, v0 - 0.38, 0.02),
        ]
        els.append(poly(beam_pts, f"url(#beam_{'pu' if sgn > 0 else 'mu'})"))
        sh_pts = [iso(u0 - 0.04, v0 - 0.04, 0.01), iso(u1 + 0.04, v0 - 0.04, 0.01), iso(u1 + 0.04, v1 + 0.04, 0.01), iso(u0 - 0.04, v1 + 0.04, 0.01)]
        els.append(poly(sh_pts, "#040507", opacity="0.68"))

        if kind == "shuttle":
            if sgn > 0:
                els.extend(iso_box(u0, u1 - 0.22, v0, v1, 0.08, 0.56, top_c, se_c, sw_c))
                els.extend(iso_box(u1 - 0.22, u1, v0 + 0.01, v1 - 0.01, 0.06, 0.40, cab_top, cab_se, cab_sw))
                els.append(poly([iso(u1 + 0.005, v0 + 0.04, 0.36), iso(u1 + 0.005, v1 - 0.04, 0.36), iso(u1 + 0.005, v1 - 0.04, 0.24), iso(u1 + 0.005, v0 + 0.04, 0.24)], "#161920"))
            else:
                els.extend(iso_box(u0, u0 + 0.22, v0 + 0.01, v1 - 0.01, 0.06, 0.40, cab_top, cab_se, cab_sw))
                els.extend(iso_box(u0 + 0.22, u1, v0, v1, 0.08, 0.56, top_c, se_c, sw_c))
        elif kind == "pod":
            els.extend(iso_box(u0, u1, v0, v1, 0.06, 0.42, top_c, se_c, sw_c))
            # Warm gold roof telemetry stripe
            els.append(poly([iso(u0 + 0.14, v0 + 0.06, 0.425), iso(u1 - 0.14, v0 + 0.06, 0.425), iso(u1 - 0.14, v1 - 0.06, 0.425), iso(u0 + 0.14, v1 - 0.06, 0.425)], "#e8d38a", opacity="0.85"))
            if sgn > 0:
                els.append(poly([iso(u1 + 0.005, v0 + 0.04, 0.37), iso(u1 + 0.005, v1 - 0.04, 0.37), iso(u1 + 0.005, v1 - 0.04, 0.24), iso(u1 + 0.005, v0 + 0.04, 0.24)], "#161920"))
        else:
            els.extend(iso_box(u0, u1, v0, v1, 0.05, 0.24, top_c, se_c, sw_c))
            els.extend(iso_box(u0 + 0.08, u1 - 0.09, v0 + 0.02, v1 - 0.02, 0.24, 0.34, cab_top, cab_se, cab_sw))

        for tv in (v0 + 0.05, v1 - 0.05):
            if sgn > 0:
                hx, hy = iso(uf + 0.005, tv, 0.14)
                els.append(f'<circle cx="{hx}" cy="{hy}" r="2.3" fill="#fff7d1" filter="url(#led-glow)"/>')
            else:
                rx, ry = iso(ub + 0.005, tv, 0.14)
                els.append(f'<circle cx="{rx}" cy="{ry}" r="2.1" fill="#e03c28" filter="url(#led-glow)"/>')

    else:
        sgn = 1.0 if direction == "+v" else -1.0
        half_len = 0.44 if kind == "shuttle" else (0.37 if kind == "pod" else 0.30)
        half_w = 0.21 if kind in ("shuttle", "pod") else 0.18
        u0, u1 = u_center - half_w, u_center + half_w
        v0, v1 = v_center - half_len, v_center + half_len

        vf = v1 if sgn > 0 else v0
        vb = v0 if sgn > 0 else v1
        beam_tip_v = vf + sgn * 2.05
        beam_pts = [
            iso(u0 + 0.03, vf, 0.03),
            iso(u1 - 0.03, vf, 0.03),
            iso(u1 + 0.38, beam_tip_v, 0.02),
            iso(u0 - 0.38, beam_tip_v, 0.02),
        ]
        els.append(poly(beam_pts, f"url(#beam_{'pv' if sgn > 0 else 'mv'})"))
        sh_pts = [iso(u0 - 0.04, v0 - 0.04, 0.01), iso(u1 + 0.04, v0 - 0.04, 0.01), iso(u1 + 0.04, v1 + 0.04, 0.01), iso(u0 - 0.04, v1 + 0.04, 0.01)]
        els.append(poly(sh_pts, "#040507", opacity="0.68"))

        if kind == "shuttle":
            if sgn > 0:
                els.extend(iso_box(u0, u1, v0, v1 - 0.22, 0.08, 0.56, top_c, se_c, sw_c))
                els.extend(iso_box(u0 + 0.01, u1 - 0.01, v1 - 0.22, v1, 0.06, 0.40, cab_top, cab_se, cab_sw))
                els.append(poly([iso(u0 + 0.04, v1 + 0.005, 0.36), iso(u1 - 0.04, v1 + 0.005, 0.36), iso(u1 - 0.04, v1 + 0.005, 0.24), iso(u0 + 0.04, v1 + 0.005, 0.24)], "#161920"))
            else:
                els.extend(iso_box(u0 + 0.01, u1 - 0.01, v0, v0 + 0.22, 0.06, 0.40, cab_top, cab_se, cab_sw))
                els.extend(iso_box(u0, u1, v0 + 0.22, v1, 0.08, 0.56, top_c, se_c, sw_c))
        elif kind == "pod":
            els.extend(iso_box(u0, u1, v0, v1, 0.06, 0.42, top_c, se_c, sw_c))
            els.append(poly([iso(u0 + 0.06, v0 + 0.14, 0.425), iso(u1 - 0.06, v0 + 0.14, 0.425), iso(u1 - 0.06, v1 - 0.14, 0.425), iso(u0 + 0.06, v1 - 0.14, 0.425)], "#e8d38a", opacity="0.85"))
            if sgn > 0:
                els.append(poly([iso(u0 + 0.04, v1 + 0.005, 0.37), iso(u1 - 0.04, v1 + 0.005, 0.37), iso(u1 - 0.04, v1 + 0.005, 0.24), iso(u0 + 0.04, v1 + 0.005, 0.24)], "#161920"))
        else:
            els.extend(iso_box(u0, u1, v0, v1, 0.05, 0.24, top_c, se_c, sw_c))
            els.extend(iso_box(u0 + 0.02, u1 - 0.02, v0 + 0.08, v1 - 0.09, 0.24, 0.34, cab_top, cab_se, cab_sw))

        for tu in (u0 + 0.05, u1 - 0.05):
            if sgn > 0:
                hx, hy = iso(tu, vf + 0.005, 0.14)
                els.append(f'<circle cx="{hx}" cy="{hy}" r="2.3" fill="#fff7d1" filter="url(#led-glow)"/>')
            else:
                rx, ry = iso(tu, vb + 0.005, 0.14)
                els.append(f'<circle cx="{rx}" cy="{ry}" r="2.1" fill="#e03c28" filter="url(#led-glow)"/>')

    return els


def anim_vehicle(
    kind: str, direction: str, u_base: float, v_base: float,
    du_vals: list[float], dv_vals: list[float], key_times: list[float], dur: str = "12s"
) -> str:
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


def build_district_svg() -> str:
    layers: list[str] = []

    # 1. Ground Asphalt + Center Edge Hub Circuit Diamond
    layers.append(poly([iso(-14, -14), iso(14, -14), iso(14, 14), iso(-14, 14)], "#0a0b0f"))
    layers.append(poly([iso(-14, -1.7), iso(14, -1.7), iso(14, 1.7), iso(-14, 1.7)], "#22252c"))
    layers.append(poly([iso(-1.7, -14), iso(1.7, -14), iso(1.7, 14), iso(-1.7, 14)], "#22252c"))

    # Subtle inlaid amber routing diamond at the heart of Sahil's Edge Hub
    hub_pts = [iso(-0.95, 0, 0.01), iso(0, -0.95, 0.01), iso(0.95, 0, 0.01), iso(0, 0.95, 0.01)]
    layers.append(f'<polygon points="{pts_str(hub_pts)}" fill="none" stroke="#e8d38a" stroke-opacity="0.22" stroke-width="1"/>')

    for s in range(-10, 11):
        if -2 <= s <= 1:
            continue
        layers.append(poly([iso(s + 0.15, -0.04, 0.01), iso(s + 0.68, -0.04, 0.01), iso(s + 0.68, 0.04, 0.01), iso(s + 0.15, 0.04, 0.01)], "#686b72", opacity="0.62"))
        layers.append(poly([iso(-0.04, s + 0.15, 0.01), iso(0.04, s + 0.15, 0.01), iso(0.04, s + 0.68, 0.01), iso(-0.04, s + 0.68, 0.01)], "#686b72", opacity="0.62"))

    for stripe in range(-4, 5):
        sv = stripe * 0.33
        layers.append(poly([iso(-2.55, sv - 0.09, 0.01), iso(-1.90, sv - 0.09, 0.01), iso(-1.90, sv + 0.09, 0.01), iso(-2.55, sv + 0.09, 0.01)], "#9e9d95", opacity="0.72"))
        layers.append(poly([iso(1.90, sv - 0.09, 0.01), iso(2.55, sv - 0.09, 0.01), iso(2.55, sv + 0.09, 0.01), iso(1.90, sv + 0.09, 0.01)], "#9e9d95", opacity="0.72"))
        layers.append(poly([iso(sv - 0.09, -2.55, 0.01), iso(sv + 0.09, -2.55, 0.01), iso(sv + 0.09, -1.90, 0.01), iso(sv - 0.09, -1.90, 0.01)], "#9e9d95", opacity="0.72"))
        layers.append(poly([iso(sv - 0.09, 1.90, 0.01), iso(sv + 0.09, 1.90, 0.01), iso(sv + 0.09, 2.55, 0.01), iso(sv - 0.09, 2.55, 0.01)], "#9e9d95", opacity="0.72"))

    # 2. Sidewalks
    for su0, su1, sv0, sv1 in [(-14, -1.7, -14, -1.7), (-14, -1.7, 1.7, 14), (1.7, 14, -14, -1.7), (1.7, 14, 1.7, 14)]:
        layers.extend(iso_box(su0, su1, sv0, sv1, 0.0, 0.12, "#464952", "#292c34", "#20232a"))

    # 3. Light Pools
    lamps_back = [
        (-4.0, -1.9, 0.0, 0.55, -0.85, -0.55),
        (-6.9, -1.9, 0.0, 0.55, -0.85, -0.55),
        (-1.9, -4.0, 0.55, 0.0, -0.55, -0.85),
        (-1.9, -6.9, 0.55, 0.0, -0.55, -0.85),
        (3.4, -1.9, 0.0, 0.55, 0.60, -0.85),
        (6.4, -1.9, 0.0, 0.55, 0.60, -0.85),
        (-1.9, 3.4, 0.55, 0.0, -0.85, 0.60),
        (-1.9, 6.4, 0.55, 0.0, -0.85, 0.60),
    ]
    for lu, lv, adu, adv, _, _ in lamps_back:
        px, py = iso(lu + adu * 1.35, lv + adv * 1.35, 0.04)
        layers.append(f'<ellipse cx="{px}" cy="{py}" rx="94" ry="47" fill="url(#lamp-pool)"/>')

    ix, iy = iso(0, 0, 0.04)
    layers.append(f'<ellipse cx="{ix}" cy="{iy}" rx="120" ry="62" fill="url(#center-haze)"/>')

    # 4. Curated District Landmarks
    # North Block: TAMYIZ HQ (warm gold lit windows)
    lit_tamyiz = {("se", 0, 1), ("se", 1, 2), ("se", 0, 4), ("sw", 0, 2), ("sw", 1, 1), ("sw", 0, 4)}
    layers.extend(build_building(-10.5, -2.95, -10.5, -2.95, 3.35, "url(#wall-se)", "url(#wall-sw)", "#050507", win_cols_u=6, win_cols_v=6, stories=3, lit_windows=lit_tamyiz, lit_color="#e8d38a"))

    # West Block: ETERNAL CLINIC (soft emerald-lit ground reception + glowing medical cross)
    lit_clinic = {("se", 0, 1), ("se", 0, 2), ("se", 0, 3), ("se", 1, 1)}
    layers.extend(build_building(-10.5, -2.95, 2.95, 10.5, 2.95, "url(#wall-se)", "#15171d", "#050507", win_cols_u=6, win_cols_v=0, stories=3, lit_windows=lit_clinic, lit_color="#8fd9a8", pitched_ridge="u"))
    # Glowing emerald medical cross (+) mounted on Eternal Clinic facade
    cx_m, cy_m = iso(-2.92, 4.15, 2.08)
    layers.append(f'<rect x="{cx_m - 2}" y="{cy_m - 7}" width="4" height="14" rx="1" fill="#35c459" filter="url(#led-glow)"/>')
    layers.append(f'<rect x="{cx_m - 7}" y="{cy_m - 2}" width="14" height="4" rx="1" fill="#35c459" filter="url(#led-glow)"/>')

    # East Block: KHALA AI · ADK (warm amber server-rack window slits + pulsing rooftop AI beacon)
    lit_khala = {("sw", 0, 1), ("sw", 1, 1), ("sw", 2, 1), ("sw", 0, 3), ("sw", 1, 3), ("sw", 1, 4)}
    layers.extend(build_building(2.95, 10.5, -10.5, -2.95, 3.05, "#191b22", "url(#wall-sw)", "#050507", win_cols_u=0, win_cols_v=6, stories=3, lit_windows=lit_khala, lit_color="#e8d38a", pitched_ridge="v"))
    # Pulsing rooftop AI beacon on East block (visible cleanly beside KHALA AI pill)
    ax_b, ay_b = iso(3.35, -3.35, 3.45)
    layers.append(f'<line x1="{ax_b}" y1="{ay_b + 14}" x2="{ax_b}" y2="{ay_b}" stroke="#353844" stroke-width="2"/>')
    layers.append(f'<circle cx="{ax_b}" cy="{ay_b}" r="3.4" fill="#e8d38a" filter="url(#led-glow)"><animate attributeName="opacity" values="0.3;1;0.3" dur="2.0s" repeatCount="indefinite"/></circle>')

    # 5. Glowing Storefront & Edge Kiosks
    layers.extend(build_kiosk(-4.75, -2.28, "se"))
    layers.extend(build_kiosk(-2.28, -4.75, "sw"))

    # 6. Clay Trees, Benches & Lamp Posts
    trees = [
        (-3.4, -2.2, "sphere", -0.80, -0.50),
        (-2.9, -2.35, "cone", -0.80, -0.50),
        (-2.2, -3.4, "sphere", -0.50, -0.80),
        (-2.35, -2.9, "cone", -0.50, -0.80),
        (2.4, -2.2, "cone", 0.60, -0.75),
        (2.8, -2.3, "sphere", 0.60, -0.75),
        (4.5, -2.2, "sphere", 0.60, -0.75),
        (-2.2, 2.45, "sphere", -0.75, 0.60),
        (-2.35, 3.85, "cone", -0.75, 0.60),
    ]
    for tu, tv, tk, sdu, sdv in trees:
        layers.extend(build_tree(tu, tv, tk, sdu, sdv))

    layers.extend(build_bench(-3.8, -2.38, "u"))
    layers.extend(build_bench(4.1, -2.38, "u"))
    layers.extend(build_bench(-2.38, 4.2, "v"))

    for lu, lv, adu, adv, sdu, sdv in lamps_back:
        bx, by = iso(lu, lv, 0.12)
        sx, sy = iso(lu + sdu, lv + sdv, 0.12)
        tx, ty = iso(lu, lv, 1.32)
        ax, ay = iso(lu + adu, lv + adv, 1.32)
        layers.append(f'<line x1="{bx}" y1="{by}" x2="{sx}" y2="{sy}" stroke="#040507" stroke-opacity="0.58" stroke-width="2.5"/>')
        layers.append(f'<polyline points="{bx},{by} {tx},{ty} {ax},{ay}" fill="none" stroke="#1b1d24" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')
        layers.append(f'<circle cx="{ax}" cy="{ay + 1.5}" r="5.5" fill="#fff5cc" fill-opacity="0.40" filter="url(#led-glow)"/>')
        layers.append(f'<ellipse cx="{ax}" cy="{ay + 1.5}" rx="3.2" ry="1.8" fill="#fff9e2"/>')

    layers.extend(build_traffic_signal(-1.90, -1.90, "nwse"))
    layers.extend(build_traffic_signal(1.90, -1.90, "nesw"))

    # 7. Synchronized 12s Deploy Shuttles & Agent Pods routing between Sahil's corner systems
    layers.append(anim_vehicle("pod", "+u", 0.0, 0.82, [-13.0, -3.5, 0.5, 13.0, 13.0], [0.0]*5, [0.0, 0.14, 0.27, 0.52, 1.0]))
    layers.append(anim_vehicle("pod", "+u", 0.0, 0.82, [-2.75, 2.0, 13.0, 13.0, -13.0, -2.75, -2.75], [0.0]*7, [0.0, 0.16, 0.42, 0.56, 0.57, 0.88, 1.0]))
    layers.append(anim_vehicle("car", "-u", 0.0, -0.82, [13.0, 13.0, 1.0, -13.0, -13.0], [0.0]*5, [0.0, 0.08, 0.28, 0.52, 1.0]))
    layers.append(anim_vehicle("pod", "+v", -0.82, 0.0, [0.0]*6, [-13.0, -2.75, -2.75, 1.5, 13.0, 13.0], [0.0, 0.24, 0.52, 0.72, 0.96, 1.0]))
    layers.append(anim_vehicle("shuttle", "+v", -0.82, 0.0, [0.0]*6, [-14.5, -5.0, -5.0, 0.0, 13.0, 13.0], [0.0, 0.28, 0.54, 0.78, 0.99, 1.0]))
    layers.append(anim_vehicle("pod", "-v", 0.82, 0.0, [0.0]*5, [13.0, 13.0, 0.0, -13.0, -13.0], [0.0, 0.48, 0.72, 0.96, 1.0]))

    layers.extend(build_traffic_signal(-1.90, 1.90, "nesw"))
    layers.extend(build_traffic_signal(1.90, 1.90, "nwse"))

    # 8. Compact South Foreground Roof
    layers.extend(build_building(3.25, 12.0, 3.25, 12.0, 1.15, "#07080b", "#07080b", "#050507"))

    # 9. Architectural Landmark Badges (cleanly nestled over dark corner roofs)
    landmarks = """
  <g>
    <rect x="434" y="13" width="92" height="20" rx="10" fill="#090b10" fill-opacity="0.88" stroke="#e8d38a" stroke-opacity="0.45" stroke-width="0.8"/>
    <text x="480" y="26.5" text-anchor="middle" class="lm-gold">TAMYIZ HQ</text>

    <rect x="24" y="42" width="124" height="20" rx="10" fill="#090b10" fill-opacity="0.88" stroke="#35c459" stroke-opacity="0.45" stroke-width="0.8"/>
    <text x="86" y="55.5" text-anchor="middle" class="lm-green">ETERNAL CLINIC</text>

    <rect x="814" y="28" width="126" height="20" rx="10" fill="#090b10" fill-opacity="0.88" stroke="#e8d38a" stroke-opacity="0.45" stroke-width="0.8"/>
    <text x="877" y="41.5" text-anchor="middle" class="lm-gold">KHALA AI · ADK</text>
  </g>"""

    vignette = '<rect width="960" height="405" fill="url(#vignette)" pointer-events="none"/><rect x="0" y="305" width="960" height="100" fill="url(#bottom-fade)" pointer-events="none"/>'
    title_block = """
  <g>
    <text x="480" y="360" text-anchor="middle" class="nd-title">SAHIL NASEER</text>
    <text x="480" y="381" text-anchor="middle" class="nd-sub">AI &amp; FULL-STACK ENGINEER  ·  CO-FOUNDER @ TAMYIZ  ·  SOPORE, J&amp;K</text>
  </g>"""

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="960" height="405" viewBox="0 0 960 405" role="img" aria-label="Sahil Naseer Night Shift District — TAMYIZ, Eternal Clinic, Khala AI">
  <style>
    .nd-title {{ font-family: {SANS}; font-size: 21px; font-weight: 800; fill: #eeece4; letter-spacing: 3.6px; }}
    .nd-sub {{ font-family: {MONO}; font-size: 10.5px; font-weight: 500; fill: #d8c284; letter-spacing: 2.0px; }}
    .lm-gold {{ font-family: {MONO}; font-size: 9.5px; font-weight: 700; fill: #e8d38a; letter-spacing: 1.4px; }}
    .lm-green {{ font-family: {MONO}; font-size: 9.5px; font-weight: 700; fill: #7ae595; letter-spacing: 1.3px; }}
  </style>
  <defs>
    <linearGradient id="wall-se" x1="0%" y1="100%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#31353f"/>
      <stop offset="55%" stop-color="#1d2027"/>
      <stop offset="100%" stop-color="#0d0e13"/>
    </linearGradient>
    <linearGradient id="wall-sw" x1="0%" y1="100%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#282b34"/>
      <stop offset="55%" stop-color="#181a21"/>
      <stop offset="100%" stop-color="#0b0c10"/>
    </linearGradient>
    <linearGradient id="clay-top" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#efede5"/>
      <stop offset="100%" stop-color="#d2d0c7"/>
    </linearGradient>
    <linearGradient id="clay-se" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#c9c7bf"/>
      <stop offset="100%" stop-color="#9e9d96"/>
    </linearGradient>
    <linearGradient id="clay-sw" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#a2a19a"/>
      <stop offset="100%" stop-color="#767671"/>
    </linearGradient>
    <linearGradient id="clay-cone-lit" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#eae8e0"/>
      <stop offset="100%" stop-color="#a8a7a0"/>
    </linearGradient>
    <radialGradient id="lamp-pool" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fff4c2" stop-opacity="0.46"/>
      <stop offset="45%" stop-color="#e8d38a" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#e8d38a" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="center-haze" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#e8d38a" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#e8d38a" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="shelter-glow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#f2dc98" stop-opacity="0.44"/>
      <stop offset="65%" stop-color="#c8b070" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#c8b070" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="clay-sphere" cx="38%" cy="30%" r="65%">
      <stop offset="0%" stop-color="#eceae2"/>
      <stop offset="58%" stop-color="#a8a7a0"/>
      <stop offset="100%" stop-color="#4c4e55"/>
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
    <radialGradient id="vignette" cx="50%" cy="46%" r="68%">
      <stop offset="58%" stop-color="#040507" stop-opacity="0"/>
      <stop offset="100%" stop-color="#040507" stop-opacity="0.68"/>
    </radialGradient>
    <linearGradient id="bottom-fade" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#050507" stop-opacity="0"/>
      <stop offset="55%" stop-color="#050507" stop-opacity="0.80"/>
      <stop offset="100%" stop-color="#050507" stop-opacity="0.96"/>
    </linearGradient>
    <filter id="led-glow" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="1.6" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <clipPath id="scene-clip">
      <rect x="0.5" y="0.5" width="959" height="404" rx="14"/>
    </clipPath>
  </defs>

  <g clip-path="url(#scene-clip)">
    <rect width="960" height="405" fill="#060709"/>
{chr(10).join("    " + ln for ln in layers)}
    {vignette}
{landmarks}
{title_block}
  </g>
  <rect x="0.5" y="0.5" width="959" height="404" rx="14" fill="none" stroke="#1f242d" stroke-width="1"/>
</svg>
"""


def build_telemetry_svg() -> str:
    """Two-panel telemetry: 30-day nocturnal skyline + fiber deploy pulse (left) & 4-axis Activity Overview radar (right)."""
    days = [
        ("Oct 31", 4), ("Nov 01", 0), ("Nov 02", 30), ("Nov 03", 22), ("Nov 04", 4),
        ("Nov 05", 0), ("Nov 06", 0), ("Nov 07", 1), ("Nov 08", 14), ("Nov 09", 2),
        ("Nov 10", 0), ("Nov 11", 8), ("Nov 12", 2), ("Nov 13", 0), ("Nov 14", 33),
        ("Nov 15", 0), ("Nov 16", 26), ("Nov 17", 0), ("Nov 18", 4), ("Nov 19", 6),
        ("Nov 20", 8), ("Nov 21", 0), ("Nov 22", 0), ("Nov 23", 24), ("Nov 24", 0),
        ("Nov 25", 9), ("Nov 26", 15), ("Nov 27", 27), ("Nov 28", 0), ("Nov 29", 50),
    ]
    els: list[str] = []
    road_y = 142.0
    x_start = 24.0
    x_end = 632.0
    slot_w = (x_end - x_start) / len(days)

    bg_heights = [28, 42, 34, 52, 26, 38, 46, 30, 40, 24, 48, 34, 28, 44, 54, 32, 46, 26, 36, 42, 30, 48, 26, 44, 32, 38, 50, 34, 28, 46]
    for i, bh in enumerate(bg_heights):
        bx = x_start + i * slot_w - 1.5
        bw = slot_w + 3.0
        els.append(f'<rect x="{bx:.1f}" y="{road_y - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="#0d0f14"/>')

    for i, (label, cnt) in enumerate(days):
        bx = x_start + i * slot_w + 1.8
        bw = slot_w - 3.6
        bh = 8.0 if cnt == 0 else (16.0 + (cnt / 50.0) * 68.0)
        by = road_y - bh
        b_fill = "#13161d" if cnt == 0 else "#1a1d25"
        top_edge = "#252934" if cnt == 0 else "#363b47"
        els.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="1.2" fill="{b_fill}"/>')
        els.append(f'<line x1="{bx:.1f}" y1="{by:.1f}" x2="{bx + bw:.1f}" y2="{by:.1f}" stroke="{top_edge}" stroke-width="1"/>')

        if cnt > 0:
            rows = max(1, int((bh - 8) // 8))
            for r in range(rows):
                for c in range(2):
                    wx = bx + 3.8 + c * (bw * 0.44)
                    wy = by + 5.0 + r * 8.0
                    if wy + 4 < road_y - 2:
                        lit = (i + r + c) % 2 == 0 or cnt >= 24
                        w_col = "#e8d38a" if lit else "#0a0b0f"
                        w_op = "0.85" if lit else "0.9"
                        els.append(f'<rect x="{wx:.1f}" y="{wy:.1f}" width="3.8" height="3.6" rx="0.5" fill="{w_col}" fill-opacity="{w_op}"/>')

        if cnt == 50:
            cx = bx + bw / 2.0
            els.append(f'<circle cx="{cx:.1f}" cy="{by - 6:.1f}" r="3.2" fill="#e8d38a"><animate attributeName="opacity" values="0.35;1;0.35" dur="2.2s" repeatCount="indefinite"/></circle>')
            els.append(f'<text x="{cx:.1f}" y="{by - 14:.1f}" text-anchor="middle" class="sky-peak">50</text>')

    # Edge-deploy fiber conduit below the 30-day skyline
    conduit_y = 156.0
    els.append(f'<line x1="24" y1="{road_y}" x2="632" y2="{road_y}" stroke="#252832" stroke-width="1"/>')
    els.append(f'<line x1="24" y1="{conduit_y}" x2="632" y2="{conduit_y}" stroke="#1f242e" stroke-width="1.5"/>')
    for nx in (80, 210, 340, 470, 600):
        els.append(f'<circle cx="{nx}" cy="{conduit_y}" r="2.2" fill="#353b4a"/>')

    fiber_pulse = f"""
    <g>
      <animateTransform attributeName="transform" type="translate" from="-80 0" to="680 0" dur="4.5s" repeatCount="indefinite"/>
      <rect x="0" y="{conduit_y - 1.5}" width="72" height="3" rx="1.5" fill="url(#fiber-grad)"/>
      <circle cx="70" cy="{conduit_y}" r="3.2" fill="#fff4c2" filter="url(#t-glow)"/>
    </g>"""

    # Right Panel: 4-Axis Activity Overview Radar (inspired by Wey Gu screenshot, tailored to Sahil's live GraphQL ratios)
    # 340 Commits (91%), 32 PRs (9%), 0 Issues (0%), 0 Code review (0%)
    rcx, rcy = 808.0, 97.0
    arm = 36.0
    # Vertices: Top (Code review 0%), Right (Issues 0%), Bottom (PRs 9% -> visual min 9px), Left (Commits 91% -> 32.8px)
    p_top = (rcx, rcy - 2.0)
    p_right = (rcx + 2.0, rcy)
    p_bot = (rcx, rcy + max(8.0, arm * 0.25))
    p_left = (rcx - arm * 0.91, rcy)
    radar_poly = pts_str([p_top, p_right, p_bot, p_left])

    radar_svg = f"""
  <g>
    <line x1="656" y1="18" x2="656" y2="157" stroke="#1f242d" stroke-width="1"/>
    <text x="{rcx}" y="25" text-anchor="middle" class="sky-eyebrow">ACTIVITY OVERVIEW</text>

    <!-- 4-axis green/gold radar crosshair -->
    <line x1="{rcx}" y1="{rcy - arm}" x2="{rcx}" y2="{rcy + arm}" stroke="#35c459" stroke-opacity="0.72" stroke-width="2" stroke-linecap="round"/>
    <line x1="{rcx - arm}" y1="{rcy}" x2="{rcx + arm}" y2="{rcy}" stroke="#35c459" stroke-opacity="0.72" stroke-width="2" stroke-linecap="round"/>

    <!-- Filled activity polygon -->
    <polygon points="{radar_poly}" fill="#35c459" fill-opacity="0.28" stroke="#35c459" stroke-width="1.5" stroke-linejoin="round"/>

    <!-- Vertex markers -->
    <circle cx="{p_top[0]}" cy="{p_top[1]}" r="3" fill="#090b10" stroke="#35c459" stroke-width="1.8"/>
    <circle cx="{p_right[0]}" cy="{p_right[1]}" r="3" fill="#090b10" stroke="#35c459" stroke-width="1.8"/>
    <circle cx="{p_bot[0]}" cy="{p_bot[1]}" r="3.4" fill="#090b10" stroke="#35c459" stroke-width="2"/>
    <circle cx="{p_left[0]:.2f}" cy="{p_left[1]}" r="6" fill="#35c459" fill-opacity="0.35">
      <animate attributeName="r" values="4.5;8.5;4.5" dur="2.6s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.5;0.1;0.5" dur="2.6s" repeatCount="indefinite"/>
    </circle>
    <circle cx="{p_left[0]:.2f}" cy="{p_left[1]}" r="3.8" fill="#ffffff" stroke="#35c459" stroke-width="2"/>

    <!-- Axis labels & exact percentages -->
    <text x="{rcx}" y="44" text-anchor="middle" class="ax-pct">0%</text>
    <text x="{rcx}" y="56" text-anchor="middle" class="ax-lbl">Code review</text>

    <text x="{rcx + arm + 10}" y="{rcy - 3}" text-anchor="start" class="ax-pct">0%</text>
    <text x="{rcx + arm + 10}" y="{rcy + 10}" text-anchor="start" class="ax-lbl">Issues</text>

    <text x="{rcx}" y="{rcy + arm + 14}" text-anchor="middle" class="ax-pct">9%</text>
    <text x="{rcx}" y="{rcy + arm + 26}" text-anchor="middle" class="ax-lbl">Pull requests</text>

    <text x="{rcx - arm - 10}" y="{rcy - 3}" text-anchor="end" class="ax-pct">91%</text>
    <text x="{rcx - arm - 10}" y="{rcy + 10}" text-anchor="end" class="ax-lbl">Commits</text>
  </g>"""

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="960" height="175" viewBox="0 0 960 175" role="img" aria-label="Sahil Naseer 30-Day Activity Skyline and Activity Overview Radar">
  <defs>
    <linearGradient id="fiber-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#e8d38a" stop-opacity="0"/>
      <stop offset="70%" stop-color="#e8d38a" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="#fff4c2" stop-opacity="1"/>
    </linearGradient>
    <filter id="t-glow" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="1.8" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <clipPath id="tel-clip">
      <rect x="0.5" y="0.5" width="959" height="174" rx="14"/>
    </clipPath>
    <clipPath id="left-clip">
      <rect x="20" y="34" width="618" height="136"/>
    </clipPath>
  </defs>
  <style>
    .sky-eyebrow {{ font-family: {MONO}; font-size: 10.5px; font-weight: 700; fill: #e8d38a; letter-spacing: 1.6px; }}
    .sky-stat {{ font-family: {MONO}; font-size: 10.5px; fill: #8c8e94; }}
    .sky-peak {{ font-family: {MONO}; font-size: 10px; font-weight: 700; fill: #e8d38a; }}
    .ax-pct {{ font-family: {MONO}; font-size: 11px; font-weight: 700; fill: #eeece4; }}
    .ax-lbl {{ font-family: {SANS}; font-size: 11px; fill: #8c8e94; }}
  </style>
  <g clip-path="url(#tel-clip)">
    <rect width="960" height="175" fill="#090b10"/>
    <text x="24" y="25" class="sky-eyebrow">NIGHT SHIFT  ·  LAST 30 DAYS</text>
    <text x="632" y="25" text-anchor="end" class="sky-stat">289 contributions  ·  peak 50</text>
    <g clip-path="url(#left-clip)">
{chr(10).join("      " + e for e in els)}
{fiber_pulse}
    </g>
{radar_svg}
  </g>
  <rect x="0.5" y="0.5" width="959" height="174" rx="14" fill="none" stroke="#1f242d" stroke-width="1"/>
</svg>
"""


def main() -> None:
    (OUT_DIR / "sahil-district.svg").write_text(build_district_svg(), encoding="utf-8")
    (OUT_DIR / "sahil-telemetry.svg").write_text(build_telemetry_svg(), encoding="utf-8")
    print("Generated assets/sahil-district.svg and assets/sahil-telemetry.svg")


if __name__ == "__main__":
    main()
