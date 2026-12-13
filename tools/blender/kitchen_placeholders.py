"""Placeholder §18 nodes/sockets (environment lead). Applied by kitchen_build after scene(), ONLY for names the unit
generators (gen_fridge / gen_sink) don't already provide, so downstream tracks can wire against the contract now.
When a unit ships its real node/socket, the placeholder silently disappears (§21: graceful, data-driven)."""
import math

import bpy

import kitchen_lib as K
from kitchen_lib import box, lathe


def _have_group(g):
    return any(o.get("lm_group") == g for o in K.PARTS)


def _have_socket(n):
    return bpy.data.objects.get(n) is not None


def _regroup(names, group, pivot):
    hit = False
    for o in K.PARTS:
        if o.name in names or any(o.name.startswith(n + ".") for n in names):
            o["lm_group"] = group
            hit = True
    if hit:
        for o in K.PARTS:
            if o["lm_group"] == group:
                o["pivot"] = pivot
                break
    return hit


def sock(name, pos, **kw):
    if not _have_socket(name):
        K.socket(name, pos, **kw)


def apply(L):
    fr = L["fridge"]
    x0, x1, h, zf = fr["x0"], fr["x1"], fr["height"], fr["front_z"]
    xm = (x0 + x1) / 2
    ym = 0.74
    if not _have_group("node:fridge_door_l"):
        _regroup(["fridge_door_l", "fridge_handle_-1"], "node:fridge_door_l", (x0 + 0.003, ym, zf))
    if not _have_group("node:fridge_door_r"):
        _regroup(["fridge_door_r", "fridge_handle_1"], "node:fridge_door_r", (x1 - 0.003, ym, zf))
    sock("socket_fridge_handle_low_l", (xm - 0.045, 0.97, zf + 0.055), note="placeholder: low grab point, left door")
    sock("socket_fridge_handle_low_r", (xm + 0.045, 0.97, zf + 0.055), note="placeholder: low grab point, right door")
    for i, y in enumerate((1.05, 1.30, 1.55)):
        sock(f"socket_fridge_shelf_{i}", (xm, y, zf - 0.36), note="placeholder: interior shelf top")
    sock("socket_egg_carton", (xm - 0.18, 1.05, zf - 0.30), note="placeholder: egg carton on the lowest shelf")
    sock("light_fridge", (xm, h - 0.08, zf - 0.40), note="placeholder: fridge interior light (off until a door opens)")

    f = L["faucet"]
    fx, fz, cy0 = f["x"], f["z"], L["counter"]["y"]
    if not _have_group("node:faucet_lever"):
        _regroup(["faucet_valve", "faucet_lever"], "node:faucet_lever", (fx + 0.014, cy0 + 0.16, fz))
    R = 0.13
    sock("socket_tap_stream", (fx, cy0 + 0.30 - 0.0725, fz + 2 * R), tilt=-math.pi / 2, note="placeholder: aerator tip, +Z down the stream")
    sock("socket_faucet_lever_tip", (fx + 0.10, cy0 + 0.215, fz + 0.025), note="placeholder: where rats push the lever")
    s = L["sink"]
    cx, cz = (s["x0"] + s["x1"]) / 2, (s["z0"] + s["z1"]) / 2
    yb = cy0 - L["counter"]["thickness"] - s["depth"] + 0.0015
    sock("socket_sink_basin", (cx, yb, cz), note="placeholder: bowl floor centre")
    sock("socket_drain", (cx, yb, cz + 0.06), note="placeholder: drain")

    if not _have_group("node:compost_bin"):
        bx, bz = -2.3, -0.3
        lathe("compost_bin_body", [(0.0, 0.004), (0.125, 0.004), (0.13, 0.02), (0.135, 0.40), (0.138, 0.41), (0.0, 0.41)],
              "steel_brushed", "node:compost_bin", segs=48, cx=bx, cz=bz)
        K.PARTS[-1]["pivot"] = (bx, 0.0, bz)
        lathe("compost_bin_lid", [(0.0, 0.428), (0.12, 0.425), (0.139, 0.415), (0.14, 0.405), (0.0, 0.405)],
              "steel_brushed", "node:compost_bin_lid", segs=48, cx=bx, cz=bz)
        K.PARTS[-1]["pivot"] = (bx, 0.41, bz - 0.14)
        box("compost_bin_pedal", bx - 0.04, bx + 0.04, 0.0, 0.02, bz + 0.12, bz + 0.17, "steel_dark" if "steel_dark" in K.MATS else "rubber",
            "node:compost_bin", bevel=0.003)
    sock("socket_bin", (-2.3, 0.43, -0.3), note="placeholder: compost bin opening (lid hinges at the back, local +X)")
