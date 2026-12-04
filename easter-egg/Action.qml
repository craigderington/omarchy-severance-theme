import QtQuick
import QtQuick.Controls
Button {
    id: control
    property bool selected: false
    property bool quiet: false
    property color accent: Style.blue
    Keys.forwardTo: Style.keySink ? [Style.keySink] : []
    hoverEnabled: true
    focusPolicy: Qt.StrongFocus
    implicitHeight: 42
    implicitWidth: Math.max(100, label.implicitWidth + 32)
    opacity: enabled ? 1 : 0.45
    Accessible.name: text
    contentItem: PlainText {
        id: label
        text: control.text
        color: control.selected ? Style.ink : (control.hovered || control.activeFocus ? Style.paper : Style.muted)
        font.family: "monospace"
        font.pixelSize: 12
        font.letterSpacing: 1
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
    }
    background: Rectangle {
        color: control.selected ? control.accent : (control.down ? "#304b54" : (control.hovered ? "#1d2b30" : "transparent"))
        border.width: control.activeFocus ? 2 : (control.quiet && !control.hovered ? 0 : 1)
        border.color: control.activeFocus ? Style.paper : (control.selected ? control.accent : "#53676d")
        Behavior on color { ColorAnimation { duration: Style.duration(120) } }
    }
}
