"""Select the private Omarchy views only while Morrow is active."""

CLONES = ("menu", "notifications", "osd")


def menu_slot(config, widget):
    for entries in config.get("bar", {}).get("layout", {}).values():
        if not isinstance(entries, list):
            continue
        for index, entry in enumerate(entries):
            if (entry.get("id") if isinstance(entry, dict) else entry) == widget:
                return entries, index


def swap_menu_button(config, source, target):
    # The shell routes menu calls to its clone, but the bar loads the exact
    # widget ID in each slot. Keep the user's position and inline settings.
    slot = menu_slot(config, source)
    if not slot:
        return False
    entries, index = slot
    if isinstance(entries[index], dict):
        entries[index]["id"] = target
    else:
        entries[index] = target
    return True


def link_menu_button(config, saved):
    bar_id = config.get("bar", {}).get("id") or "omarchy.bar"
    disabled = config.get("disabledPlugins", [])
    if (bar_id != "omarchy.bar" or "omarchy.menu" not in disabled or "morrow.menu" in disabled
            or "morrow.menu" not in config.get("cloneSourceRestores", [])
            or not any(p.get("id") == "morrow.menu" for p in config.get("plugins", []))
            or menu_slot(config, "morrow.menu")):
        return
    if swap_menu_button(config, "omarchy.menu", "morrow.menu"):
        saved["menuButton"] = True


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
        if name == "menu":
            link_menu_button(config, saved)


def deactivate(config, saved):
    for name in saved.get("panels", []):
        native, clone = "omarchy." + name, "morrow." + name
        if clone in config.get("cloneSourceRestores", []):
            if name == "menu" and saved.get("menuButton"):
                swap_menu_button(config, clone, native)
            config["cloneSourceRestores"].remove(clone)
            config["plugins"] = [p for p in config.get("plugins", []) if p.get("id") != clone]
            if native in config.get("disabledPlugins", []):
                config["disabledPlugins"].remove(native)
