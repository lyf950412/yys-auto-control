import os
import time
import numpy as np
import cv2
from PIL import ImageGrab

from config import SCREENSHOT_DIR


def ensure_dir(path: str):
    """确保目录存在"""
    os.makedirs(path, exist_ok=True)


def capture_window(hwnd: int, save_debug: bool = False) -> np.ndarray:
    """
    截取指定窗口区域的截图
    返回 BGR 格式的 numpy 数组（供 opencv 使用）
    """
    import win32gui

    left, top, right, bottom = win32gui.GetWindowRect(hwnd)
    # 确保坐标合法
    if left >= right or top >= bottom:
        return np.array([])

    img = ImageGrab.grab(bbox=(left, top, right, bottom), all_screens=True)
    img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)

    if save_debug:
        ensure_dir(SCREENSHOT_DIR)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(SCREENSHOT_DIR, f"screenshot_{timestamp}.png")
        cv2.imwrite(filename, img_cv)

    return img_cv


def capture_screen_region(
    left: int, top: int, right: int, bottom: int
) -> np.ndarray:
    """截取屏幕指定区域"""
    img = ImageGrab.grab(bbox=(left, top, right, bottom), all_screens=True)
    return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
