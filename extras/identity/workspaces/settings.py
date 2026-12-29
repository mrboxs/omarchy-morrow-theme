"""Swap the Shibumi V1 presentation in place without replacing its service."""

WIDGET = "aurelorn.workspaces"
GROUP = "G:" + WIDGET
SECTIONS = ("left", "center", "right")


def _state(config):
    return next((p.get("shibumi", {}) for p in config.get("plugins", [])
                 if p.get("id") == "hancore.shibumi.state"), {})


def _id(entry):
    return entry.get("id") if isinstance(entry, dict) else entry


def activate(config):
    bar, state = config.get("bar", {}), _state(config)
    if (bar.get("id") != "hancore.shibumi.bar"
            or state.get("presentation", {}).get("shellStyle") != "shibumi"
            or state.get("workspace", {}).get("style") != "numbers"):
        return None

    layout = bar.get("layout", {})
    entries = [entry for section in layout.values() if isinstance(section, list)
               for entry in section]
    ids = {_id(entry) for entry in entries}
    if (WIDGET in ids or WIDGET in config.get("disabledPlugins", [])
            or "hancore.shibumi.workspaces" not in ids
            or not isinstance(layout.get("left"), list)):
        return None
    order = state.get("order", {})
    positions = [(side, i) for side in SECTIONS
                 for i, value in enumerate(order.get(side, [])) if value == "G2"]
    widgets = state.get("widgets", {})
    original = widgets.get("G2", {})
    if (len(positions) != 1 or "G2" in order.get("parked", [])
            or GROUP in widgets or any(GROUP in order.get(s, []) for s in SECTIONS)
            or not original.get("enabledV1", original.get("enabled", True))):
        return None

    side, index = positions[0]
    saved = {"hadWidgets": "widgets" in state, "hadSlot": "G2" in widgets,
             "enabled": original.get("enabledV1"), "hadParked": "parked" in order}
    # Shibumi requires each fixed group exactly once, either placed or parked.
    order[side][index] = GROUP
    order.setdefault("parked", []).append("G2")
    state.setdefault("widgets", {})[GROUP] = {
        **original, "enabledV1": True, "enabledV2": False, "enabledV3": False,
    }
    widgets = state["widgets"]
    widgets.setdefault("G2", {})["enabledV1"] = False
    layout["left"].append({"id": WIDGET, "shibumiModule": True})
    return saved


def deactivate(config, saved):
    if not saved:
        return
    layout = config.get("bar", {}).get("layout", {})
    for entries in layout.values():
        if isinstance(entries, list):
            entries[:] = [entry for entry in entries if _id(entry) != WIDGET]

    state = _state(config)
    order, widgets = state.get("order", {}), state.get("widgets", {})
    # Switching to V2 auto-assigns even disabled third-party widgets to slots.
    # A V2 gap is an empty string. V3 uses a dense array instead.
    for side in SECTIONS:
        slots = state.get("v2Layout", {}).get(side, [])
        if GROUP in slots:
            slots[slots.index(GROUP)] = ""
        slots = state.get("v3Layout", {}).get(side, [])
        if GROUP in slots:
            slots.remove(GROUP)
    # Keep the user's ordering if they moved the widget in the meantime.
    placed = any("G2" in order.get(side, []) for side in SECTIONS)
    for side in SECTIONS:
        for i, value in enumerate(order.get(side, [])):
            if value == GROUP:
                order[side][i] = "" if placed else "G2"
                placed = True
    widgets.pop(GROUP, None)
    if not placed:
        return  # User removed the module and left G2 parked.
    if "G2" in order.get("parked", []):
        order["parked"].remove("G2")
        if not order["parked"] and not saved["hadParked"]:
            del order["parked"]
    slot = widgets.get("G2", {})
    if slot.get("enabledV1") is False:
        if saved["enabled"] is None:
            del slot["enabledV1"]
        else:
            slot["enabledV1"] = saved["enabled"]
    if not slot and not saved["hadSlot"]:
        widgets.pop("G2", None)
    if not widgets and not saved["hadWidgets"]:
        state.pop("widgets", None)
