import json
import os
import sys

from PyQt5.QtCore import QRect, Qt, QTimer
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import QApplication, QLabel, QWidget


class DesktopPet(QWidget):
    def __init__(self, project_path):
        super().__init__()

        self.project_path = project_path
        self.config = self.load_config()
        self.state = "idle"
        self.current_frame = 0
        self.is_dragging = False

        spritesheet_path = os.path.join(self.project_path, "final", "spritesheet.webp")
        self.spritesheet = QPixmap(spritesheet_path)

        self.init_ui()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_animation)
        self.timer.start(150)

    def load_config(self):
        config_path = os.path.join(self.project_path, "pet_request.json")
        with open(config_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def get_state_info(self, state_name):
        for row in self.config["rows"]:
            if row["state"] == state_name:
                return row
        return None

    def init_ui(self):
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)

        atlas = self.config["atlas"]
        self.resize(atlas["cell_width"], atlas["cell_height"])

        self.label = QLabel(self)
        self.label.resize(atlas["cell_width"], atlas["cell_height"])

        self.update_frame()
        self.show()

    def update_animation(self):
        state_info = self.get_state_info(self.state)
        if state_info:
            self.current_frame = (self.current_frame + 1) % state_info["frames"]
            self.update_frame()

    def update_frame(self):
        state_info = self.get_state_info(self.state)
        if not state_info:
            return

        atlas = self.config["atlas"]
        cell_w = atlas["cell_width"]
        cell_h = atlas["cell_height"]
        row_idx = state_info["row"]
        col_idx = self.current_frame

        rect = QRect(col_idx * cell_w, row_idx * cell_h, cell_w, cell_h)
        self.label.setPixmap(self.spritesheet.copy(rect))

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.is_dragging = True
            self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
            self.state = "jumping"
            self.current_frame = 0
            event.accept()
        elif event.button() == Qt.RightButton:
            self.state = "waving"
            self.current_frame = 0
            QTimer.singleShot(2000, self.reset_to_idle)
            event.accept()

    def reset_to_idle(self):
        if not self.is_dragging:
            self.state = "idle"
            self.current_frame = 0

    def mouseMoveEvent(self, event):
        if self.is_dragging and event.buttons() & Qt.LeftButton:
            self.move(event.globalPos() - self.drag_position)
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.is_dragging = False
            self.state = "idle"
            self.current_frame = 0
            event.accept()


if __name__ == "__main__":
    project_path = os.path.dirname(os.path.abspath(__file__))

    app = QApplication(sys.argv)
    pet = DesktopPet(project_path)
    sys.exit(app.exec_())
