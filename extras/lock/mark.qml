    // Decorative only. Leave the native field, fingerprint space and focus untouched.
    Image {
      anchors.horizontalCenter: inputField.horizontalCenter
      anchors.bottom: inputField.top
      anchors.bottomMargin: 32
      width: 96
      height: 96
      visible: inputField.y >= 144 && root.width >= 128
          && Commons.Color.pick("lock.aurelorn-symbol", "false") === "true"
      source: visible ? Qt.resolvedUrl("aurelorn-symbol-gold.svg") : ""
      sourceSize: Qt.size(192, 192)
      fillMode: Image.PreserveAspectFit
    }

