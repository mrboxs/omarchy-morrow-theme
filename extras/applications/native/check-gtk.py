"""Render GTK controls with a temporary X display and configuration directory."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def probe(version):
    import gi
    gi.require_version("Gtk", f"{version}.0")
    from gi.repository import Gtk, GLib

    if version == 4:
        gi.require_version("Adw", "1")
        from gi.repository import Adw
        Adw.init()
        Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
    else:
        Gtk.init()
    provider = Gtk.CssProvider()
    errors = []
    provider.connect("parsing-error", lambda _, section, error: errors.append(str(error)))
    provider.load_from_path(str(Path.home() / f".config/gtk-{version}.0/gtk.css"))
    assert not errors, errors

    window = Gtk.Window()
    layout = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
    if version == 4:
        window.set_child(layout)
        add = layout.append
    else:
        window.add(layout)
        add = layout.add
    buttons = []
    for action in ("suggested-action", "destructive-action"):
        button = Gtk.Button(label=action)
        if version == 4:
            button.add_css_class(action)
        else:
            button.get_style_context().add_class(action)
        add(button)
        buttons.append(button)
    rows, row = Gtk.ListBox(), Gtk.ListBoxRow()
    if version == 4:
        row.set_child(Gtk.Label(label="The Third Turn"))
        rows.append(row)
    else:
        row.add(Gtk.Label(label="The Third Turn"))
        rows.add(row)
    add(rows)
    rows.select_row(row)
    if version == 4:
        window.present()
    else:
        window.show_all()
    loop = GLib.MainLoop()
    GLib.timeout_add(500, loop.quit)
    loop.run()
    for widget, expected in zip([*buttons, row], [(31, 26, 47), (31, 26, 47), (255, 226, 167)]):
        color = (widget.get_color() if version == 4 else
                 widget.get_style_context().get_color(widget.get_state_flags()))
        actual = tuple(round(x * 255) for x in (color.red, color.green, color.blue))
        assert actual == expected, (version, actual, expected)
    print(f"GTK {version} labels and selection OK")


def check():
    with tempfile.TemporaryDirectory() as tmp:
        for v in (3, 4):
            path = Path(tmp) / f".config/gtk-{v}.0"
            path.mkdir(parents=True)
            shutil.copy2(Path(__file__).with_name(f"gtk-{v}.css"), path / "theme.css")
            (path / "gtk.css").write_text('@import url("theme.css");\n')
            env = dict(HOME=tmp, XDG_RUNTIME_DIR=tmp, GTK_A11Y="none", GDK_BACKEND="x11",
                       GTK_USE_PORTAL="0", GSETTINGS_BACKEND="memory", GSK_RENDERER="cairo",
                       DBUS_SESSION_BUS_ADDRESS=f"unix:path={tmp}/no-bus", PATH=os.environ["PATH"])
            subprocess.run(["xvfb-run", "-a", sys.executable, "-B", __file__, str(v)],
                           check=True, env=env)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        probe(int(sys.argv[1]))
    else:
        check()
