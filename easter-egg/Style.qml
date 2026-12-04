pragma Singleton
import QtQuick
import Quickshell
QtObject {
    property var keySink: null
    property bool systemReduced: Quickshell.env("SEVERANCE_REDUCED_MOTION") === "1"
    property bool userReduced: false
    readonly property bool reducedMotion: systemReduced || userReduced
    readonly property color ink: "#101719"
    readonly property color paper: "#e7e2d3"
    readonly property color blue: "#87b7c5"
    readonly property color red: "#df7868"
    readonly property color muted: "#91a4a7"
    function duration(ms) { return reducedMotion ? 0 : ms; }
}
