"""Adapt the stock LockView in the staging directory. Keep native focus, masking and signals."""
from pathlib import Path
import sys

path = Path(sys.argv[1])
text = path.read_text()


def change(old, new):
    global text
    if text.count(old) != 1:
        sys.exit(f"Unsupported LockView near {old[:55]!r}. Keeping the installed lock.")
    text = text.replace(old, new)


change("import QtQuick.Effects", 'import "dial"')
start = text.index("    BackgroundMedia {")
end = text.index("    MouseArea {", start)
if "id: wallpaper" not in text[start:end] or "TextInput" in text[start:end]:
    sys.exit("Unexpected LockView background")
change(text[start:end], """    MoonDial {
      id: dial
      anchors.fill: parent
      visible: root.loadBackground
    }

    Image {
      anchors.centerIn: inputField
      width: 590; height: 38
      scale: inputField.scale
      source: "dial/line.svg"
    }

""")
change("fieldWidth: 381", "fieldWidth: 400")
change("fieldHeight: 67", "fieldHeight: 70")
change("fieldFontSize: Math.round(Style.font.heading * 1.125)", "fieldFontSize: 21")
change("passwordDotFontSize: Math.round(Style.font.heading * 1.33)", "passwordDotFontSize: 15")
change("passwordDotLetterSpacing: Math.round(Style.font.heading * 0.19)", "passwordDotLetterSpacing: 6")
change("      anchors.centerIn: parent\n      color: Commons.Color.lock.background", """      anchors.horizontalCenter: parent.horizontalCenter
      y: Math.round(parent.height * 920 / 1080 - height / 2)
      scale: Math.min(parent.width / 608, Math.max(0.78, dial.unit) * Style.fontScale)
      color: "#E3181326" """.rstrip())
change("radius: Style.cornerRadius", "radius: height / 2")
change("anchors.top: inputField.bottom\n      anchors.topMargin: 18",
       """anchors.top: inputField.bottom
      anchors.topMargin: Math.round(inputField.height * (inputField.scale - 1) / 2 + Style.space(18))""")
change("      TextInput {", """      Image {
        anchors.left: parent.left
        anchors.leftMargin: 24
        anchors.verticalCenter: parent.verticalCenter
        width: 26; height: 26
        sourceSize: Qt.size(52, 52)
        source: root.errorState ? "dial/pad-rose.svg" : "dial/pad-gold.svg"
      }
      Image {
        visible: !root.fingerprintConfigured
        anchors.right: parent.right
        anchors.rightMargin: 22
        anchors.verticalCenter: parent.verticalCenter
        width: 26; height: 26
        sourceSize: Qt.size(52, 52)
        source: root.errorState ? "dial/arrow-rose.svg" : "dial/arrow-gold.svg"
      }

      TextInput {""")
for side in ("Left", "Right"):
    change(f"inputField.border{side} + 18 + root.fingerprintReserve",
           f"inputField.border{side} + 18 + Math.max(40, root.fingerprintReserve)")
change("        font.family: Style.font.family\n        font.pixelSize: root.fieldFontSize",
       '        font.family: "Liberation Sans"\n        font.letterSpacing: 0.65\n        font.pixelSize: root.fieldFontSize')
if "echoMode: TextInput.Password" not in text or "passwordMaskDelay: 0" not in text:
    sys.exit("Unsupported password masking")
path.write_text(text)
