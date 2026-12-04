pragma ComponentBehavior: Bound
import QtQuick
// A three-panel memory cut. Uses the host's decoded incoming texture and mask.
// No timers, extra wallpaper decodes, network, or work while the desktop is still.
Item {
    id: cut
    required property real progress
    property bool maskOnly: true
    readonly property real p: Math.max(0,Math.min(1,progress))
    Repeater {
        model: [
            { top: 0.0, bottom: 0.29, delay: 0.0, origin: 0.43 },
            { top: 0.29, bottom: 0.70, delay: 0.075, origin: 0.55 },
            { top: 0.70, bottom: 1.0, delay: 0.14, origin: 0.47 }
        ]
        Item {
            id: band
            required property var modelData
            readonly property real phase: Math.max(0,Math.min(1,(cut.p-modelData.delay)/(1-modelData.delay)))
            readonly property real gutter: cut.p < 0.86 ? 1 : (1-cut.p)/0.14
            x: cut.width*modelData.origin*(1-phase)
            y: cut.height*modelData.top
            width: cut.width*phase
            height: cut.height*(modelData.bottom-modelData.top)
            Rectangle {
                anchors.fill: parent
                anchors.topMargin: band.modelData.top>0 ? band.gutter : 0
                color: "white"
                visible: cut.maskOnly
            }
            Rectangle {
                x: -1; width: 2; height: parent.height
                color: "#df7868"
                opacity: Math.min(1,band.phase*10)*(1-cut.p)*0.62
                visible: !cut.maskOnly && band.phase>0 && band.phase<1
            }
            Rectangle {
                x: parent.width; width: 1; height: parent.height
                color: "#87b7c5"
                opacity: Math.min(1,band.phase*10)*(1-cut.p)*0.45
                visible: !cut.maskOnly && band.phase>0 && band.phase<1
            }
        }
    }
}
