import ctypes
import time
from ctypes import wintypes

import uiautomation as auto


user32 = ctypes.windll.user32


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


def debug_focus():
    print("开始焦点检测调试（按 Ctrl+C 退出）...")
    print("请切换到浏览器或其他应用，并在输入框中点击让光标闪烁。")
    print("-" * 50)

    while True:
        try:
            hwnd = user32.GetForegroundWindow()
            if hwnd:
                length = user32.GetWindowTextLengthW(hwnd)
                buf = ctypes.create_unicode_buffer(length + 1)
                user32.GetWindowTextW(hwnd, buf, length + 1)
                window_title = buf.value
            else:
                window_title = "未知窗口"

            has_native_caret = False
            if hwnd:
                tid = user32.GetWindowThreadProcessId(hwnd, None)
                gti = GUITHREADINFO()
                gti.cbSize = ctypes.sizeof(GUITHREADINFO)
                if user32.GetGUIThreadInfo(tid, ctypes.byref(gti)):
                    has_native_caret = bool(gti.hwndCaret)

            auto.SetGlobalSearchTimeout(0.5)
            focused_control = auto.GetFocusedControl()

            ui_type = "None"
            ui_name = "None"
            is_keyboard_focusable = False

            if focused_control:
                ui_type = focused_control.ControlTypeName
                ui_name = focused_control.Name
                is_keyboard_focusable = focused_control.IsKeyboardFocusable

            print(
                f"窗口: [{window_title}] | 原生光标: {has_native_caret} | "
                f"UI 焦点类型: {ui_type} | 可键盘输入: {is_keyboard_focusable} | 元素名称: {ui_name}"
            )

        except Exception as e:
            print(f"检测出错: {e}")

        time.sleep(1.5)


if __name__ == "__main__":
    debug_focus()
