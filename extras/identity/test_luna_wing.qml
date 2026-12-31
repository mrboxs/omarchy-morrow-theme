// Run with qmltestrunner -platform offscreen -input extras/identity/test_luna_wing.qml
import QtQuick
import QtTest
import "screensaver"

TestCase {
  id: test
  name: "LunaWing"
  when: windowShown
  visible: true
  width: 1366
  height: 768

  LunaWing {
    id: scene
    width: test.width
    height: test.height
    reducedMotion: true
  }

  function test_cycle() {
    const art = scene.art
    compare(art.frames, 240)
    compare(art.columns, 119)
    compare(art.rows, 39)
    const start = JSON.stringify(art.frame(0))
    compare(JSON.stringify(art.frame(240)), start)
    verify(JSON.stringify(art.frame(40)) !== start)
    for (let tick = 0; tick < 240; tick++) {
      const cells = art.frame(tick)
      compare(cells.length, 119 * 39)
      verify(cells.every(cell => !cell || (/^[ -~]$/.test(cell[0]) && cell[2] > 0 && cell[2] <= 1)))
      // The upper wingtips reach full span every 80 frames.
      const tip = cells[3 * art.columns + 59 + 42]
      verify(Math.abs(tip[3] + 42 * .14 * Math.pow(.5 - .5 * Math.cos(6 * Math.PI * tick / 240), 1.7)) < .001)
    }
  }

  function test_motion_preferences() {
    compare(scene.frame, 14)
    verify(!scene.animate)
    scene.reducedMotion = false
    tryVerify(() => scene.tick > 0, 1000)
    scene.reducedMotion = true
    const held = scene.tick
    wait(160)
    compare(scene.tick, held)
    compare(scene.frame, 14)
    scene.width = 320
    scene.reducedMotion = false
    verify(scene.compact)
    verify(!scene.animate)
    scene.width = 1366
    verify(scene.animate)
    scene.visible = false
    verify(!scene.animate)
  }
}
