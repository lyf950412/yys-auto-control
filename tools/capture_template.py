"""模板截取工具
在模拟器窗口上框选区域，保存为模板图片
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2
import numpy as np
from config import TEMPLATE_DIR, WINDOW_TITLES, MANUAL_WINDOW_TITLE
from utils.window import find_window_by_title, get_window_rect
from utils.screenshot import capture_window, ensure_dir


def capture_template():
    """交互式截取模板"""
    print("=" * 50)
    print("  模板截取工具")
    print("=" * 50)

    # 查找窗口
    hwnd = find_window_by_title(WINDOW_TITLES)
    if hwnd is None and MANUAL_WINDOW_TITLE:
        hwnd = find_window_by_title([MANUAL_WINDOW_TITLE])
    if hwnd is None:
        print("[错误] 未找到模拟器窗口")
        return

    import win32gui
    print(f"找到窗口: {win32gui.GetWindowText(hwnd)}")

    # 截取整个窗口
    screenshot = capture_window(hwnd)
    if screenshot.size == 0:
        print("[错误] 截图失败")
        return

    # 显示截图让用户框选
    print("\n请在弹出的窗口中用鼠标框选模板区域")
    print("操作: 拖拽鼠标框选 -> 按 SPACE 确认 -> 按 ESC 取消")

    roi = cv2.selectROI("选择模板区域 - SPACE确认 / ESC取消", screenshot, False)
    cv2.destroyAllWindows()

    x, y, w, h = roi
    if w == 0 or h == 0:
        print("[取消] 未选择有效区域")
        return

    # 裁剪模板
    template = screenshot[y : y + h, x : x + w]

    # 保存
    ensure_dir(TEMPLATE_DIR)
    name = input("\n模板名称 (不含扩展名): ").strip()
    if not name:
        print("[取消] 未输入名称")
        return

    filepath = os.path.join(TEMPLATE_DIR, f"{name}.png")
    cv2.imwrite(filepath, template)
    print(f"[完成] 模板已保存: {filepath}")
    print(f"  尺寸: {w}x{h}")


if __name__ == "__main__":
    capture_template()
