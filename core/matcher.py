import os
import cv2
import numpy as np

from config import TEMPLATE_DIR, MATCH_THRESHOLD


def load_template(name: str) -> np.ndarray | None:
    """加载模板图片"""
    filepath = os.path.join(TEMPLATE_DIR, name)
    if not os.path.exists(filepath):
        print(f"[警告] 模板文件不存在: {filepath}")
        return None
    template = cv2.imread(filepath, cv2.IMREAD_COLOR)
    if template is None:
        print(f"[警告] 无法读取模板: {filepath}")
        return None
    return template


def match_template(
    screenshot: np.ndarray,
    template: np.ndarray,
    threshold: float = MATCH_THRESHOLD,
    save_debug: bool = False,
) -> tuple[bool, tuple[int, int] | None]:
    """
    在截图中匹配模板
    返回 (是否找到, 模板中心坐标相对于截图左上角)
    """
    if screenshot.size == 0 or template.size == 0:
        return False, None

    # 如果模板比截图大，无法匹配
    h_s, w_s = screenshot.shape[:2]
    h_t, w_t = template.shape[:2]
    if h_t > h_s or w_t > w_s:
        print(f"[警告] 模板({w_t}x{h_t})大于截图({w_s}x{h_s})，无法匹配")
        return False, None

    result = cv2.matchTemplate(screenshot, template, cv2.TM_CCOEFF_NORMED)
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

    if max_val >= threshold:
        # 模板中心坐标
        center_x = max_loc[0] + w_t // 2
        center_y = max_loc[1] + h_t // 2

        if save_debug:
            _save_debug_match(screenshot, template, max_loc, max_val)

        return True, (center_x, center_y)

    return False, None


def _save_debug_match(
    screenshot: np.ndarray,
    template: np.ndarray,
    location: tuple[int, int],
    confidence: float,
):
    """保存调试用的匹配结果图"""
    from utils.screenshot import ensure_dir

    debug_dir = "debug"
    ensure_dir(debug_dir)

    h_t, w_t = template.shape[:2]
    debug_img = screenshot.copy()
    top_left = location
    bottom_right = (top_left[0] + w_t, top_left[1] + h_t)

    cv2.rectangle(debug_img, top_left, bottom_right, (0, 255, 0), 2)
    cv2.putText(
        debug_img,
        f"conf: {confidence:.2f}",
        (top_left[0], top_left[1] - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 255, 0),
        2,
    )

    import time

    timestamp = time.strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(debug_dir, f"match_debug_{timestamp}.png")
    cv2.imwrite(filepath, debug_img)


def list_templates() -> list[str]:
    """列出模板目录中所有可用的模板文件"""
    if not os.path.exists(TEMPLATE_DIR):
        return []
    return [
        f for f in os.listdir(TEMPLATE_DIR) if f.lower().endswith((".png", ".jpg"))
    ]
