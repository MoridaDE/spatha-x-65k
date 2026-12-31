import QtQuick
import QtQuick.Window
import org.kde.layershell 1.0 as LayerShell

Window {
    id: win
    color: "transparent"
    flags: Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.WindowDoesNotAcceptFocus | Qt.WindowTransparentForInput | Qt.Tool
    width: box.implicitWidth
    height: box.implicitHeight
    visible: false

    LayerShell.Window.layer: LayerShell.Window.LayerOverlay
    LayerShell.Window.anchors: LayerShell.Window.AnchorRight | LayerShell.Window.AnchorBottom
    LayerShell.Window.keyboardInteractivity: LayerShell.Window.KeyboardInteractivityNone
    LayerShell.Window.exclusionZone: 0
    LayerShell.Window.scope: "spatha-dpi-osd"
    LayerShell.Window.activateOnShow: false
    LayerShell.Window.wantsToBeOnActiveScreen: true

    function showDpi(text) {
        label.text = text
        visible = true
        hideTimer.restart()
    }

    Component.onCompleted: {
        LayerShell.Window.margins.right = 28
        LayerShell.Window.margins.bottom = 28
    }

    Rectangle {
        id: box
        implicitWidth: label.implicitWidth + 44
        implicitHeight: label.implicitHeight + 24
        radius: 12
        color: "#e6141416"
        border.color: "#55ffffff"
        border.width: 1

        Text {
            id: label
            anchors.centerIn: parent
            color: "white"
            font.pixelSize: 22
            font.bold: true
            text: "DPI"
        }
    }

    Timer {
        id: hideTimer
        interval: 2000
        repeat: false
        onTriggered: win.visible = false
    }
}
