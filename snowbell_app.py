import os
import sys

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon, QPixmap
from PyQt5.QtWidgets import (
    QApplication,
    QCheckBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSlider,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)

from desktop_pet_ime import IMEPet
from preview_actions import ActionPreviewer


APP_NAME = "Snowbell"


class SnowbellControlCenter(QMainWindow):
    def __init__(self, project_path):
        super().__init__()
        self.project_path = project_path
        self.pet = None
        self.preview_window = None

        self.setWindowTitle(f"{APP_NAME} Control Center")
        self.setMinimumSize(1080, 680)
        self.resize(1180, 760)
        self.setWindowIcon(self.make_icon())
        self.init_ui()
        self.init_tray()

    def make_icon(self):
        pixmap = QPixmap(os.path.join(self.project_path, "final", "spritesheet.webp"))
        if pixmap.isNull():
            return QIcon()
        return QIcon(pixmap.copy(0, 0, 192, 208))

    def init_ui(self):
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)

        shell = QVBoxLayout(root)
        shell.setContentsMargins(30, 28, 30, 28)
        shell.setSpacing(22)

        header = QHBoxLayout()
        header.setSpacing(18)

        title_box = QVBoxLayout()
        title_box.setSpacing(6)
        eyebrow = QLabel("系统请求 // 伴随协议_V1.0")
        eyebrow.setObjectName("eyebrow")
        title = QLabel("SNOWBELL :: 核心枢纽")
        title.setObjectName("title")
        subtitle = QLabel("> 等待指令台输入 // 通讯链路已激活")
        subtitle.setObjectName("subtitle")
        title_box.addWidget(eyebrow)
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        header.addLayout(title_box)
        header.addStretch()

        self.status_label = QLabel("[ 系统待机 ]")
        self.status_label.setObjectName("statusPill")
        header.addWidget(self.status_label)
        shell.addLayout(header)

        grid = QGridLayout()
        grid.setHorizontalSpacing(18)
        grid.setVerticalSpacing(18)
        grid.setColumnStretch(0, 3)
        grid.setColumnStretch(1, 4)
        grid.setColumnStretch(2, 2)
        grid.setRowStretch(0, 3)
        grid.setRowStretch(1, 2)
        shell.addLayout(grid, 1)

        hero = self.panel()
        hero_layout = QVBoxLayout(hero)
        hero_layout.setContentsMargins(24, 22, 24, 22)
        hero_layout.setSpacing(18)
        hero_layout.addWidget(self.panel_title("LIVE SPRITE"))

        self.pet_preview = QLabel()
        self.pet_preview.setObjectName("petPreview")
        self.pet_preview.setAlignment(Qt.AlignCenter)
        sprite = QPixmap(os.path.join(self.project_path, "final", "spritesheet.webp")).copy(0, 0, 192, 208)
        self.pet_preview.setPixmap(sprite.scaled(260, 280, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        hero_layout.addWidget(self.pet_preview, 1)

        quick = QHBoxLayout()
        quick.setSpacing(12)
        self.launch_button = self.primary_button("Launch".upper())
        self.launch_button.clicked.connect(self.launch_pet)
        hide_button = self.secondary_button("Hide".upper())
        hide_button.clicked.connect(self.hide_pet)
        wave_button = self.secondary_button("Wave".upper())
        wave_button.clicked.connect(lambda: self.force_state("waving"))
        quick.addWidget(self.launch_button)
        quick.addWidget(hide_button)
        quick.addWidget(wave_button)
        hero_layout.addLayout(quick)
        grid.addWidget(hero, 0, 0, 2, 1)

        controls = self.panel()
        control_layout = QVBoxLayout(controls)
        control_layout.setContentsMargins(26, 24, 26, 24)
        control_layout.setSpacing(22)
        control_layout.addWidget(self.panel_title("运动核心参数"))

        self.scale_slider = self.slider(50, 180, 100)
        self.scale_slider.valueChanged.connect(self.update_scale)
        control_layout.addWidget(self.metric_row("投影缩放", self.scale_slider, "50% - 180%"))

        self.opacity_slider = self.slider(35, 100, 100)
        self.opacity_slider.valueChanged.connect(self.update_opacity)
        control_layout.addWidget(self.metric_row("不透明度", self.opacity_slider, "35% - 100%"))

        toggles = QHBoxLayout()
        toggles.setSpacing(16)
        self.lunch_check = self.check("午餐警报".upper(), True)
        self.lunch_check.stateChanged.connect(self.update_modes)
        self.offwork_check = self.check("下班跟随".upper(), True)
        self.offwork_check.stateChanged.connect(self.update_modes)
        toggles.addWidget(self.lunch_check)
        toggles.addWidget(self.offwork_check)
        toggles.addStretch()
        control_layout.addLayout(toggles)
        control_layout.addStretch()
        grid.addWidget(controls, 0, 1, 1, 2)

        states = self.panel()
        states_layout = QGridLayout(states)
        states_layout.setContentsMargins(26, 24, 26, 24)
        states_layout.setHorizontalSpacing(12)
        states_layout.setVerticalSpacing(12)
        states_layout.addWidget(self.panel_title("STATE MATRIX"), 0, 0, 1, 3)
        state_names = ["idle", "waiting", "running", "running-right", "running-left", "jumping", "waving", "review", "failed"]
        for i, state in enumerate(state_names):
            button = self.state_button(state.upper())
            button.clicked.connect(lambda checked=False, value=state: self.force_state(value))
            states_layout.addWidget(button, i // 3 + 1, i % 3)
        grid.addWidget(states, 1, 1)

        tools = self.panel()
        tools_layout = QVBoxLayout(tools)
        tools_layout.setContentsMargins(12, 12, 12, 12)
        tools_layout.setSpacing(14)
        tools_layout.addWidget(self.panel_title("系统级操作"))
        preview_button = self.secondary_button("全息动作预览")
        preview_button.clicked.connect(self.open_preview)
        quit_button = self.danger_button("断开链接 (退出)")
        quit_button.clicked.connect(QApplication.instance().quit)
        tools_layout.addWidget(preview_button)
        tools_layout.addWidget(quit_button)
        tools_layout.addStretch()
        grid.addWidget(tools, 1, 2)

        self.apply_style()

    def init_tray(self):
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return
        self.tray = QSystemTrayIcon(self.make_icon(), self)
        self.tray.setToolTip(APP_NAME)
        self.tray.activated.connect(self.on_tray_activated)
        self.tray.show()

    def on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            self.showNormal()
            self.raise_()
            self.activateWindow()

    def panel(self):
        frame = QFrame()
        frame.setObjectName("panel")
        return frame

    def panel_title(self, title):
        label = QLabel(title)
        label.setObjectName("panelTitle")
        return label

    def primary_button(self, text):
        button = QPushButton(text)
        button.setObjectName("primaryButton")
        button.setCursor(Qt.PointingHandCursor)
        return button

    def secondary_button(self, text):
        button = QPushButton(text)
        button.setObjectName("secondaryButton")
        button.setCursor(Qt.PointingHandCursor)
        return button

    def danger_button(self, text):
        button = QPushButton(text)
        button.setObjectName("dangerButton")
        button.setCursor(Qt.PointingHandCursor)
        return button

    def state_button(self, text):
        button = QPushButton(text)
        button.setObjectName("stateButton")
        button.setCursor(Qt.PointingHandCursor)
        return button

    def slider(self, minimum, maximum, value):
        slider = QSlider(Qt.Horizontal)
        slider.setRange(minimum, maximum)
        slider.setValue(value)
        slider.setCursor(Qt.PointingHandCursor)
        return slider

    def check(self, text, checked):
        box = QCheckBox(text)
        box.setChecked(checked)
        box.setCursor(Qt.PointingHandCursor)
        return box

    def metric_row(self, label_text, slider, hint):
        row = QFrame()
        row.setObjectName("metricRow")
        layout = QVBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        top = QHBoxLayout()
        label = QLabel(label_text)
        label.setObjectName("metricLabel")
        
        value_label = QLabel(f"{slider.value()}%")
        value_label.setObjectName("metricValue")
        value_label.setStyleSheet("color: #FFFFFF; font-size: 32px; font-weight: bold; margin-left: 12px; margin-right: 12px;")
        
        hint_label = QLabel(hint)
        hint_label.setObjectName("metricHint")
        
        top.addWidget(label)
        top.addWidget(value_label)
        top.addStretch()
        top.addWidget(hint_label)
        
        layout.addLayout(top)
        layout.addWidget(slider)

        slider.valueChanged.connect(lambda v: value_label.setText(f"{v}%"))

        return row

    def launch_pet(self):
        if self.pet is None:
            self.pet = IMEPet(self.project_path)
            self.update_scale(self.scale_slider.value())
            self.update_opacity(self.opacity_slider.value())
            self.update_modes()
        self.pet.show()
        self.pet.raise_()
        self.status_label.setText("[ SYS_ONLINE ]")

    def hide_pet(self):
        if self.pet:
            self.pet.hide()
        self.status_label.setText("[ SYS_STANDBY ]")

    def force_state(self, state):
        self.launch_pet()
        self.pet.change_state(state)
        self.pet.current_frame = 0
        self.pet.update_frame()

    def update_scale(self, value):
        if self.pet:
            self.pet.apply_scale(value / 100)

    def update_opacity(self, value):
        if self.pet:
            self.pet.setWindowOpacity(value / 100)

    def update_modes(self):
        if not self.pet:
            return
        self.pet.enable_lunch_mode = self.lunch_check.isChecked()
        self.pet.enable_offwork_mode = self.offwork_check.isChecked()

    def open_preview(self):
        if self.preview_window is None:
            self.preview_window = ActionPreviewer(self.project_path)
        self.preview_window.show()
        self.preview_window.raise_()
        self.preview_window.activateWindow()

    def closeEvent(self, event):
        QApplication.instance().quit()
        event.accept()

    def apply_style(self):
        self.setStyleSheet(
            """
            #root {
                background-color: #16161A;
                color: #F5F5F6;
                font-family: "Microsoft YaHei UI", "Microsoft YaHei", sans-serif;
            }
            #eyebrow {
                color: #5479E6;
                font-size: 32px;
                font-weight: bold;
                letter-spacing: 2px;
            }
            #title {
                color: #FFFFFF;
                font-size: 96px;
                font-weight: bold;
                background: transparent;
                border: none;
            }
            #subtitle {
                color: #90929E;
                font-size: 36px;
                background: transparent;
                border: none;
                padding: 0;
            }
            #statusPill {
                color: #F5F5F6;
                background-color: #22232A;
                border: 2px solid #2D2E36;
                border-radius: 16px;
                padding: 16px 36px;
                font-size: 32px;
                font-weight: bold;
            }
            #panel {
                background-color: #212227;
                border: 2px solid rgba(255, 255, 255, 0.05);
                border-radius: 24px;
            }
            #panelTitle {
                color: #F5F5F6;
                font-size: 36px;
                font-weight: bold;
                background: transparent;
                border: none;
                padding: 0;
            }
            #petPreview {
                background-color: #1A1B20;
                border: 2px solid rgba(255, 255, 255, 0.05);
                border-radius: 20px;
                min-height: 640px;
            }
            QPushButton {
                min-height: 96px;
                border-radius: 16px;
                font-size: 32px;
                font-weight: bold;
                padding: 0 40px;
                border: none;
            }
            #primaryButton {
                background-color: #5479E6;
                color: #FFFFFF;
            }
            #primaryButton:hover {
                background-color: #688AF0;
            }
            #secondaryButton, #stateButton {
                background-color: #292A30;
                color: #FFFFFF;
                border: 2px solid #3A3B40;
            }
            #secondaryButton:hover, #stateButton:hover {
                background-color: #363842;
                border: 2px solid #4A4D57;
            }
            #dangerButton {
                background-color: #292A30;
                color: #FF5A5A;
                border: 2px solid #3A3B40;
            }
            #dangerButton:hover {
                background-color: #3D2929;
                border: 2px solid #FF5A5A;
            }
            #metricLabel {
                color: #F5F5F6;
                font-size: 36px;
                font-weight: bold;
            }
            #metricHint {
                color: #90929E;
                font-size: 28px;
                font-weight: normal;
            }
            QCheckBox {
                color: #E2E2E5;
                font-size: 32px;
                spacing: 20px;
            }
            QCheckBox::indicator {
                width: 44px;
                height: 44px;
                border-radius: 8px;
                border: 3px solid #454754;
                background: #16161A;
            }
            QCheckBox::indicator:checked {
                background: #5479E6;
                border: 3px solid #5479E6;
                image: url(final/check.svg);
            }
            QSlider::groove:horizontal {
                height: 16px;
                background: #363842;
                border-radius: 8px;
            }
            QSlider::sub-page:horizontal {
                background: #5479E6;
                border-radius: 8px;
            }
            QSlider::handle:horizontal {
                width: 40px;
                height: 40px;
                margin: -12px 0;
                border-radius: 20px;
                background: #FFFFFF;
            }
            """
        )


def main():
    project_path = os.path.dirname(os.path.abspath(__file__))
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setQuitOnLastWindowClosed(False)
    window = SnowbellControlCenter(project_path)
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
