"""Select the private Omarchy views only while Morrow is active."""

CLONES = ("menu", "notifications", "osd")


def restore_menu_button(config, saved):
    """Retire the old widget override, keeping the panel and any moved button."""
    if "menu" not in saved.get("panels", []):
        return
    linked = saved.pop("menuButton", False)
    restores = config.get("cloneSourceRestores", [])
    if "morrow.menu" in restores:
        linked = True
        restores.remove("morrow.menu")
        if "omarchy.menu" in config.get("disabledPlugins", []):
            config["disabledPlugins"].remove("omarchy.menu")
    if not linked:
        return
    for entries in config.get("bar", {}).get("layout", {}).values():
        if not isinstance(entries, list):
            continue
        for index, entry in enumerate(entries):
            if entry == "morrow.menu":
                entries[index] = "omarchy.menu"
            elif isinstance(entry, dict) and entry.get("id") == "morrow.menu":
                entry["id"] = "omarchy.menu"


def activate(config, plugins, saved):
    providers = config.get("plugins", [])
    disabled = config.get("disabledPlugins", [])
    restores = config.get("cloneSourceRestores", [])
    for name in CLONES:
        native, clone = "omarchy." + name, "morrow." + name
        if (name in saved.get("panels", []) or not (plugins / clone / "manifest.json").is_file()
                or native in disabled or clone in disabled or clone in restores
                or any(p.get("id") == clone for p in providers)):
            continue
        entry = next((p for p in providers if p.get("id") == native), None)
        if "prune" not in saved:
            saved["prune"] = [key for key in ("plugins", "disabledPlugins", "cloneSourceRestores")
                              if key not in config]
        config.setdefault("plugins", providers).append({**(entry or {}), "id": clone})
        # Keep omarchy.menu enabled so the shell can load its bar widget.
        if name != "menu":
            config.setdefault("disabledPlugins", disabled).append(native)
            config.setdefault("cloneSourceRestores", restores).append(clone)
        saved.setdefault("panels", []).append(name)


def deactivate(config, saved):
    for name in saved.get("panels", []):
        native, clone = "omarchy." + name, "morrow." + name
        if name != "menu":
            if clone not in config.get("cloneSourceRestores", []):
                continue
            config["cloneSourceRestores"].remove(clone)
            if native in config.get("disabledPlugins", []):
                config["disabledPlugins"].remove(native)
        if "plugins" in config:
            config["plugins"] = [p for p in config["plugins"] if p.get("id") != clone]
