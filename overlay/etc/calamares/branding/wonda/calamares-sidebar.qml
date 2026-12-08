/* WondaOS Setup left pane (original QML): Windows 11 Setup/OOBE-style - no step list, only
   the current step as a large light title (fades/slides in with Fluent decelerate easing). The logo + 'WondaOS Setup' title sit in the card header. Uses only QtQuick core types. */
import io.calamares.ui 1.0
import io.calamares.core 1.0
import QtQuick 2.15

Rectangle {
    id: side
    anchors.fill: parent
    implicitWidth: 300
    color: "#FFFFFF"

    Repeater {
        model: ViewManager
        Text {
            property bool current: index == ViewManager.currentStepIndex
            x: 44; width: side.width - 70
            y: current ? 56 : 74
            opacity: current ? 1.0 : 0.0
            visible: opacity > 0.01
            text: display
            font.family: "Selawik Light"; font.pixelSize: 34; font.weight: Font.Light
            color: "#1B1B1B"; wrapMode: Text.WordWrap; lineHeight: 1.1
            Behavior on y { NumberAnimation { duration: 333; easing.type: Easing.BezierSpline; easing.bezierCurve: [0, 0, 0, 1, 1, 1] } }
            Behavior on opacity { NumberAnimation { duration: 167; easing.type: Easing.Linear } }
        }
    }
}
