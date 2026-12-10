import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: section
    property string title
    property var choices: []
    signal choiceMade(string key, string value)

    radius: 13
    color: "#10101e"
    border.color: "#25253c"
    implicitHeight: sectionContent.implicitHeight + 22

    ColumnLayout {
        id: sectionContent
        anchors.fill: parent
        anchors.margins: 11
        spacing: 9

        Text {
            text: section.title.toUpperCase()
            color: "#a66bff"
            font.pixelSize: 9
            font.bold: true
            font.letterSpacing: 1
        }
        GridLayout {
            Layout.fillWidth: true
            columns: 4
            columnSpacing: 9
            rowSpacing: 9
            Repeater {
                model: section.choices
                delegate: FxPicker {
                    required property var modelData
                    Layout.fillWidth: true
                    optionKey: modelData.key
                    label: modelData.label
                    options: modelData.options
                    onChosen: (key, value) => section.choiceMade(key, value)
                }
            }
        }
    }
}
