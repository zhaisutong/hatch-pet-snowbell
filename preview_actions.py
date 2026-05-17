import json
import os
import sys

from PyQt5.QtCore import QRect, Qt, QTimer
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


class ActionPreviewer(QWidget):
    def __init__(self, project_path):
        super().__init__()
        self.project_path = project_path
        self.config = self.load_config()
        self.spritesheet = QPixmap(os.path.join(self.project_path, "final", "spritesheet.webp"))
        self.current_frames = {}
        self.labels = {}

        self.init_ui()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_all_animations)
        self.timer.start(150)

    def load_config(self):
        config_path = os.path.join(self.project_path, "pet_request.json")
        with open(config_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def init_ui(self):
        self.setWindowTitle("Snowbell 动作预览面板")
        self.resize(800, 600)
        self.setStyleSheet("background-color: #f0f0f0;")

        main_layout = QVBoxLayout(self)

        info_label = QLabel("以下是 Snowbell 所有可用动作的循环预览\n按 Esc 关闭窗口", self)
        info_label.setAlignment(Qt.AlignCenter)
        info_label.setStyleSheet("font-size: 16px; font-weight: bold; margin: 10px;")
        main_layout.addWidget(info_label)

        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        main_layout.addWidget(scroll)

        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll.setWidget(scroll_content)

        atlas = self.config["atlas"]
        self.cell_w = atlas["cell_width"]
        self.cell_h = atlas["cell_height"]

        for row_info in self.config["rows"]:
            state_name = row_info["state"]
            purpose = row_info["purpose"]
            self.current_frames[state_name] = 0

            item_widget = QWidget()
            item_widget.setStyleSheet("background-color: white; border-radius: 8px; margin: 5px; padding: 5px;")
            item_layout = QHBoxLayout(item_widget)

            anim_label = QLabel()
            anim_label.setFixedSize(self.cell_w, self.cell_h)
            self.labels[state_name] = anim_label
            item_layout.addWidget(anim_label)

            text_layout = QVBoxLayout()
            title_label = QLabel(f"状态：{state_name}")
            title_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #333;")

            desc_label = QLabel(f"说明：{purpose}")
            desc_label.setStyleSheet("font-size: 14px; color: #666;")
            desc_label.setWordWrap(True)

            text_layout.addWidget(title_label)
            text_layout.addWidget(desc_label)
            text_layout.addStretch()

            item_layout.addLayout(text_layout)
            item_layout.addStretch()

            scroll_layout.addWidget(item_widget)

        scroll_layout.addStretch()

    def update_all_animations(self):
        for row_info in self.config["rows"]:
            state_name = row_info["state"]
            frames_count = row_info["frames"]
            row_idx = row_info["row"]

            next_frame = (self.current_frames[state_name] + 1) % frames_count
            self.current_frames[state_name] = next_frame

            rect = QRect(next_frame * self.cell_w, row_idx * self.cell_h, self.cell_w, self.cell_h)
            self.labels[state_name].setPixmap(self.spritesheet.copy(rect))

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.close()


if __name__ == "__main__":
    project_path = os.path.dirname(os.path.abspath(__file__))
    app = QApplication(sys.argv)
    viewer = ActionPreviewer(project_path)
    viewer.show()
    sys.exit(app.exec_())
