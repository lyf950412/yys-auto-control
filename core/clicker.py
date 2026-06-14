import time
import random
import math
import pyautogui

# 安全设置：移动到屏幕角落会触发 FailSafeException
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.05  # 每次操作后暂停


# ==================== 拟人化参数配置 ====================
# 移动轨迹贝塞尔曲线控制点偏移范围
BEZIER_OFFSET_RANGE = (60, 180)
# 移动总时长范围（秒）
MOVE_DURATION_RANGE = (0.25, 0.55)
# 移动中途微抖动次数
JITTER_COUNT_RANGE = (2, 5)
# 微抖动偏移范围（px）
JITTER_OFFSET_RANGE = (1, 4)
# 移动到目标后、点击前的停顿（秒）
PRE_CLICK_DELAY_RANGE = (0.05, 0.20)
# 点击按下到释放的间隔（秒）
CLICK_HOLD_RANGE = (0.03, 0.12)
# 点击后停顿（秒）
POST_CLICK_DELAY_RANGE = (0.05, 0.15)
# 目标位置额外随机偏移范围（px），在传入坐标基础上叠加
TARGET_OFFSET_RANGE = (-5, 5)
# 移动步数（越多越平滑）
MOVE_STEPS = 20


def _bezier_point(p0, p1, p2, p3, t):
    """三次贝塞尔曲线上的点"""
    u = 1 - t
    x = u**3 * p0[0] + 3 * u**2 * t * p1[0] + 3 * u * t**2 * p2[0] + t**3 * p3[0]
    y = u**3 * p0[1] + 3 * u**2 * t * p1[1] + 3 * u * t**2 * p2[1] + t**3 * p3[1]
    return (x, y)


def _generate_bezier_path(start_x, start_y, end_x, end_y):
    """生成贝塞尔曲线移动路径，模拟人手自然弧线"""
    p0 = (start_x, start_y)
    p3 = (end_x, end_y)

    # 随机生成两个控制点，使曲线产生自然的弧度
    offset_range = BEZIER_OFFSET_RANGE
    p1 = (
        start_x + random.randint(-offset_range[1], offset_range[1]),
        start_y + random.randint(-offset_range[1], offset_range[1]),
    )
    p2 = (
        end_x + random.randint(-offset_range[1], offset_range[1]),
        end_y + random.randint(-offset_range[1], offset_range[1]),
    )

    points = []
    for i in range(MOVE_STEPS + 1):
        t = i / MOVE_STEPS
        points.append(_bezier_point(p0, p1, p2, p3, t))
    return points


def _humanized_move_to(target_x, target_y):
    """
    拟人化移动鼠标到目标位置
    - 使用贝塞尔曲线路径（弧形移动）
    - 中途加入随机微抖动
    - 速度有缓入缓出效果
    """
    start_x, start_y = pyautogui.position()

    # 如果已经在目标附近（5px内），直接跳过
    if abs(start_x - target_x) <= 3 and abs(start_y - target_y) <= 3:
        return

    # 生成贝塞尔路径
    path = _generate_bezier_path(start_x, start_y, target_x, target_y)

    # 总移动时长
    total_duration = random.uniform(*MOVE_DURATION_RANGE)
    step_delay = total_duration / len(path)

    # 决定哪些步加入抖动
    jitter_count = random.randint(*JITTER_COUNT_RANGE)
    jitter_indices = sorted(random.sample(range(1, len(path) - 1), min(jitter_count, len(path) - 2)))

    jitter_set = set(jitter_indices)

    for i, (px, py) in enumerate(path):
        # 缓入缓出：开头和结尾稍慢
        t = i / len(path)
        if t < 0.15 or t > 0.85:
            delay = step_delay * random.uniform(1.2, 1.8)
        else:
            delay = step_delay * random.uniform(0.8, 1.2)

        # 中途微抖动
        if i in jitter_set:
            jx = px + random.randint(*JITTER_OFFSET_RANGE)
            jy = py + random.randint(*JITTER_OFFSET_RANGE)
            pyautogui.moveTo(jx, jy, duration=0)
            # 抖动后微微停顿
            time.sleep(random.uniform(0.005, 0.015))

        pyautogui.moveTo(px, py, duration=delay)


def _humanized_click():
    """拟人化点击：按下 -> 随机间隔 -> 释放"""
    time.sleep(random.uniform(*PRE_CLICK_DELAY_RANGE))
    pyautogui.mouseDown()
    time.sleep(random.uniform(*CLICK_HOLD_RANGE))
    pyautogui.mouseUp()
    time.sleep(random.uniform(*POST_CLICK_DELAY_RANGE))


def click_window_position(
    hwnd: int,
    offset_x: int,
    offset_y: int,
    humanized: bool = True,
):
    """
    点击窗口内指定偏移位置
    hwnd: 窗口句柄
    offset_x, offset_y: 相对于窗口左上角的偏移
    """
    import win32gui

    try:
        left, top, _, _ = win32gui.GetWindowRect(hwnd)
    except Exception:
        # 窗口句柄可能失效，尝试用 get_window_rect
        from utils.window import get_window_rect
        left, top, _, _ = get_window_rect(hwnd)

    target_x = left + offset_x
    target_y = top + offset_y

    if humanized:
        # 目标位置加入随机偏移
        target_x += random.randint(*TARGET_OFFSET_RANGE)
        target_y += random.randint(*TARGET_OFFSET_RANGE)
        # 拟人化移动
        _humanized_move_to(target_x, target_y)
        # 拟人化点击
        _humanized_click()
    else:
        pyautogui.moveTo(target_x, target_y, duration=0)
        pyautogui.click()


def click_screen_position(x: int, y: int, humanized: bool = True):
    """直接点击屏幕坐标"""
    if humanized:
        x += random.randint(*TARGET_OFFSET_RANGE)
        y += random.randint(*TARGET_OFFSET_RANGE)
        _humanized_move_to(x, y)
        _humanized_click()
    else:
        pyautogui.moveTo(x, y, duration=0)
        pyautogui.click()


def random_wait(base: float = 0.5, jitter: float = 0.3):
    """随机等待一段时间，模拟人类停顿"""
    time.sleep(base + random.uniform(0, jitter))
