import ctypes
import datetime
import json
import os
import random
import sys
import time
from ctypes import wintypes

from PyQt5.QtCore import QRect, QSize, Qt, QTimer
from PyQt5.QtGui import QCursor, QPixmap
from PyQt5.QtWidgets import QApplication, QDesktopWidget, QLabel, QWidget


user32 = ctypes.windll.user32
imm32 = ctypes.windll.imm32


class GUITHREADINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("flags", wintypes.DWORD),
        ("hwndActive", wintypes.HWND),
        ("hwndFocus", wintypes.HWND),
        ("hwndCapture", wintypes.HWND),
        ("hwndMenuOwner", wintypes.HWND),
        ("hwndMoveSize", wintypes.HWND),
        ("hwndCaret", wintypes.HWND),
        ("rcCaret", wintypes.RECT),
    ]


def is_ready_to_input():
    """检测当前活动窗口是否有文本输入光标。"""
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return False

    tid = user32.GetWindowThreadProcessId(hwnd, None)
    gti = GUITHREADINFO()
    gti.cbSize = ctypes.sizeof(GUITHREADINFO)

    if user32.GetGUIThreadInfo(tid, ctypes.byref(gti)) and bool(gti.hwndCaret):
        return True

    try:
        import uiautomation as auto

        auto.SetGlobalSearchTimeout(0.1)
        control = auto.GetFocusedControl()
        if control and control.ControlTypeName == "EditControl":
            return bool(control.IsKeyboardFocusable and control.HasKeyboardFocus)
    except ImportError:
        pass
    except Exception:
        pass

    return False


def is_ime_chinese():
    """检测当前活动窗口的输入法是否处于中文输入状态。"""
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return False

    ime_hwnd = imm32.ImmGetDefaultIMEWnd(hwnd)
    if not ime_hwnd:
        return False

    # WM_IME_CONTROL = 0x0283, IMC_GETOPENSTATUS = 0x0005
    status = user32.SendMessageW(ime_hwnd, 0x0283, 0x0005, 0)
    return status != 0


class IMEPet(QWidget):
    def __init__(self, project_path):
        super().__init__()

        self.project_path = project_path
        self.config = self.load_config()
        self.state = "idle"
        self.current_frame = 0
        self.is_dragging = False

        self.last_key_time = 0
        self.is_jumping = False
        self.typing_timeout = 1.0

        self.is_lunch_mode = False
        self.lunch_vx = 30
        self.lunch_vy = 20

        self.is_offwork_mode = False
        self.offwork_phase = ""
        self.last_run_state = "running-right"
        self.enable_lunch_mode = True
        self.enable_offwork_mode = True
        self.scale = 1.0

        spritesheet_path = os.path.join(self.project_path, "final", "spritesheet.webp")
        self.spritesheet = QPixmap(spritesheet_path)

        self.init_ui()

        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self.update_animation)
        self.anim_timer.start(150)

        self.sensor_timer = QTimer(self)
        self.sensor_timer.timeout.connect(self.check_status)
        self.sensor_timer.start(200)

        try:
            from pynput import keyboard

            self.listener = keyboard.Listener(on_press=self.on_key_press)
            self.listener.start()
            self.has_keyboard_hook = True
        except ImportError:
            print("警告：未检测到 pynput，无法监听打字动作。请运行 pip install pynput")
            self.has_keyboard_hook = False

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
        self.base_size = QSize(atlas["cell_width"], atlas["cell_height"])
        self.apply_scale(self.scale)

        self.label = QLabel(self)
        self.label.resize(self.size())
        self.update_frame()
        self.show()

    def on_key_press(self, key):
        self.last_key_time = time.time()

    def check_status(self):
        current_time = datetime.datetime.now()

        if self.handle_lunch_mode(current_time):
            return

        if self.handle_offwork_mode(current_time):
            return

        if self.is_dragging or self.is_jumping:
            return

        now = time.time()
        is_typing = (now - self.last_key_time < self.typing_timeout) and self.has_keyboard_hook
        caret_visible = is_ready_to_input()

        if is_typing:
            new_state = "running" if is_ime_chinese() else "running-right"
        else:
            if self.state in ["running", "running-right"]:
                self.trigger_jump()
                return

            new_state = "waiting" if caret_visible else "idle"

        if new_state != self.state:
            self.change_state(new_state)

    def handle_lunch_mode(self, current_time):
        is_lunch = current_time.weekday() < 5 and current_time.hour == 12 and 0 <= current_time.minute < 15
        if not self.enable_lunch_mode:
            is_lunch = False

        if not is_lunch:
            if self.is_lunch_mode:
                self.is_lunch_mode = False
                self.anim_timer.setInterval(150)
                self.sensor_timer.setInterval(200)
                self.change_state("idle")
            return False

        if not self.is_lunch_mode:
            self.is_lunch_mode = True
            self.anim_timer.setInterval(40)
            self.sensor_timer.setInterval(40)

        screen_rect = QDesktopWidget().availableGeometry()
        pet_rect = self.geometry()

        new_x = pet_rect.x() + self.lunch_vx
        new_y = pet_rect.y() + self.lunch_vy

        if new_x <= 0 or new_x + pet_rect.width() >= screen_rect.width():
            self.lunch_vx = -self.lunch_vx
            self.lunch_vy = random.choice([-30, -20, 20, 30])
            new_x = max(0, min(new_x, screen_rect.width() - pet_rect.width()))

        if new_y <= 0 or new_y + pet_rect.height() >= screen_rect.height():
            self.lunch_vy = -self.lunch_vy
            self.lunch_vx = random.choice([-30, -20, 20, 30])
            new_y = max(0, min(new_y, screen_rect.height() - pet_rect.height()))

        self.move(new_x, new_y)
        self.change_state("running-right" if self.lunch_vx > 0 else "running-left")
        self.raise_()
        self.activateWindow()
        return True

    def handle_offwork_mode(self, current_time):
        is_offwork = current_time.weekday() < 5 and current_time.hour == 17 and 30 <= current_time.minute < 45
        if not self.enable_offwork_mode:
            is_offwork = False

        if not is_offwork:
            if self.is_offwork_mode:
                self.is_offwork_mode = False
                self.offwork_phase = ""
                self.anim_timer.setInterval(150)
                self.sensor_timer.setInterval(200)
                self.change_state("idle")
            return False

        if not self.is_offwork_mode:
            self.is_offwork_mode = True
            self.offwork_phase = "to_center"
            self.anim_timer.setInterval(60)
            self.sensor_timer.setInterval(30)

        screen_rect = QDesktopWidget().availableGeometry()
        pet_rect = self.geometry()

        if self.offwork_phase == "to_center":
            self.move_to_screen_center(screen_rect, pet_rect)
        elif self.offwork_phase == "follow_mouse" and not self.is_dragging:
            self.follow_mouse(pet_rect)

        return True

    def move_to_screen_center(self, screen_rect, pet_rect):
        center_x = (screen_rect.width() - pet_rect.width()) // 2
        center_y = (screen_rect.height() - pet_rect.height()) // 2
        dx = center_x - pet_rect.x()
        dy = center_y - pet_rect.y()
        dist = (dx**2 + dy**2) ** 0.5
        speed = 15

        if dist < speed:
            self.move(center_x, center_y)
            self.offwork_phase = "waving"
            self.change_state("waving")
            self.anim_timer.setInterval(150)
            QTimer.singleShot(6000, self.start_following_mouse)
            return

        self.move(int(pet_rect.x() + speed * dx / dist), int(pet_rect.y() + speed * dy / dist))
        self.change_state("running-right" if dx > 0 else "running-left")

    def follow_mouse(self, pet_rect):
        mouse_pos = QCursor.pos()
        dx = mouse_pos.x() - (pet_rect.x() + pet_rect.width() // 2)
        dy = mouse_pos.y() - (pet_rect.y() + pet_rect.height() // 2)
        dist = (dx**2 + dy**2) ** 0.5

        if self.state == "review" and dist < 80:
            return

        if dist < 55:
            self.change_state("review")
            if self.anim_timer.interval() != 150:
                self.anim_timer.setInterval(150)
            return

        if self.anim_timer.interval() != 90:
            self.anim_timer.setInterval(90)

        max_step = 14
        min_step = 2
        step = min(max_step, max(min_step, dist * 0.12))
        new_x = pet_rect.x() + dx / dist * step
        new_y = pet_rect.y() + dy / dist * step
        self.move(round(new_x), round(new_y))

        if dx > 18:
            self.last_run_state = "running-right"
        elif dx < -18:
            self.last_run_state = "running-left"
        self.change_state(self.last_run_state)

    def trigger_jump(self):
        self.is_jumping = True
        self.change_state("jumping")

        state_info = self.get_state_info("jumping")
        duration = state_info["frames"] * 150
        QTimer.singleShot(duration, self.finish_jump)

    def finish_jump(self):
        self.is_jumping = False
        self.change_state("idle")

    def start_following_mouse(self):
        if self.is_offwork_mode and self.offwork_phase == "waving":
            self.offwork_phase = "follow_mouse"

    def change_state(self, new_state):
        if self.state != new_state:
            self.state = new_state
            self.current_frame = 0

    def apply_scale(self, scale):
        self.scale = max(0.5, min(1.8, scale))
        if not hasattr(self, "base_size"):
            return

        size = QSize(int(self.base_size.width() * self.scale), int(self.base_size.height() * self.scale))
        self.resize(size)
        if hasattr(self, "label"):
            self.label.resize(size)
            self.update_frame()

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
        rect = QRect(self.current_frame * cell_w, state_info["row"] * cell_h, cell_w, cell_h)
        frame = self.spritesheet.copy(rect)
        if self.scale != 1.0:
            frame = frame.scaled(self.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.label.setPixmap(frame)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.is_dragging = True
            self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
            self.change_state("jumping")
            self.last_mouse_x = event.globalPos().x()
            self.anim_timer.setInterval(150)
            event.accept()

    def mouseMoveEvent(self, event):
        if self.is_dragging and event.buttons() & Qt.LeftButton:
            new_pos = event.globalPos()
            self.move(new_pos - self.drag_position)

            delta_x = new_pos.x() - self.last_mouse_x
            if delta_x > 2:
                self.change_state("running-right")
            elif delta_x < -2:
                self.change_state("running-left")

            self.last_mouse_x = new_pos.x()
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.is_dragging = False
            self.change_state("idle")
            self.anim_timer.setInterval(150)
            event.accept()


if __name__ == "__main__":
    project_path = os.path.dirname(os.path.abspath(__file__))
    app = QApplication(sys.argv)
    pet = IMEPet(project_path)
    sys.exit(app.exec_())
