import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtMultimedia

ApplicationWindow {
    id: root
    visible: true
    width: 1180
    height: 820
    minimumWidth: 940
    minimumHeight: 700
    title: "LRCVID Studio"
    color: "#090914"
    onClosing: function(close) {
        if (backend.busy) {
            close.accepted = false
            backend.cancelWork()
            root.lastLog = "Cancelling the current task. Close the app after it finishes."
        }
    }

    property string lrcPath: ""
    property string audioPath: ""
    property string lyricsPath: ""
    property string youtubeLrcPath: ""
    property string lastLog: ""
    property bool showLog: false
    property string finishedPath: ""
    property string previewPath: ""
    property bool fromHistory: false
    property int sourceIndex: 0
    property bool pageShown: false
    property real marqueePosition: 0
    property var fxSelections: ({})

    function useSavedSong(name) {
        sourceBox.currentIndex = 4
        for (let i = 0; i < backend.librarySongs.length; ++i)
            if (backend.librarySongs[i].name === name) savedSongBox.currentIndex = i
        historyDialog.close()
    }

    readonly property color panel: "#121222"
    readonly property color panelRaised: "#19192d"
    readonly property color border: "#292943"
    readonly property color muted: "#9292ae"
    readonly property color text: "#f5f4ff"
    readonly property color violet: "#a66bff"
    readonly property color cyan: "#53e5ff"
    readonly property color pink: "#ff55d7"
    readonly property color amber: "#ffb45c"

    readonly property var colorFxChoices: [
        {key:"hue", label:"Hue shift", options:["Random", "0", "30", "60", "90", "120", "180", "240", "300"]},
        {key:"burst", label:"Burst shape", options:["Random", "auto", "circle", "heart", "star", "rect", "confetti", "spark", "ring", "pixel", "petal"]},
        {key:"bn", label:"Burst count", options:["Random", "8", "12", "18", "26"]},
        {key:"bs", label:"Burst speed", options:["Random", "0.6", "0.8", "1.0", "1.2", "1.6"]},
        {key:"bg", label:"Burst gravity", options:["Random", "0", "120", "260", "420"]},
        {key:"ring", label:"Word ring", options:["Random", "circle", "double", "square", "diamond", "dashed", "none"]},
        {key:"ul", label:"Underline", options:["Random", "none", "line", "wavy", "double", "dotted", "marker"]},
        {key:"emph", label:"Emphasis chance %", options:["Random", "0", "8", "12", "25", "50"]}
    ]
    readonly property var atmosphereFxChoices: [
        {key:"pen.dash", label:"Pen line", options:["Random", "solid", "dashed", "dotted", "double"]},
        {key:"pen.head", label:"Pen head", options:["Random", "dot", "star", "heart", "ring", "arrow", "none"]},
        {key:"pen.w", label:"Pen thickness", options:["Random", "0.7", "1.0", "1.3", "1.6"]},
        {key:"pen.glow", label:"Pen glow", options:["Random", "0.4", "0.8", "1.2", "1.7"]},
        {key:"decor.shape", label:"Floating shapes", options:["Random", "none", "sparkle", "bubble", "square", "triangle", "plus", "dot", "ring", "line"]},
        {key:"decor.n", label:"Shape count", options:["Random", "8", "14", "20", "28"]},
        {key:"decor.motion", label:"Shape motion", options:["Random", "rise", "fall", "drift", "twinkle", "orbit"]},
        {key:"decor.size", label:"Shape size", options:["Random", "0.7", "1.0", "1.3", "1.6"]},
        {key:"decor.alpha", label:"Shape opacity", options:["Random", "0.2", "0.3", "0.45", "0.6"]},
        {key:"overlay", label:"Overlay", options:["Random", "none", "grain", "scan", "stripes", "light"]}
    ]
    readonly property var typeFxChoices: [
        {key:"text.stroke", label:"Text outline", options:["Random", "0", "3", "5"]},
        {key:"text.shadow", label:"Text shadow", options:["Random", "default", "hard", "long", "none"]},
        {key:"text.skew", label:"Text slant", options:["Random", "-8", "0", "8"]},
        {key:"text.spacing", label:"Letter spacing", options:["Random", "-2", "0", "2", "4"]},
        {key:"text.weight", label:"Text weight", options:["Random", "700", "800", "900"]},
        {key:"text.case", label:"Letter case", options:["Random", "auto", "lower"]},
        {key:"exit", label:"Word exit", options:["Random", "fade", "slide-up", "slide-down", "slide-left", "slide-right", "zoom-out", "blur", "spin"]}
    ]
    readonly property var timingFxChoices: [
        {key:"trans", label:"Section change", options:["Random", "flash", "zoom", "none"]},
        {key:"tempo", label:"Arrival speed", options:["Random", "0.75", "0.9", "1.0", "1.2", "1.4"]},
        {key:"cam.zoom", label:"Camera zoom", options:["Random", "0.6", "1.0", "1.3", "1.7"]},
        {key:"cam.tilt", label:"Camera tilt", options:["Random", "-3.5", "-2", "0", "2", "3.5"]},
        {key:"cam.shake", label:"Camera shake", options:["Random", "0", "0.5", "1"]}
    ]

    function setFxChoice(key, value) {
        const next = Object.assign({}, root.fxSelections)
        next[key] = value
        root.fxSelections = next
    }

    function stylePreviewSource(kind, name) {
        const items = backend.stylePreviews
        for (let i = 0; i < items.length; ++i) {
            if (items[i].kind === kind && items[i].name === name) return items[i].source
        }
        return ""
    }

    readonly property string selectedPreviewName: {
        if (styleMode.currentIndex === 0) return "Random example · Pen Trail"
        if (styleMode.currentIndex === 1) return editStyle.currentText
        if (styleMode.currentIndex === 3) return classicStyle.currentText
        return "Saved template"
    }
    readonly property string selectedPreviewSource: {
        if (styleMode.currentIndex === 0) return stylePreviewSource("edit", "pen-trail")
        if (styleMode.currentIndex === 1) return stylePreviewSource("edit", editStyle.currentText)
        if (styleMode.currentIndex === 3) return stylePreviewSource("classic", classicStyle.currentText)
        return ""
    }

    Timer {
        interval: 90
        running: true
        onTriggered: root.pageShown = true
    }
    NumberAnimation on marqueePosition {
        from: 0; to: 1; duration: 900; loops: Animation.Infinite
        running: backend.busy && backend.progressValue < 0
        easing.type: Easing.InOutSine
    }

    background: Rectangle {
        color: root.color
        Rectangle {
            id: violetGlow
            width: 440; height: 440; radius: 220
            x: parent.width - 360; y: -280
            color: "#713ee8"; opacity: 0.13
            SequentialAnimation on opacity {
                loops: Animation.Infinite
                NumberAnimation { to: 0.22; duration: 2600; easing.type: Easing.InOutSine }
                NumberAnimation { to: 0.13; duration: 2600; easing.type: Easing.InOutSine }
            }
            SequentialAnimation on scale {
                loops: Animation.Infinite
                NumberAnimation { to: 1.08; duration: 5200; easing.type: Easing.InOutSine }
                NumberAnimation { to: 1.0; duration: 5200; easing.type: Easing.InOutSine }
            }
        }
        Rectangle {
            id: cyanGlow
            width: 330; height: 330; radius: 165
            x: -220; y: parent.height - 220
            color: "#0b91a6"; opacity: 0.08
            SequentialAnimation on opacity {
                loops: Animation.Infinite
                NumberAnimation { to: 0.16; duration: 3400; easing.type: Easing.InOutSine }
                NumberAnimation { to: 0.08; duration: 3400; easing.type: Easing.InOutSine }
            }
        }
    }

    header: Rectangle {
        color: "#0d0d19"
        border.color: "#222239"
        height: 68
        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: 25
            anchors.rightMargin: 26
            spacing: 13
            Rectangle {
                width: 34; height: 34; radius: 11
                gradient: Gradient {
                    GradientStop { position: 0; color: root.cyan }
                    GradientStop { position: 0.55; color: root.violet }
                    GradientStop { position: 1; color: root.pink }
                }
                Text { anchors.centerIn: parent; text: "L"; color: "#0b0b17"; font.pixelSize: 21; font.bold: true }
            }
            ColumnLayout {
                spacing: 1
                Text { text: "LRCVID"; color: root.text; font.pixelSize: 16; font.bold: true; font.letterSpacing: 2 }
                Text { text: "STUDIO"; color: root.muted; font.pixelSize: 9; font.letterSpacing: 2.5 }
            }
            Item { Layout.fillWidth: true }
            Rectangle {
                radius: 12; color: "#151526"; border.color: root.border
                Layout.preferredWidth: 145; Layout.preferredHeight: 32
                Row { anchors.centerIn: parent; spacing: 7
                    Rectangle { width: 7; height: 7; radius: 4; color: root.cyan; anchors.verticalCenter: parent.verticalCenter }
                    Text { text: "LOCAL WORKSPACE"; color: root.muted; font.pixelSize: 9; font.letterSpacing: 1 }
                }
            }
        }
    }

    RowLayout {
        id: workspaceLayout
        anchors.fill: parent
        anchors.margins: 20
        spacing: 18
        opacity: root.pageShown ? 1 : 0
        transform: Translate {
            y: root.pageShown ? 0 : 13
            Behavior on y { NumberAnimation { duration: 520; easing.type: Easing.OutCubic } }
        }
        Behavior on opacity { NumberAnimation { duration: 420; easing.type: Easing.OutCubic } }

        Rectangle {
            Layout.preferredWidth: 210
            Layout.fillHeight: true
            radius: 20
            color: "#10101e"
            border.color: "#24243b"
            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 16
                spacing: 15
                Text { text: "WORKSPACE"; color: root.muted; font.pixelSize: 9; font.bold: true; font.letterSpacing: 2; Layout.leftMargin: 7; Layout.topMargin: 6 }
                Rectangle {
                    Layout.fillWidth: true; height: 46; radius: 13
                    color: "#211b37"; border.color: "#4d3476"
                    RowLayout { anchors.fill: parent; anchors.leftMargin: 12; spacing: 10
                        Text { text: "✦"; color: root.violet; font.pixelSize: 17 }
                        Text { text: "Create video"; color: root.text; font.pixelSize: 12; font.bold: true }
                    }
                }
                Rectangle {
                    Layout.fillWidth: true; height: 46; radius: 13
                    color: historyHover.containsMouse ? "#1a1a2e" : "transparent"
                    RowLayout { anchors.fill: parent; anchors.leftMargin: 12; spacing: 10
                        Text { text: "▧"; color: root.cyan; font.pixelSize: 16 }
                        Text { text: "History"; color: root.muted; font.pixelSize: 12 }
                    }
                    MouseArea {
                        id: historyHover
                        anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                        onClicked: historyDialog.open()
                    }
                }
                Rectangle {
                    Layout.fillWidth: true; height: 46; radius: 13
                    color: "transparent"
                    RowLayout { anchors.fill: parent; anchors.leftMargin: 12; spacing: 10
                        Text { text: "◈"; color: root.pink; font.pixelSize: 16 }
                        Text { text: "Style library"; color: root.muted; font.pixelSize: 12 }
                    }
                }
                Item { Layout.fillHeight: true }
                Rectangle {
                    Layout.fillWidth: true; height: 120; radius: 15
                    color: "#141426"; border.color: root.border
                    Column {
                        anchors.fill: parent; anchors.margins: 14; spacing: 8
                        Text { text: "MAKE IT MOVE"; color: root.amber; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.5 }
                        Text { text: "Turn your lyrics into a visualizer with its own rhythm."; color: root.muted; font.pixelSize: 11; wrapMode: Text.WordWrap; width: parent.width; lineHeight: 1.25 }
                        Row { spacing: 5
                            Repeater { model: [root.violet, root.cyan, root.pink, root.amber]
                                Rectangle { width: 18; height: 3; radius: 2; color: modelData }
                            }
                        }
                    }
                }
            }
        }

        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 15

            RowLayout {
                Layout.fillWidth: true
                Layout.topMargin: 3
                ColumnLayout {
                    spacing: 4
                    Text { text: "Create a lyric video"; color: root.text; font.pixelSize: 25; font.bold: true }
                    Text { text: "Set up your track, choose a look, and render."; color: root.muted; font.pixelSize: 12 }
                }
                Item { Layout.fillWidth: true }
                Text { text: "01  /  SETUP"; color: root.cyan; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.6 }
            }

            Flickable {
                Layout.fillWidth: true
                Layout.fillHeight: true
                clip: true
                contentHeight: formColumn.implicitHeight
                ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }

                ColumnLayout {
                    id: formColumn
                    width: parent.width - 8
                    spacing: 14

                    Rectangle {
                        id: sourceCard
                        property bool hovered: false
                        Layout.fillWidth: true
                        radius: 18
                        color: root.panel
                        border.color: hovered ? "#463765" : root.border
                        Behavior on border.color { ColorAnimation { duration: 220 } }
                        HoverHandler { onHoveredChanged: sourceCard.hovered = hovered }
                        implicitHeight: sourceContent.implicitHeight + 32
                        ColumnLayout {
                            id: sourceContent
                            anchors.fill: parent; anchors.margins: 18; spacing: 13
                            RowLayout {
                                Layout.fillWidth: true
                                Rectangle { width: 25; height: 25; radius: 8; color: "#203543"
                                    Text { anchors.centerIn: parent; text: "♫"; color: root.cyan; font.pixelSize: 15 }
                                }
                                Text { text: "01   TRACK & LYRICS"; color: root.text; font.pixelSize: 11; font.bold: true; font.letterSpacing: 1 }
                                Item { Layout.fillWidth: true }
                                Text { text: "Choose a source"; color: root.muted; font.pixelSize: 10 }
                            }
                            ComboBox {
                                id: sourceBox
                                Layout.fillWidth: true
                                model: ["Find song lyrics automatically", "Use an existing timed .lrc", "Align a local audio file", "Align audio from a YouTube link", "Use a saved song"]
                                onCurrentIndexChanged: root.sourceIndex = currentIndex
                                contentItem: Text { leftPadding: 12; verticalAlignment: Text.AlignVCenter; text: sourceBox.displayText; color: root.text; font.pixelSize: 12 }
                                background: Rectangle { radius: 10; color: root.panelRaised; border.color: root.border }
                                delegate: ItemDelegate {
                                    width: sourceBox.width
                                    contentItem: Text { text: modelData; color: root.text; font.pixelSize: 12 }
                                    background: Rectangle { color: highlighted ? "#282644" : root.panelRaised }
                                }
                            }

                            GridLayout {
                                Layout.fillWidth: true; columns: 2; columnSpacing: 12; rowSpacing: 10
                                visible: root.sourceIndex === 0
                                ColumnLayout { Layout.fillWidth: true; spacing: 5
                                    Text { text: "SONG TITLE"; color: root.muted; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1 }
                                    TextField { id: songTitle; Layout.fillWidth: true; placeholderText: "e.g. Space Song"; palette.text: root.text; palette.placeholderText: "#696985"; background: Rectangle { radius: 9; color: root.panelRaised; border.color: songTitle.activeFocus ? root.violet : root.border } }
                                }
                                ColumnLayout { Layout.fillWidth: true; spacing: 5
                                    Text { text: "ARTIST"; color: root.muted; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1 }
                                    TextField { id: artist; Layout.fillWidth: true; placeholderText: "e.g. Beach House"; palette.text: root.text; palette.placeholderText: "#696985"; background: Rectangle { radius: 9; color: root.panelRaised; border.color: artist.activeFocus ? root.violet : root.border } }
                                }
                            }

                            RowLayout { Layout.fillWidth: true; visible: root.sourceIndex === 1
                                TextField { id: lrcField; Layout.fillWidth: true; readOnly: true; placeholderText: root.sourceIndex === 1 ? "Select a timed .lrc file" : "Select audio and lyrics below"; text: root.lrcPath; color: root.text; background: Rectangle { radius: 9; color: root.panelRaised; border.color: root.border } }
                                Button {
                                    text: "Browse"; visible: root.sourceIndex === 1; onClicked: backend.chooseLrc()
                                    background: Rectangle { radius: 9; color: "#282442"; border.color: "#4b3972" }
                                    contentItem: Text { text: parent.text; color: root.violet; font.pixelSize: 11; horizontalAlignment: Text.AlignHCenter }
                                }
                            }

                            ColumnLayout {
                                Layout.fillWidth: true; spacing: 9
                                visible: root.sourceIndex === 2
                                RowLayout { Layout.fillWidth: true
                                    TextField { id: audioField; Layout.fillWidth: true; readOnly: true; placeholderText: "Choose local audio"; text: root.audioPath; color: root.text; background: Rectangle { radius: 9; color: root.panelRaised; border.color: root.border } }
                                    Button {
                                        text: "Audio…"; onClicked: backend.chooseAudio()
                                        background: Rectangle { radius: 9; color: "#1c3038"; border.color: "#31535e" }
                                        contentItem: Text { text: parent.text; color: root.cyan; font.pixelSize: 11 }
                                    }
                                }
                                RowLayout { Layout.fillWidth: true
                                    TextField { id: lyricsField; Layout.fillWidth: true; readOnly: true; placeholderText: "Choose plain text lyrics (.txt, one line per lyric line)"; text: root.lyricsPath; color: root.text; background: Rectangle { radius: 9; color: root.panelRaised; border.color: root.border } }
                                    Button {
                                        text: "Lyrics…"; onClicked: backend.chooseLyrics()
                                        background: Rectangle { radius: 9; color: "#1c3038"; border.color: "#31535e" }
                                        contentItem: Text { text: parent.text; color: root.cyan; font.pixelSize: 11 }
                                    }
                                }
                            }

                            ComboBox {
                                id: savedSongBox
                                Layout.fillWidth: true
                                visible: root.sourceIndex === 4
                                model: backend.librarySongs
                                textRole: "label"
                                displayText: count === 0 ? "No saved songs yet" : currentText
                                contentItem: Text { leftPadding: 12; verticalAlignment: Text.AlignVCenter; text: savedSongBox.displayText; color: root.text; font.pixelSize: 12; elide: Text.ElideRight }
                                background: Rectangle { radius: 10; color: root.panelRaised; border.color: root.border }
                                delegate: ItemDelegate {
                                    width: savedSongBox.width
                                    contentItem: Text { text: modelData.label; color: root.text; font.pixelSize: 12; elide: Text.ElideRight }
                                    background: Rectangle { color: highlighted ? "#282644" : root.panelRaised }
                                }
                            }

                            ColumnLayout { Layout.fillWidth: true; spacing: 9; visible: root.sourceIndex === 3
                                TextField { id: youtubeUrl; Layout.fillWidth: true; placeholderText: "Paste a YouTube link"; palette.text: root.text; palette.placeholderText: "#696985"; background: Rectangle { radius: 9; color: root.panelRaised; border.color: root.border } }
                                RowLayout { Layout.fillWidth: true; spacing: 9
                                    TextField { id: youtubeSongTitle; Layout.fillWidth: true; placeholderText: "Song title for LRCLIB"; palette.text: root.text; palette.placeholderText: "#696985"; background: Rectangle { radius: 9; color: root.panelRaised; border.color: root.border } }
                                    TextField { id: youtubeArtist; Layout.fillWidth: true; placeholderText: "Artist"; palette.text: root.text; palette.placeholderText: "#696985"; background: Rectangle { radius: 9; color: root.panelRaised; border.color: root.border } }
                                }
                                RowLayout { Layout.fillWidth: true; spacing: 9
                                    TextField { id: youtubeLrcField; Layout.fillWidth: true; readOnly: true; placeholderText: "Optional: your own .lrc or .txt lyrics, used when LRCLIB has none"; text: root.youtubeLrcPath; color: root.text; background: Rectangle { radius: 9; color: root.panelRaised; border.color: root.border } }
                                    Button {
                                        text: "Lyrics…"; onClicked: backend.chooseYoutubeLrc()
                                        background: Rectangle { radius: 9; color: "#1c3038"; border.color: "#31535e" }
                                        contentItem: Text { text: parent.text; color: root.cyan; font.pixelSize: 11 }
                                    }
                                    Button {
                                        text: "Clear"; visible: root.youtubeLrcPath !== ""; onClicked: root.youtubeLrcPath = ""
                                        background: Rectangle { radius: 9; color: "#1c3038"; border.color: "#31535e" }
                                        contentItem: Text { text: parent.text; color: root.cyan; font.pixelSize: 11 }
                                    }
                                }
                            }
                            CheckBox {
                                id: forceFresh
                                visible: root.sourceIndex !== 1 && root.sourceIndex !== 4
                                text: "Redo the lyrics lookup and alignment (ignore what is saved)"
                                contentItem: Text { leftPadding: forceFresh.indicator.width + 8; text: forceFresh.text; color: root.muted; font.pixelSize: 10; verticalAlignment: Text.AlignVCenter }
                            }
                            Text { text: root.sourceIndex === 4 ? "Reuses the saved lyrics and timing, so only the video render runs. Pick a new style or seed below." : root.sourceIndex === 3 ? "YouTube uses LRCLIB line lyrics, aligns them to the downloaded audio, and displays lyrics in Roman letters." : (root.sourceIndex === 2 ? "Known lyrics are aligned to this audio and displayed in Roman letters." : "Automatic song lookup tries word-timed sources, then aligns LRCLIB lyrics when needed. Indic lyrics are displayed in Roman letters."); color: "#8886a5"; font.pixelSize: 10; wrapMode: Text.WordWrap; Layout.fillWidth: true }
                        }
                    }

                    Rectangle {
                        id: styleCard
                        property bool hovered: false
                        Layout.fillWidth: true; radius: 18; color: root.panel
                        border.color: hovered ? "#523353" : root.border
                        Behavior on border.color { ColorAnimation { duration: 220 } }
                        HoverHandler { onHoveredChanged: styleCard.hovered = hovered }
                        implicitHeight: styleContent.implicitHeight + 32
                        ColumnLayout { id: styleContent; anchors.fill: parent; anchors.margins: 18; spacing: 13
                            RowLayout { Layout.fillWidth: true
                                Rectangle { width: 25; height: 25; radius: 8; color: "#372338"; Text { anchors.centerIn: parent; text: "✧"; color: root.pink; font.pixelSize: 15 } }
                                Text { text: "02   VISUAL STYLE"; color: root.text; font.pixelSize: 11; font.bold: true; font.letterSpacing: 1 }
                                Item { Layout.fillWidth: true }
                                Text { text: "Seeded styles can be rerolled"; color: root.muted; font.pixelSize: 10 }
                            }
                            RowLayout { Layout.fillWidth: true; spacing: 9
                                ComboBox {
                                    id: styleMode; Layout.fillWidth: true
                                    model: ["Random edit style", "Choose an edit", "Saved template", "Classic preset"]
                                    contentItem: Text { leftPadding: 10; verticalAlignment: Text.AlignVCenter; text: styleMode.displayText; color: root.text; font.pixelSize: 11 }
                                    background: Rectangle { radius: 9; color: root.panelRaised; border.color: root.border }
                                    delegate: ItemDelegate {
                                        width: styleMode.width
                                        contentItem: Text { text: modelData; color: root.text; font.pixelSize: 11 }
                                        background: Rectangle { color: highlighted ? "#282644" : root.panelRaised }
                                    }
                                }
                                ComboBox {
                                    id: editStyle; Layout.fillWidth: true; visible: styleMode.currentIndex === 1; model: editStyles
                                    contentItem: Text { leftPadding: 10; verticalAlignment: Text.AlignVCenter; text: editStyle.displayText; color: root.text; font.pixelSize: 11 }
                                    background: Rectangle { radius: 9; color: root.panelRaised; border.color: root.border }
                                }
                                ComboBox {
                                    id: templateStyle; Layout.fillWidth: true; visible: styleMode.currentIndex === 2; model: backend.templateNames
                                    contentItem: Text { leftPadding: 10; verticalAlignment: Text.AlignVCenter; text: templateStyle.displayText; color: root.text; font.pixelSize: 11 }
                                    background: Rectangle { radius: 9; color: root.panelRaised; border.color: root.border }
                                }
                                ComboBox {
                                    id: classicStyle; Layout.fillWidth: true; visible: styleMode.currentIndex === 3; model: presets
                                    contentItem: Text { leftPadding: 10; verticalAlignment: Text.AlignVCenter; text: classicStyle.displayText; color: root.text; font.pixelSize: 11 }
                                    background: Rectangle { radius: 9; color: root.panelRaised; border.color: root.border }
                                }
                                TextField { id: seedField; Layout.preferredWidth: 125; placeholderText: "Seed (optional)"; visible: styleMode.currentIndex < 2; palette.text: root.text; palette.placeholderText: "#696985"; background: Rectangle { radius: 9; color: root.panelRaised; border.color: root.border } }
                            }
                            RowLayout {
                                Layout.fillWidth: true
                                spacing: 14
                                visible: styleMode.currentIndex !== 2
                                Rectangle {
                                    Layout.preferredWidth: 174
                                    Layout.preferredHeight: 98
                                    radius: 10
                                    color: "#090914"
                                    border.color: root.border
                                    clip: true
                                    Image {
                                        anchors.fill: parent
                                        source: root.selectedPreviewSource
                                        fillMode: Image.PreserveAspectCrop
                                        asynchronous: true
                                        cache: true
                                    }
                                }
                                ColumnLayout {
                                    Layout.fillWidth: true
                                    spacing: 8
                                    Text { text: root.selectedPreviewName; color: root.text; font.pixelSize: 13; font.bold: true }
                                    Text {
                                        Layout.fillWidth: true
                                        text: "Representative landscape frame. The actual video animates continuously."
                                        color: root.muted; font.pixelSize: 10; wrapMode: Text.WordWrap
                                    }
                                    Button {
                                        text: "COMPARE ALL STYLES"
                                        onClicked: styleGallery.open()
                                        background: Rectangle { radius: 9; color: "#282442"; border.color: "#4b3972" }
                                        contentItem: Text {
                                            text: parent.text; color: root.violet; font.pixelSize: 10; font.bold: true
                                            horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
                                        }
                                    }
                                }
                            }
                            RowLayout {
                                Layout.fillWidth: true
                                visible: styleMode.currentIndex === 2
                                Text { Layout.fillWidth: true; text: "Choose a saved template, or browse the built-in style gallery."; color: root.muted; font.pixelSize: 10; wrapMode: Text.WordWrap }
                                Button {
                                    text: "STYLE GALLERY"
                                    onClicked: styleGallery.open()
                                    background: Rectangle { radius: 9; color: "#282442"; border.color: "#4b3972" }
                                    contentItem: Text { text: parent.text; color: root.violet; font.pixelSize: 10; font.bold: true; horizontalAlignment: Text.AlignHCenter }
                                }
                            }
                            RowLayout {
                                Layout.fillWidth: true
                                Text { text: "SECTION EXTRAS"; color: root.muted; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1 }
                                Item { Layout.fillWidth: true }
                                ComboBox {
                                    id: fxMode
                                    Layout.preferredWidth: 205
                                    model: ["Random extras per section", "Manual extras"]
                                    contentItem: Text { leftPadding: 10; verticalAlignment: Text.AlignVCenter; text: fxMode.displayText; color: root.text; font.pixelSize: 10 }
                                    background: Rectangle { radius: 9; color: root.panelRaised; border.color: root.border }
                                    delegate: ItemDelegate {
                                        width: fxMode.width
                                        contentItem: Text { text: modelData; color: root.text; font.pixelSize: 10 }
                                        background: Rectangle { color: highlighted ? "#282644" : root.panelRaised }
                                    }
                                }
                            }
                            Text {
                                Layout.fillWidth: true
                                visible: fxMode.currentIndex === 1
                                text: styleMode.currentIndex === 3
                                      ? "Choose a seeded edit style to use manual extras. Classic presets use the legacy renderer."
                                      : "Manual picks apply across sections; leave a control on Random to keep that effect randomized. These controls work with edit styles and saved edit templates."
                                color: root.amber; font.pixelSize: 9; wrapMode: Text.WordWrap
                            }
                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 9
                                visible: fxMode.currentIndex === 1 && styleMode.currentIndex !== 3
                                FxSection {
                                    Layout.fillWidth: true
                                    title: "Color, bursts & word accents"
                                    choices: root.colorFxChoices
                                    onChoiceMade: (key, value) => root.setFxChoice(key, value)
                                }
                                FxSection {
                                    Layout.fillWidth: true
                                    title: "Pen, particles & atmosphere"
                                    choices: root.atmosphereFxChoices
                                    onChoiceMade: (key, value) => root.setFxChoice(key, value)
                                }
                                FxSection {
                                    Layout.fillWidth: true
                                    title: "Typography & word exits"
                                    choices: root.typeFxChoices
                                    onChoiceMade: (key, value) => root.setFxChoice(key, value)
                                }
                                FxSection {
                                    Layout.fillWidth: true
                                    title: "Transitions, timing & camera"
                                    choices: root.timingFxChoices
                                    onChoiceMade: (key, value) => root.setFxChoice(key, value)
                                }
                            }
                            Rectangle { Layout.fillWidth: true; height: 1; color: "#25253c" }
                            RowLayout { Layout.fillWidth: true; spacing: 9
                                TextField { id: projectName; Layout.fillWidth: true; placeholderText: "Project name"; text: songTitle.text; palette.text: root.text; palette.placeholderText: "#696985"; background: Rectangle { radius: 9; color: root.panelRaised; border.color: root.border } }
                                Text { text: "Width"; color: root.muted; font.pixelSize: 9 }
                                TextField { id: widthField; Layout.preferredWidth: 76; text: "1920"; placeholderText: "Width"; inputMethodHints: Qt.ImhDigitsOnly; palette.text: root.text; background: Rectangle { radius: 9; color: root.panelRaised; border.color: root.border } }
                                Text { text: "×"; color: root.muted }
                                Text { text: "Height"; color: root.muted; font.pixelSize: 9 }
                                TextField { id: heightField; Layout.preferredWidth: 76; text: "1080"; placeholderText: "Height"; inputMethodHints: Qt.ImhDigitsOnly; palette.text: root.text; background: Rectangle { radius: 9; color: root.panelRaised; border.color: root.border } }
                                TextField { id: fpsField; Layout.preferredWidth: 76; text: "30"; placeholderText: "FPS"; inputMethodHints: Qt.ImhDigitsOnly; palette.text: root.text; background: Rectangle { radius: 9; color: root.panelRaised; border.color: root.border } }
                            }
                            RowLayout { Layout.fillWidth: true; spacing: 8
                                Text { text: "Chromium workers"; color: root.muted; font.pixelSize: 9 }
                                SpinBox {
                                    id: workersSpin
                                    from: 1; to: 10; value: 1; editable: true
                                    Layout.preferredWidth: 94
                                    contentItem: TextInput {
                                        text: workersSpin.displayText
                                        color: root.text; font.pixelSize: 10
                                        horizontalAlignment: Qt.AlignHCenter
                                        verticalAlignment: Qt.AlignVCenter
                                        readOnly: !workersSpin.editable
                                        validator: workersSpin.validator
                                        inputMethodHints: Qt.ImhDigitsOnly
                                    }
                                    background: Rectangle { radius: 8; color: root.panelRaised; border.color: root.border }
                                }
                                Text { text: "1–10 independent Chromium windows"; color: root.muted; font.pixelSize: 9 }
                            }
                        }
                    }

                    Rectangle {
                        Layout.fillWidth: true; radius: 16; color: "#11111f"; border.color: "#292940"
                        implicitHeight: root.showLog ? 222 : 88
                        ColumnLayout {
                            id: progressColumn
                            anchors.fill: parent; anchors.margins: 12; spacing: 9
                            RowLayout { Layout.fillWidth: true; spacing: 9
                                Rectangle {
                                    id: activityDot
                                    width: 8; height: 8; radius: 4
                                    color: backend.busy ? root.amber : root.cyan
                                    SequentialAnimation on opacity {
                                        running: backend.busy
                                        loops: Animation.Infinite
                                        NumberAnimation { to: 0.35; duration: 550 }
                                        NumberAnimation { to: 1.0; duration: 550 }
                                    }
                                    onColorChanged: opacity = 1
                                }
                                Text { text: backend.progressStage; color: root.text; font.pixelSize: 10; font.bold: true }
                                Text { Layout.fillWidth: true; text: (backend.status === "Working…" || backend.status === "Something needs attention") && root.lastLog !== "" ? root.lastLog : backend.status; color: backend.status === "Something needs attention" ? "#ff8aac" : root.muted; font.pixelSize: 9; elide: Text.ElideRight }
                                Button {
                                    text: root.showLog ? "HIDE LOG" : "SHOW LOG"
                                    onClicked: root.showLog = !root.showLog
                                    background: Rectangle { radius: 8; color: "#20243a"; border.color: root.border }
                                    contentItem: Text { text: parent.text; color: root.muted; font.pixelSize: 8; font.bold: true; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                                }
                                Button {
                                    visible: backend.busy
                                    enabled: backend.status !== "Cancelling…"
                                    text: backend.paused ? "RESUME" : "PAUSE"
                                    onClicked: backend.paused ? backend.resumeWork() : backend.pauseWork()
                                    background: Rectangle { radius: 8; color: "#20243a"; border.color: root.violet }
                                    contentItem: Text { text: parent.text; color: root.violet; font.pixelSize: 9; font.bold: true; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                                }
                                Button {
                                    visible: backend.busy
                                    enabled: backend.status !== "Cancelling…"
                                    text: "CANCEL"
                                    onClicked: backend.cancelWork()
                                    background: Rectangle { radius: 8; color: "#351e2a"; border.color: "#9b405f" }
                                    contentItem: Text { text: parent.text; color: "#ff8aac"; font.pixelSize: 9; font.bold: true; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                                }
                                Button {
                                    visible: !backend.busy
                                    text: "RESUME PROJECT"
                                    onClicked: {
                                        root.lastLog = ""
                                        root.showLog = true
                                        backend.resumeProject(workersSpin.value)
                                    }
                                    background: Rectangle { radius: 8; color: "#18333a"; border.color: "#31535e" }
                                    contentItem: Text { text: parent.text; color: root.cyan; font.pixelSize: 8; font.bold: true; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                                }
                                Button {
                                    id: renderButton
                                    text: backend.busy ? "WORKING…" : "RENDER VIDEO  →"
                                    enabled: !backend.busy
                                    scale: hovered && enabled ? 1.035 : 1.0
                                    Behavior on scale { NumberAnimation { duration: 150; easing.type: Easing.OutCubic } }
                                    onClicked: {
                                        root.finishedPath = ""
                                        root.lastLog = ""
                                        root.showLog = true
                                        backend.start({
                                            source: ["lookup", "lrc", "audio", "youtube", "library"][root.sourceIndex],
                                            librarySong: backend.librarySongs.length > 0 && savedSongBox.currentIndex >= 0 ? backend.librarySongs[savedSongBox.currentIndex].name : "",
                                            forceFresh: forceFresh.checked,
                                            songTitle: songTitle.text, artist: artist.text,
                                            lrcPath: root.lrcPath, audioPath: root.audioPath,
                                            lyricsPath: root.lyricsPath, youtubeUrl: youtubeUrl.text,
                                            youtubeSongTitle: youtubeSongTitle.text, youtubeArtist: youtubeArtist.text, youtubeLrcPath: root.youtubeLrcPath,
                                            projectName: projectName.text, seed: seedField.text,
                                            styleMode: ["random", "edit", "template", "preset"][styleMode.currentIndex],
                                            editStyle: editStyle.currentText, template: templateStyle.currentText,
                                            preset: classicStyle.currentText, width: widthField.text,
                                            height: heightField.text, fps: fpsField.text,
                                            workers: workersSpin.value,
                                            fxMode: fxMode.currentIndex === 1 ? "manual" : "random",
                                            fxSelections: root.fxSelections
                                        })
                                    }
                                    background: Rectangle {
                                        radius: 10
                                        color: !renderButton.enabled ? "#373344" : renderButton.hovered ? "#8757f3" : "#713ee8"
                                        border.color: renderButton.enabled ? "#b58bff" : "#514c60"
                                        Behavior on color { ColorAnimation { duration: 160 } }
                                    }
                                    contentItem: Text { text: renderButton.text; color: "white"; font.pixelSize: 10; font.bold: true; font.letterSpacing: 0.7; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                                }
                            }
                            Rectangle {
                                id: progressTrack
                                Layout.fillWidth: true; height: 5; radius: 3
                                color: "#25253b"
                                visible: backend.busy || backend.progressValue > 0
                                Rectangle {
                                    id: progressFill
                                    height: parent.height; radius: 3
                                    width: backend.progressValue < 0 ? parent.width * 0.28 : parent.width * Math.max(0, Math.min(100, backend.progressValue)) / 100
                                    x: backend.progressValue < 0 ? (parent.width - width) * root.marqueePosition : 0
                                    gradient: Gradient {
                                        GradientStop { position: 0; color: root.cyan }
                                        GradientStop { position: 0.55; color: root.violet }
                                        GradientStop { position: 1; color: root.pink }
                                    }
                                    Behavior on width { NumberAnimation { duration: 220; easing.type: Easing.OutCubic } }
                                }
                            }
                            ScrollView {
                                id: logScroll
                                visible: root.showLog
                                Layout.fillWidth: true
                                Layout.preferredHeight: 120
                                clip: true
                                ScrollBar.vertical.policy: ScrollBar.AsNeeded
                                TextArea {
                                    width: logScroll.availableWidth
                                    height: Math.max(120, contentHeight + 12)
                                    text: backend.logText
                                    readOnly: true
                                    selectByMouse: true
                                    wrapMode: TextEdit.Wrap
                                    color: "#c5c5dd"
                                    font.family: "monospace"
                                    font.pixelSize: 9
                                    background: Rectangle { radius: 8; color: "#090914"; border.color: root.border }
                                    onTextChanged: cursorPosition = length
                                }
                            }
                        }
                    }
                    RowLayout { Layout.fillWidth: true; visible: root.finishedPath !== ""
                        Text { Layout.fillWidth: true; text: "Saved: " + root.finishedPath; color: root.cyan; font.pixelSize: 10; elide: Text.ElideMiddle }
                        Button {
                            text: "Watch video"; onClicked: { root.fromHistory = false; root.previewPath = root.finishedPath; videoPreview.open() }
                            background: Rectangle { radius: 8; color: "#18333a" }
                            contentItem: Text { text: parent.text; color: root.cyan; font.pixelSize: 10 }
                        }
                    }
                }
            }
        }
    }

    Connections {
        target: backend
        function onCompleted(path) {
            root.finishedPath = path
        }
        function onCancelled() {
            root.finishedPath = ""
        }
        function onFailed(message) {
            root.lastLog = message.split("\n\n")[0]
            errorDetails.text = message
            errorDialog.open()
        }
    }

    Dialog {
        id: errorDialog
        modal: true
        anchors.centerIn: Overlay.overlay
        width: Math.min(root.width - 60, 700)
        height: Math.min(root.height - 60, 460)
        title: "The video task stopped"
        standardButtons: Dialog.Close
        background: Rectangle { radius: 16; color: "#121222"; border.color: "#8c3b58" }
        contentItem: TextArea {
            id: errorDetails
            readOnly: true
            selectByMouse: true
            wrapMode: TextEdit.Wrap
            color: root.text
            textFormat: TextEdit.PlainText
            background: Rectangle { radius: 8; color: "#0b0b16" }
        }
    }

    Dialog {
        id: videoPreview
        modal: true
        anchors.centerIn: Overlay.overlay
        width: Math.min(root.width - 48, 980)
        height: Math.min(root.height - 48, 720)
        closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside
        title: "Watch your lyric video"
        onOpened: videoPlayer.play()
        onClosed: {
            videoPlayer.stop()
            if (!root.fromHistory && root.finishedPath !== "") templatePrompt.open()
            root.fromHistory = false
        }
        background: Rectangle { radius: 18; color: "#10101d"; border.color: "#45365e" }
        contentItem: ColumnLayout {
            spacing: 12
            Rectangle {
                Layout.fillWidth: true
                Layout.fillHeight: true
                radius: 12
                color: "black"
                clip: true
                VideoOutput { id: videoOutput; anchors.fill: parent; fillMode: VideoOutput.PreserveAspectFit }
                MediaPlayer {
                    id: videoPlayer
                    source: backend.fileUrl(root.previewPath)
                    videoOutput: videoOutput
                    audioOutput: AudioOutput {}
                    onErrorOccurred: function(error, errorString) { root.lastLog = errorString }
                }
            }
            RowLayout {
                Layout.fillWidth: true
                Button {
                    text: videoPlayer.playbackState === MediaPlayer.PlayingState ? "Pause" : "Play"
                    onClicked: videoPlayer.playbackState === MediaPlayer.PlayingState ? videoPlayer.pause() : videoPlayer.play()
                }
                Slider {
                    Layout.fillWidth: true
                    from: 0
                    to: Math.max(1, videoPlayer.duration)
                    value: videoPlayer.position
                    onMoved: videoPlayer.position = value
                }
                Text {
                    color: root.muted
                    font.pixelSize: 10
                    text: Math.floor(videoPlayer.position / 60000) + ":" +
                          ("0" + Math.floor((videoPlayer.position % 60000) / 1000)).slice(-2) + " / " +
                          Math.floor(videoPlayer.duration / 60000) + ":" +
                          ("0" + Math.floor((videoPlayer.duration % 60000) / 1000)).slice(-2)
                }
                Button {
                    text: "Done watching"
                    onClicked: videoPreview.close()
                    background: Rectangle { radius: 8; color: "#21333b"; border.color: "#31535e" }
                    contentItem: Text { text: parent.text; color: root.cyan; font.pixelSize: 10; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                }
            }
        }
    }

    Dialog {
        id: templatePrompt
        modal: true
        anchors.centerIn: Overlay.overlay
        width: 420
        title: "Save this style as a template?"
        standardButtons: Dialog.NoButton
        background: Rectangle { radius: 16; color: "#121222"; border.color: root.border }
        contentItem: ColumnLayout {
            spacing: 12
            Text {
                Layout.fillWidth: true
                text: "Save " + backend.currentStyleName + " so you can reuse its look later?"
                color: root.text
                wrapMode: Text.WordWrap
            }
            TextField {
                id: templateNameField
                Layout.fillWidth: true
                placeholderText: "Template name"
                palette.text: root.text
                palette.placeholderText: "#696985"
                background: Rectangle { radius: 9; color: root.panelRaised; border.color: root.border }
            }
            Text { id: templateStatus; Layout.fillWidth: true; color: root.cyan; font.pixelSize: 10; wrapMode: Text.WordWrap }
            RowLayout {
                Layout.alignment: Qt.AlignRight
                Button { text: "Not now"; onClicked: templatePrompt.close() }
                Button {
                    text: "Save template"
                    onClicked: {
                        const result = backend.saveTemplate(templateNameField.text)
                        templateStatus.text = result
                        if (result.startsWith("Saved template:")) {
                            root.lastLog = result
                            templatePrompt.close()
                        }
                    }
                }
            }
        }
        onOpened: {
            templateNameField.text = ""
            templateStatus.text = ""
        }
    }

    Dialog {
        id: deleteConfirm
        property string target: ""
        property string label: ""
        modal: true
        anchors.centerIn: Overlay.overlay
        width: 420
        title: "Delete this song?"
        standardButtons: Dialog.NoButton
        background: Rectangle { radius: 16; color: "#121222"; border.color: "#8c3b58" }
        contentItem: ColumnLayout {
            spacing: 12
            Text { Layout.fillWidth: true; wrapMode: Text.WordWrap; color: root.text; text: "This removes " + deleteConfirm.label + " and its saved lyrics, audio and every video rendered from it. It cannot be undone." }
            RowLayout {
                Layout.alignment: Qt.AlignRight
                Button { text: "Keep it"; onClicked: deleteConfirm.close() }
                Button { text: "Delete"; onClicked: { backend.deleteSong(deleteConfirm.target); deleteConfirm.close() } }
            }
        }
    }

    Dialog {
        id: historyDialog
        modal: true
        focus: true
        x: (root.width - width) / 2
        y: (root.height - height) / 2
        width: Math.min(root.width - 36, 860)
        height: Math.min(root.height - 36, 680)
        title: "History"
        standardButtons: Dialog.Close
        onOpened: backend.refreshHistory()
        background: Rectangle { radius: 16; color: "#10101d"; border.color: root.border }
        contentItem: ColumnLayout {
            spacing: 8
            Text {
                Layout.fillWidth: true
                visible: backend.historySongs.length === 0
                wrapMode: Text.WordWrap
                color: root.muted
                font.pixelSize: 12
                text: "Nothing here yet. Every song you make a video for is saved with its lyrics, audio and renders, so a new edit never repeats the slow steps."
            }
            ListView {
                id: historyList
                Layout.fillWidth: true
                Layout.fillHeight: true
                clip: true
                spacing: 10
                model: backend.historySongs
                boundsBehavior: Flickable.StopAtBounds
                ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }
                delegate: Rectangle {
                    width: historyList.width - 12
                    height: songColumn.implicitHeight + 24
                    radius: 12
                    color: "#19192d"
                    border.color: root.border
                    ColumnLayout {
                        id: songColumn
                        anchors.left: parent.left
                        anchors.right: parent.right
                        anchors.top: parent.top
                        anchors.margins: 12
                        spacing: 8
                        RowLayout {
                            Layout.fillWidth: true
                            spacing: 8
                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 2
                                Text { Layout.fillWidth: true; text: modelData.label; color: root.text; font.pixelSize: 13; font.bold: true; elide: Text.ElideRight }
                                Text {
                                    Layout.fillWidth: true
                                    color: root.muted
                                    font.pixelSize: 9
                                    elide: Text.ElideRight
                                    text: modelData.updated + (modelData.hasAudio ? "  ·  audio saved" : "") + (modelData.source !== "" ? "  ·  lyrics: " + modelData.source : "")
                                }
                            }
                            Button {
                                visible: modelData.hasLyrics
                                text: "NEW EDIT"
                                onClicked: root.useSavedSong(modelData.name)
                                background: Rectangle { radius: 8; color: "#282442"; border.color: "#4b3972" }
                                contentItem: Text { text: parent.text; color: root.violet; font.pixelSize: 9; font.bold: true; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                            }
                            Button {
                                text: "FOLDER"
                                onClicked: backend.openFolder(modelData.folder)
                                background: Rectangle { radius: 8; color: "#18333a"; border.color: "#31535e" }
                                contentItem: Text { text: parent.text; color: root.cyan; font.pixelSize: 9; font.bold: true; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                            }
                            Button {
                                enabled: !backend.busy
                                text: "DELETE"
                                onClicked: { deleteConfirm.target = modelData.name; deleteConfirm.label = modelData.label; deleteConfirm.open() }
                                background: Rectangle { radius: 8; color: "#351e2a"; border.color: "#9b405f" }
                                contentItem: Text { text: parent.text; color: "#ff8aac"; font.pixelSize: 9; font.bold: true; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                            }
                        }
                        Text {
                            visible: modelData.renders.length === 0
                            text: "No videos rendered from this song yet."
                            color: root.muted
                            font.pixelSize: 10
                        }
                        Repeater {
                            model: modelData.renders
                            delegate: Rectangle {
                                Layout.fillWidth: true
                                height: 40
                                radius: 8
                                color: "#141426"
                                RowLayout {
                                    anchors.fill: parent
                                    anchors.leftMargin: 10
                                    anchors.rightMargin: 8
                                    spacing: 8
                                    Text { Layout.fillWidth: true; color: root.text; font.pixelSize: 11; elide: Text.ElideRight; text: modelData.styleName + (modelData.seed !== "" ? "  ·  seed " + modelData.seed : "") }
                                    Text { color: root.muted; font.pixelSize: 9; text: modelData.date + (modelData.size !== "" ? "  ·  " + modelData.size : "") + (modelData.exists ? "" : "  ·  not rendered") }
                                    Button {
                                        visible: modelData.exists
                                        text: "WATCH"
                                        onClicked: { root.previewPath = modelData.output; root.fromHistory = true; historyDialog.close(); videoPreview.open() }
                                        background: Rectangle { radius: 7; color: "#18333a"; border.color: "#31535e" }
                                        contentItem: Text { text: parent.text; color: root.cyan; font.pixelSize: 9; font.bold: true; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                                    }
                                    Button {
                                        enabled: !backend.busy
                                        text: modelData.exists ? "RE-RENDER" : "RENDER"
                                        onClicked: {
                                            root.finishedPath = ""
                                            root.lastLog = ""
                                            root.showLog = true
                                            historyDialog.close()
                                            backend.start({ resumeProject: modelData.project, workers: workersSpin.value })
                                        }
                                        background: Rectangle { radius: 7; color: "#282442"; border.color: "#4b3972" }
                                        contentItem: Text { text: parent.text; color: root.violet; font.pixelSize: 9; font.bold: true; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    Dialog {
        id: styleGallery
        modal: true
        focus: true
        x: (root.width - width) / 2
        y: (root.height - height) / 2
        width: Math.min(root.width - 36, 820)
        height: Math.min(root.height - 36, 650)
        title: "Built-in style gallery"
        standardButtons: Dialog.Close
        background: Rectangle { radius: 16; color: "#10101d"; border.color: root.border }
        contentItem: GridView {
            id: previewGrid
            clip: true
            cellWidth: 190
            cellHeight: 164
            model: backend.stylePreviews
            boundsBehavior: Flickable.StopAtBounds
            ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }
            delegate: Item {
                width: previewGrid.cellWidth
                height: previewGrid.cellHeight
                Rectangle {
                    anchors.fill: parent
                    anchors.margins: 6
                    radius: 11
                    color: "#19192d"
                    border.color: root.border
                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: 8
                        spacing: 5
                        Image {
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            Layout.preferredHeight: 102
                            source: modelData.source
                            fillMode: Image.PreserveAspectFit
                            asynchronous: true
                            cache: true
                        }
                        Text {
                            Layout.fillWidth: true
                            text: modelData.name
                            color: root.text
                            font.pixelSize: 10
                            font.bold: true
                            elide: Text.ElideRight
                            horizontalAlignment: Text.AlignHCenter
                        }
                        Text {
                            Layout.fillWidth: true
                            text: modelData.kind === "edit" ? "EDIT STYLE" : "CLASSIC PRESET"
                            color: modelData.kind === "edit" ? root.violet : root.cyan
                            font.pixelSize: 8
                            font.bold: true
                            horizontalAlignment: Text.AlignHCenter
                        }
                    }
                }
                MouseArea {
                    anchors.fill: parent
                    cursorShape: Qt.PointingHandCursor
                    onClicked: {
                        if (modelData.kind === "edit") {
                            styleMode.currentIndex = 1
                            for (let i = 0; i < editStyles.length; ++i)
                                if (editStyles[i] === modelData.name) editStyle.currentIndex = i
                        } else {
                            styleMode.currentIndex = 3
                            for (let i = 0; i < presets.length; ++i)
                                if (presets[i] === modelData.name) classicStyle.currentIndex = i
                        }
                        styleGallery.close()
                    }
                }
            }
        }
    }
}
