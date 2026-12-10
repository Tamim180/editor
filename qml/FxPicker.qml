import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ColumnLayout {
    id: control
    property string optionKey
    property string label
    property var options: ["Random"]
    signal chosen(string key, string value)
    spacing: 5

    Text {
        text: control.label.toUpperCase()
        color: "#9292ae"
        font.pixelSize: 8
        font.bold: true
        font.letterSpacing: 0.6
        elide: Text.ElideRight
        Layout.fillWidth: true
    }
    ComboBox {
        id: picker
        Layout.fillWidth: true
        model: control.options
        currentIndex: 0
        contentItem: Text {
            leftPadding: 9
            rightPadding: 20
            verticalAlignment: Text.AlignVCenter
            text: picker.displayText
            color: "#f5f4ff"
            font.pixelSize: 10
            elide: Text.ElideRight
        }
        background: Rectangle {
            radius: 8
            color: "#19192d"
            border.color: picker.popup.visible ? "#a66bff" : "#292943"
            Behavior on border.color { ColorAnimation { duration: 140 } }
        }
        delegate: ItemDelegate {
            width: picker.width
            contentItem: Text { text: modelData; color: "#f5f4ff"; font.pixelSize: 10 }
            background: Rectangle { color: highlighted ? "#282644" : "#19192d" }
        }
        onActivated: control.chosen(control.optionKey, currentText)
    }
}
