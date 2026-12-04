pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls
import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import Quickshell.Hyprland
import "."

ShellRoot {
    id: root
    property int chapterIndex: 0
    property real seamPosition: 0.5
    property bool holding: false
    property int fragments: 0
    property bool integrated: false
    onIntegratedChanged: Qt.callLater(function() {
        if(root.integrated) endingReturn.forceActiveFocus(); else keyboard.forceActiveFocus();
    })
    readonly property real reveal: holding ? 0.05 : seamPosition
    readonly property int count: {
        var n=0; for(var i=0;i<6;i++) if(fragments & (1<<i)) n++; return n;
    }
    readonly property var titles: ["THE DIVIDE", "THE BLEED", "THE CHOICE"]
    readonly property var questions: [
        "Where do you go when you are not here?",
        "What survives the things we forget?",
        "If both lives are yours, who gets to choose?"
    ]
    readonly property var echoes: [
        "I learned the shape of a room before I learned my own name.",
        "I made a life smaller so the grief might fit outside it.",
        "There is a door in my sleep. My hands remember the handle.",
        "Some feelings arrive without a memory to explain them.",
        "I am more than the hours someone else agreed to give away.",
        "A person is not an absence you can schedule."
    ]
    function found(side) { return (fragments & (1 << (chapterIndex*2+side))) !== 0; }
    function canCollect(side) { return side===0 ? reveal < 0.22 : reveal > 0.78; }
    function collect(side) {
        if((side!==0 && side!==1) || integrated || !canCollect(side)) return;
        fragments |= (1 << (chapterIndex*2+side));
    }
    function go(index) {
        if(index<0 || index>2 || integrated) return;
        chapterIndex=index; seamPosition=.5; holding=false;
    }
    function integrate() { if(count===6) { integrated=true; holding=false; } }
    function reset() { fragments=0; integrated=false; chapterIndex=0; seamPosition=.5; holding=false; }
    function status() {
        return JSON.stringify({ chapter: chapterIndex, seam: seamPosition, reveal: reveal,
            fragments: fragments, count: count, integrated: integrated, reducedMotion: Style.reducedMotion });
    }
    Process {
        command: ["hyprctl", "-j", "getoption", "animations:enabled"]
        running: true
        stdout: StdioCollector {
            onStreamFinished: {
                try { if(JSON.parse(text).int===0) Style.systemReduced=true; } catch(e) { }
            }
        }
    }
    IpcHandler {
        target: "memory"
        function status(): string { return root.status(); }
        function chapter(index: int): void { root.go(index); }
        function seam(value: real): void { root.seamPosition=Math.max(.04,Math.min(.96,value)); }
        function collect(side: int): void { root.collect(side); }
        function integrate(): void { root.integrate(); }
        function reset(): void { root.reset(); }
        function close(): void { Qt.quit(); }
    }
    PanelWindow {
        id: window
        // Show only on the focused output, never one keyboard grab per monitor.
        screen: {
            var monitor=Hyprland.focusedMonitor;
            for(var s of Quickshell.screens) if(monitor && s.name===monitor.name) return s;
            return Quickshell.screens[0];
        }
        anchors { top: true; bottom: true; left: true; right: true }
        exclusionMode: ExclusionMode.Ignore
        WlrLayershell.layer: WlrLayer.Overlay
        WlrLayershell.namespace: "severance-memory"
        WlrLayershell.keyboardFocus: WlrKeyboardFocus.Exclusive
        color: "#101719"
        Item {
            id: keyboard
            anchors.fill: parent
            focus: true
            Component.onCompleted: { Style.keySink=keyboard; forceActiveFocus(); }
            Keys.priority: Keys.BeforeItem
            Keys.onPressed: event => {
                if(event.key===Qt.Key_Escape) { Qt.quit(); event.accepted=true; }
                else if(event.key===Qt.Key_Space) { if(!event.isAutoRepeat) root.holding=true; event.accepted=true; }
                else if(event.key>=Qt.Key_1 && event.key<=Qt.Key_3) { root.go(event.key-Qt.Key_1); event.accepted=true; }
                else if(event.key===Qt.Key_Left) { root.seamPosition=Math.max(.04,root.seamPosition-.06); event.accepted=true; }
                else if(event.key===Qt.Key_Right) { root.seamPosition=Math.min(.96,root.seamPosition+.06); event.accepted=true; }
                else if(event.key===Qt.Key_E) { root.collect(root.reveal<.5?0:1); event.accepted=true; }
                else if(event.key===Qt.Key_I) { root.integrate(); event.accepted=true; }
                else if(event.key===Qt.Key_M) { Style.userReduced=!Style.userReduced; event.accepted=true; }
            }
            Keys.onReleased: event => {
                if(event.key===Qt.Key_Space) { if(!event.isAutoRepeat) root.holding=false; event.accepted=true; }
            }
            Rectangle { anchors.fill: parent; color: Style.ink }
            Image {
                anchors.fill: parent; source: "file://" + Quickshell.shellDir + "/../backgrounds/01-the-other-side.png"
                fillMode: Image.PreserveAspectCrop; opacity: root.integrated ? 0 : .12; asynchronous: true
            }
            Item {
                id: page
                width: 1440; height: 900
                anchors.centerIn: parent
                scale: Math.min(parent.width/width,parent.height/height)
                Item {
                    anchors.fill: parent
                    visible: !root.integrated
                PlainText { x: 72; y: 31; text: "S / 02     •     A STUDY IN TWO SELVES"; color: Style.blue; font.family: "monospace"; font.pixelSize: 11; font.letterSpacing: 2 }
                PlainText { x: 72; y: 63; text: "The other side."; font.pixelSize: 56; font.weight: Font.DemiBold; font.letterSpacing: -2 }
                PlainText { x: 75; y: 137; text: "SIX FRAGMENTS. TWO SELVES. ONE UNFINISHED PERSON."; color: Style.muted; font.family: "monospace"; font.pixelSize: 11; font.letterSpacing: 1.7 }
                Action { x: 1198; y: 43; width: 170; text: "CLOSE  /  ESC"; quiet: true; onClicked: Qt.quit() }
                Row {
                    x: 72; y: 182; spacing: 10
                    Repeater {
                        model: 3
                        Action {
                            required property int index
                            width: 246; height: 42
                            text: "0"+(index+1)+" / "+root.titles[index]
                            selected: root.chapterIndex===index
                            enabled: !root.integrated
                            onClicked: root.go(index)
                        }
                    }
                }
                PlainText {
                    x: 1065; y: 196; width: 303; horizontalAlignment: Text.AlignRight
                    text: root.count+" / 6  FRAGMENTS RECOVERED"
                    color: root.count===6?Style.blue:Style.muted; font.family: "monospace"; font.pixelSize: 11
                }
                Item {
                    id: scene
                    x: 72; y: 241; width: 1296; height: 398; clip: true
                    MemoryScene { anchors.fill: parent; chapter: root.chapterIndex }
                    Item {
                        width: scene.width*root.reveal; height: parent.height; clip: true
                        Behavior on width { NumberAnimation { duration: Style.duration(180); easing.type: Easing.OutCubic } }
                        MemoryScene { width: scene.width; height: scene.height; outside: true; chapter: root.chapterIndex }
                    }
                    Rectangle { anchors.fill: parent; color: "transparent"; border.color: "#71868b"; border.width: 1 }
                    Rectangle {
                        x: scene.width*root.reveal; width: 2; height: parent.height; color: Style.red
                        Behavior on x { NumberAnimation { duration: Style.duration(180); easing.type: Easing.OutCubic } }
                    }
                    PlainText { x: 22; y: 20; text: "OUTSIDE / THE LIFE YOU LEFT"; color: "#1a2c32"; font.family: "monospace"; font.pixelSize: 10; visible: root.reveal>.32 }
                    PlainText { anchors.right: parent.right; anchors.rightMargin: 22; y: 20; text: "INSIDE / THE LIFE YOU ARE"; font.family: "monospace"; font.pixelSize: 10; visible: root.reveal<.68 }
                    Repeater {
                        model: 2
                        Action {
                            required property int index
                            x: index===0?scene.width*.27-75:scene.width*.73-75
                            y: scene.height*.65
                            width: 150; height: 48
                            text: root.found(index)?"ECHO RECOVERED":"+  RECOVER ECHO"
                            selected: root.found(index)
                            accent: index===1?Style.paper:Style.blue
                            visible: root.canCollect(index)
                            enabled: !root.found(index) && !root.integrated
                            onClicked: root.collect(index)
                        }
                    }
                    // The seam itself is draggable, as well as the slider below.
                    MouseArea {
                        x: scene.width*root.reveal-16; width: 34; height: parent.height
                        cursorShape: Qt.SplitHCursor
                        onPositionChanged: mouse => {
                            if(pressed) root.seamPosition=Math.max(.04,Math.min(.96,(x+mouse.x)/scene.width));
                        }
                        Rectangle {
                            anchors.centerIn: parent; width: 30; height: 46; color: Style.red
                            PlainText { anchors.centerIn: parent; text: "Ⅱ"; color: Style.ink; font.pixelSize: 16 }
                        }
                    }
                    Rectangle { x: 20; y: 348; width: question.implicitWidth+28; height: 30; color: "#101719"; opacity: .96 }
                    PlainText { id: question; x: 34; y: 355; text: root.questions[root.chapterIndex]; font.pixelSize: 13; font.italic: true }
                }
                PlainText { x: 72; y: 660; text: "OUTSIDE"; color: Style.paper; font.family: "monospace"; font.pixelSize: 11 }
                Slider {
                    id: seamControl
                    x: 182; y: 647; width: 1075; height: 36
                    from: .04; to: .96; value: root.seamPosition
                    focusPolicy: Qt.NoFocus
                    Accessible.name: "Reveal the two selves"
                    onMoved: root.seamPosition=value
                    background: Rectangle { x: seamControl.leftPadding; y: seamControl.height/2-1; width: seamControl.availableWidth; height: 2; color: "#53676d" }
                    handle: Rectangle { x: seamControl.leftPadding+seamControl.visualPosition*(seamControl.availableWidth-width); y: seamControl.height/2-7; width: 28; height: 14; color: Style.red }
                }
                PlainText { x: 1290; y: 660; text: "INSIDE"; color: Style.blue; font.family: "monospace"; font.pixelSize: 11 }
                Row {
                    x: 72; y: 704; spacing: 24
                    Repeater {
                        model: 2
                        Column {
                            id: ledger
                            required property int index
                            width: 455; spacing: 9
                            PlainText { text: ledger.index===0?"THE INNIE REMEMBERS":"THE OUTIE REMEMBERS"; color: Style.blue; font.family: "monospace"; font.pixelSize: 10; font.letterSpacing: 1.2 }
                            PlainText { width: parent.width; wrapMode: Text.WordWrap; lineHeight: 1.25; font.pixelSize: 16; color: root.found(ledger.index)?Style.paper:Style.muted; text: root.found(ledger.index)?root.echoes[root.chapterIndex*2+ledger.index]:"Drag the seam to uncover this echo." }
                        }
                    }
                }
                Action { x: 1080; y: 718; width: 288; height: 52; text: root.count===6?"REINTEGRATE  →":"RECOVER BOTH SIDES"; selected: root.count===6; enabled: root.count===6; onClicked: root.integrate() }
                Rectangle { x: 72; y: 815; width: 1296; height: 1; color: "#3b5056" }
                PlainText { x: 72; y: 840; text: "← →  MOVE SEAM     SPACE  HOLD INSIDE     E  RECOVER     1–3  CHAPTERS"; color: Style.muted; font.family: "monospace"; font.pixelSize: 10; font.letterSpacing: .7 }
                Action { x: 1080; y: 827; width: 288; height: 36; text: Style.reducedMotion?"M / REDUCED MOTION":"M / MOTION ON"; quiet: true; onClicked: Style.userReduced=!Style.userReduced }
                }
                Rectangle {
                    anchors.fill: parent; color: Style.ink; visible: root.integrated
                    Image { anchors.centerIn: parent; width: keyboard.width/page.scale; height: keyboard.height/page.scale; source: "file://" + Quickshell.shellDir + "/../backgrounds/01-the-other-side.png"; fillMode: Image.PreserveAspectCrop; opacity: .28 }
                    Rectangle { x: 0; width: 840; height: parent.height; gradient: Gradient { orientation: Gradient.Horizontal; GradientStop { position: 0; color: "#ff101719" } GradientStop { position: 1; color: "#00101719" } } }
                    PlainText { x: 90; y: 150; text: "06 / 06     •     REINTEGRATION"; color: Style.blue; font.family: "monospace"; font.pixelSize: 12; font.letterSpacing: 2 }
                    PlainText { x: 85; y: 215; text: "You are not
a missing half."; font.pixelSize: 72; font.weight: Font.DemiBold; lineHeight: 1.03; font.letterSpacing: -2 }
                    PlainText { x: 90; y: 440; width: 560; text: "You are two whole lives, asking to be heard.

The hurt did not disappear. Neither did the capacity to care.

You do not have to become useful to become real."; font.pixelSize: 19; lineHeight: 1.3; wrapMode: Text.WordWrap }
                    Action { id: endingReturn; x: 90; y: 665; width: 230; height: 52; text: "RETURN TO YOUR LIFE"; selected: true; onClicked: Qt.quit() }
                    Action { x: 336; y: 665; width: 185; height: 52; text: "READ AGAIN"; onClicked: root.reset() }
                    PlainText { x: 90; y: 815; text: "AN UNOFFICIAL STUDY OF SEVERANCE. ORIGINAL WORDS; NO EXTRACTED DIALOGUE."; font.family: "monospace"; font.pixelSize: 9; color: Style.muted; font.letterSpacing: 1 }
                }
            }
        }
    }
}
