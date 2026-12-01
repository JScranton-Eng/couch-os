// CouchOS KDE loading screen. Same artwork as the boot splash: the logo
// with a cyan->purple->orange bar that fills while the desktop loads.
import QtQuick

Rectangle {
    id: root
    color: "#000003"

    // Set by KSplash as the session starts (counts up to about 6)
    property int stage

    readonly property int frames: 48
    readonly property real s: Math.min(width / 1920, height / 1080)
    readonly property real offX: (width - 1920 * s) / 2
    readonly property real offY: (height - 1080 * s) / 2
    property real progress: Math.min(1, stage / 6)
    Behavior on progress { NumberAnimation { duration: 700; easing.type: Easing.OutCubic } }
    readonly property int frame: Math.round(progress * frames)

    Image {
        source: "images/logo.png"
        x: root.offX + 459 * root.s
        y: root.offY + 218 * root.s
        width: 1001 * root.s
        height: 609 * root.s
        smooth: true
    }

    Image {
        source: "images/bar-" + (root.frame < 10 ? "0" + root.frame : root.frame) + ".png"
        x: root.offX + 556 * root.s
        y: root.offY + 807 * root.s
        width: 807 * root.s
        height: 44 * root.s
        cache: true
        smooth: true
    }
}
