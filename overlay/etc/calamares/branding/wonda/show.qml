/* WondaOS install progress (original QML): white card, large light title, Windows 11-style progress ring
   (an arc that grows, shrinks and spins - drawn with Canvas, no images) and a calm message line. */
import QtQuick 2.15;
import calamares.slideshow 1.0;

Presentation {
    id: presentation
    property var lines: ["This might take a while.", "Firefox, AbiWord, Gnumeric and more are on their way.",
                         "Your files stay yours. No telemetry, no ads.", "Almost there. We'll say hi when you restart."]
    property int line: 0
    Timer { interval: 7000; running: presentation.activatedInCalamares; repeat: true; onTriggered: presentation.line = (presentation.line + 1) % presentation.lines.length }

    Slide {
        Rectangle { anchors.fill: parent; color: "#FFFFFF" }
        Text { id: title; anchors.horizontalCenter: parent.horizontalCenter; y: parent.height * 0.22
               text: "Installing WondaOS"; font.family: "Selawik Light"; font.pixelSize: 30; color: "#1B1B1B" }
        Item {
            id: ring; width: 44; height: 44
            anchors.horizontalCenter: parent.horizontalCenter; anchors.top: title.bottom; anchors.topMargin: 36
            property real sweep: 0.1
            SequentialAnimation on sweep { loops: Animation.Infinite; running: true
                NumberAnimation { from: 0.08; to: 0.72; duration: 900; easing.type: Easing.InOutCubic }
                NumberAnimation { from: 0.72; to: 0.08; duration: 900; easing.type: Easing.InOutCubic } }
            Canvas {
                id: cv; anchors.fill: parent; renderStrategy: Canvas.Cooperative
                onPaint: { var c = getContext("2d"); c.reset(); c.lineWidth = 4; c.lineCap = "round"; c.strokeStyle = "#0067C0";
                           c.beginPath(); c.arc(22, 22, 18, 0, Math.PI * 2 * ring.sweep, false); c.stroke(); }
                Connections { target: ring; function onSweepChanged() { cv.requestPaint(); } }
            }
            RotationAnimator on rotation { from: 0; to: 360; duration: 1300; loops: Animation.Infinite; running: true }
        }
        Text { anchors.horizontalCenter: parent.horizontalCenter; anchors.top: ring.bottom; anchors.topMargin: 36
               width: parent.width * 0.8; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap
               text: presentation.lines[presentation.line]; font.family: "Selawik"; font.pixelSize: 15; color: "#5F5F5F" }
        Text { anchors.horizontalCenter: parent.horizontalCenter; anchors.bottom: parent.bottom; anchors.bottomMargin: 24
               text: "Don't turn off your PC"; font.family: "Selawik"; font.pixelSize: 12; color: "#8A8A8A" }
    }
    function onActivate() { presentation.line = 0; }
    function onLeave() { }
}
