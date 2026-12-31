"""Keep provider and Shibumi changes scoped to the current Morrow activation."""
from workspaces import settings as workspaces
from .modules import CLONES, GROUPS


def activate(config, plugins, saved):
    providers = config.get("plugins", [])
    disabled = config.get("disabledPlugins", [])
    restores = config.get("cloneSourceRestores", [])
    for name in CLONES:
        native, clone = "omarchy." + name, "morrow." + name
        if (not (plugins / clone / "manifest.json").is_file() or native in disabled or
                clone in disabled or clone in restores or any(p.get("id") == clone for p in providers)):
            continue
        entry = next((p for p in providers if p.get("id") == native), None)
        if "prune" not in saved:
            saved["prune"] = [key for key in ("plugins", "disabledPlugins", "cloneSourceRestores")
                              if key not in config]
        config.setdefault("plugins", providers).append({**(entry or {}), "id": clone})
        config.setdefault("disabledPlugins", disabled).append(native)
        config.setdefault("cloneSourceRestores", restores).append(clone)
        saved.setdefault("panels", []).append(name)
    if ("watch" not in saved and saved.get("workspaces")
            and all((plugins / f"morrow.{name}/manifest.json").is_file() for name in GROUPS.values())):
        night_watch(config, saved)


def night_watch(config, saved):
    state = workspaces._state(config)
    order, widgets = state.get("order", {}), state.get("widgets", {})
    bar = config.get("bar", {})
    if (bar.get("id") != "hancore.shibumi.bar" or bar.get("position", "top") != "top" or
            state.get("presentation", {}).get("shellStyle") != "shibumi" or
            workspaces.GROUP not in widgets or "parked" not in order or
            state.get("layoutProtection", {}).get("v1") or "G8" not in order.get("center", [])):
        return
    saved["watch"] = watch = {"mode": state["workspace"].get("mode"), "groups": {}}
    state["workspace"]["mode"] = "5"
    layout = bar["layout"]
    installed = {workspaces._id(entry) for rows in layout.values() if isinstance(rows, list)
                 for entry in rows}
    for side in workspaces.SECTIONS:
        for index, key in enumerate(order.get(side, [])):
            if key not in GROUPS:
                continue
            module = "morrow." + GROUPS[key]
            group = "G:" + module
            if group in widgets or module in installed or module in config.get("disabledPlugins", []):
                continue
            watch["groups"][group] = {"key": key, "hadSlot": key in widgets,
                                      "enabled": widgets.get(key, {}).get("enabledV1")}
            order[side][index] = group
            order["parked"].append(key)
            widgets.setdefault(key, {})["enabledV1"] = False
            widgets[group] = {"enabledV1": True, "enabledV2": False, "enabledV3": False}
            layout.get(side, layout["left"]).append({"id": module, "shibumiModule": True})
    # In the default V1 order Quick Access precedes Network. Night Watch
    # puts brightness there, then network, battery and power at the edge.
    right = order.get("right", [])
    if all(k in right for k in ("G:morrow.brightness", "G:morrow.power", "G:morrow.battery")):
        a, b = right.index("G:morrow.brightness"), right.index("G:morrow.power")
        if a > b:
            right[a], right[b] = right[b], right[a]
            watch["swap"] = [a, b]


def deactivate(config, saved):
    for name in saved.get("panels", []):
        native, clone = "omarchy." + name, "morrow." + name
        if clone in config.get("cloneSourceRestores", []):
            config["cloneSourceRestores"].remove(clone)
            config["plugins"] = [p for p in config.get("plugins", []) if p.get("id") != clone]
            if native in config.get("disabledPlugins", []):
                config["disabledPlugins"].remove(native)
    watch = saved.get("watch")
    if not watch:
        return
    state = workspaces._state(config)
    order = state.get("order", {})
    right = order.get("right", [])
    if "swap" in watch:
        a, b = watch["swap"]
        if len(right) > max(a, b) and (right[a], right[b]) == ("G:morrow.power", "G:morrow.brightness"):
            right[a], right[b] = right[b], right[a]
    workspace = state.get("workspace", {})
    if workspace.get("mode") == "5":
        if watch["mode"] is None:
            workspace.pop("mode")
        else:
            workspace["mode"] = watch["mode"]
    for group, old in watch["groups"].items():
        workspaces.restore_group(config, group, old["key"], old)
