// QT_QUICK_BACKEND=software /usr/lib/qt6/bin/qmltestrunner -platform offscreen -input extras/motion/test_fireflies.qml
import QtQuick
import QtTest
import "../identity/screensaver"

TestCase {
  name: "Fireflies"
  when: windowShown

  Fireflies {
    id: field
    visible: false // Inspect individual frames without advancing the clock.
    height: 768
    gateWidth: 610
  }

  function test_paths_data() {
    return [
      { tag: "reference", width: 1366, count: 14 },
      { tag: "ultrawide", width: 2560, count: 14 },
      { tag: "narrow", width: 1024, count: 6 },
      { tag: "no space", width: 768, count: 0 }
    ]
  }

  function test_paths(row) {
    field.width = row.width
    field.frame = 0
    const dots = field.children.filter(c => c.phase !== undefined)
    compare(dots.length, row.count)
    compare(dots.filter(c => c.leftSide).length, row.count / 2)
    const start = dots.map(c => [c.x, c.y, c.opacity])
    if (row.tag === "reference") {
      const first = dots[0]
      // The first path starts at phase 0.14 and peaks at 0.50.
      fuzzyCompare(first.x + first.width / 2, 116.79, 0.01)
      fuzzyCompare(first.y + first.height / 2, 242.84, 0.01)
      fuzzyCompare(first.opacity, 0.163, 0.001)
      field.frame = 86
      fuzzyCompare(first.opacity, 0.9, 0.001)
      verify(first.y < start[0][1])
    }
    for (let step = 1; step <= 240; ++step) {
      field.frame = step
      for (const dot of dots) {
        const edge = dot.leftSide ? dot.x : field.width - dot.x - dot.width
        verify(edge >= 0 && edge + dot.width <= (field.width - field.gateWidth) / 2 - 24)
        verify(dot.y >= 0 && dot.y + dot.height <= field.height)
        verify(dot.opacity >= 0 && dot.opacity <= 0.9)
      }
    }
    dots.forEach((dot, i) => {
      fuzzyCompare(dot.x, start[i][0], 0.001)
      fuzzyCompare(dot.y, start[i][1], 0.001)
      fuzzyCompare(dot.opacity, start[i][2], 0.001)
    })
  }
}
