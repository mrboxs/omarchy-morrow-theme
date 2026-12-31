"""Select the private Omarchy views only while Morrow is active."""

CLONES = ("menu", "notifications", "osd")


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


def deactivate(config, saved):
    for name in saved.get("panels", []):
        native, clone = "omarchy." + name, "morrow." + name
        if clone in config.get("cloneSourceRestores", []):
            config["cloneSourceRestores"].remove(clone)
            config["plugins"] = [p for p in config.get("plugins", []) if p.get("id") != clone]
            if native in config.get("disabledPlugins", []):
                config["disabledPlugins"].remove(native)
