"""Reads content/scene/props.json (the props placement manifest, SPEC §13/§21)."""
import json
import math
import os
from props_lib import W

_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "content", "scene", "props.json")
with open(_PATH) as f:
    MANIFEST = json.load(f)
PROPS = MANIFEST["props"]
ANCHORS = MANIFEST["anchors"]


def pos(name):
    """Blender-space location of a manifest entry."""
    return W(*PROPS[name]["pos"])


def yaw(name):
    """Blender rotation_euler (glTF yaw about +Y == Blender yaw about +Z)."""
    return (0.0, 0.0, math.radians(PROPS[name].get("yaw", 0.0)))


def params(name):
    return PROPS[name].get("params", {})


def place(root, name):
    root.location = pos(name)
    root.rotation_euler = yaw(name)
    return root
