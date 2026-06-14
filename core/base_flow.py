"""控制流程基类 - 提供窗口查找、模板匹配、点击等公共能力"""

import time
import signal
import os
import random
import cv2

from config import WINDOW_TITLES, MANUAL_WINDOW_TITLE, TEMPLATE_DIR
from core.clicker import click_window_position, random_wait
from utils.window import find_window_by_title
from utils.screenshot import capture_window, ensure_dir


class BaseFlow:
    """
    控制流程基类。
    子类需重写:
      - template_names: dict[str, str]  模板名 -> 文件名映射
      - match_threshold: float          匹配阈值
      - loop_interval: float            循环间隔
      - click_wait: float               点击后等待
      - flow_name: str                  流程名称（用于日志）
      - _run_loop_iteration()           单轮循环逻辑

    支持通过 **kwargs 在构造时覆盖类属性（来自 FLOW_REGISTRY.config）。
    """

    # ---- 子类必须重写的属性 ----
    template_names: dict  # {"key": "filename.png"}
    match_threshold: float = 0.8
    loop_interval: float = 5.0
    click_wait: float = 0.5
    flow_name: str = "Base"

    def __init__(self, **kwargs):
        # 应用外部配置覆盖
        for key, value in kwargs.items():
            setattr(self, key, value)

        self.running = True
        self.click_count = 0
        self._templates_cache = {}

        signal.signal(signal.SIGINT, self._signal_handler)

    # ==================== 信号处理 ====================

    def _signal_handler(self, signum, frame):
        print(f"\n[信号] 收到中断信号，正在停止 [{self.flow_name}]...")
        self.running = False

    # ==================== 窗口管理 ====================

    def _get_hwnd(self):
        hwnd = find_window_by_title(WINDOW_TITLES)
        if hwnd is None and MANUAL_WINDOW_TITLE:
            hwnd = find_window_by_title([MANUAL_WINDOW_TITLE])
        return hwnd

    # ==================== 模板管理 ====================

    def _load_template(self, key: str):
        if key not in self._templates_cache:
            filename = self.template_names.get(key)
            if filename:
                filepath = os.path.join(TEMPLATE_DIR, filename)
                if os.path.exists(filepath):
                    tpl = cv2.imread(filepath, cv2.IMREAD_COLOR)
                    if tpl is not None:
                        self._templates_cache[key] = tpl
                        return tpl
                print(f"[错误] 模板不存在: {filepath}")
                return None
            else:
                print(f"[错误] 未定义模板: {key}")
                return None
        return self._templates_cache[key]

    # ==================== 模板匹配 ====================

    def _match_in_region(self, screenshot, template, threshold):
        """返回 (found, rect_left, rect_top, rect_w, rect_h)"""
        h_s, w_s = screenshot.shape[:2]
        h_t, w_t = template.shape[:2]
        if h_t > h_s or w_t > w_s:
            return False, 0, 0, 0, 0

        result = cv2.matchTemplate(screenshot, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(result)

        if max_val >= threshold:
            return True, max_loc[0], max_loc[1], w_t, h_t
        return False, 0, 0, 0, 0

    def _match_template(self, template_key: str, threshold: float = None):
        """截屏 -> 匹配模板，返回 (found, rx, ry, rw, rh, screenshot)"""
        if threshold is None:
            threshold = self.match_threshold

        hwnd = self._get_hwnd()
        if hwnd is None:
            return False, 0, 0, 0, 0, None

        template = self._load_template(template_key)
        if template is None:
            return False, 0, 0, 0, 0, None

        screenshot = capture_window(hwnd)
        if screenshot.size == 0:
            return False, 0, 0, 0, 0, None

        found, rx, ry, rw, rh = self._match_in_region(screenshot, template, threshold)
        if not found:
            found, rx, ry, rw, rh = self._match_in_region(screenshot, template, 0.5)
        return found, rx, ry, rw, rh, screenshot

    # ==================== 置信度匹配（供 PageFlow 用） ====================

    def _match_confidence(self, screenshot, template_key, threshold: float = None):
        """单次匹配并返回 (found, max_val, rect_x, rect_y, rect_w, rect_h)"""
        if threshold is None:
            threshold = self.match_threshold

        template = self._load_template(template_key)
        if template is None:
            return False, 0.0, 0, 0, 0, 0

        h_s, w_s = screenshot.shape[:2]
        h_t, w_t = template.shape[:2]
        if h_t > h_s or w_t > w_s:
            return False, 0.0, 0, 0, 0, 0

        result = cv2.matchTemplate(screenshot, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(result)

        if max_val >= threshold:
            return True, max_val, max_loc[0], max_loc[1], w_t, h_t
        return False, max_val, 0, 0, 0, 0

    # ==================== 点击操作 ====================

    def _find_and_click(self, template_key: str, debug: bool = True) -> bool:
        """截屏 -> 模板匹配 -> 在匹配区域内随机取点点击"""
        found, rect_x, rect_y, rect_w, rect_h, screenshot = self._match_template(template_key)

        if not found:
            print(f"  [FAIL] 未匹配到 [{template_key}]")
            return False

        hwnd = self._get_hwnd()
        if hwnd is None:
            return False

        margin_w = max(1, rect_w // 10)
        margin_h = max(1, rect_h // 10)
        rand_x = rect_x + random.randint(margin_w, rect_w - margin_w)
        rand_y = rect_y + random.randint(margin_h, rect_h - margin_h)

        print(f"  [OK] 匹配 [{template_key}] -> ({rand_x},{rand_y})")

        if debug and screenshot is not None:
            self._save_debug(screenshot, rand_x, rand_y)

        click_window_position(hwnd, rand_x, rand_y)
        random_wait(self.click_wait)
        self.click_count += 1
        return True

    def _find_template(self, template_key: str, threshold: float = None) -> bool:
        """只检测模板是否存在，不点击"""
        found, _, _, _, _, _ = self._match_template(template_key, threshold)
        return found

    # ==================== 调试 ====================

    def _save_debug(self, screenshot, cx, cy):
        ensure_dir("debug")
        debug = screenshot.copy()
        cv2.circle(debug, (cx, cy), 10, (0, 0, 255), 3)
        cv2.circle(debug, (cx, cy), 3, (0, 255, 0), -1)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        cv2.imwrite(f"debug/click_{timestamp}.png", debug)

    # ==================== 等待工具 ====================

    def _wait(self, seconds: float):
        for _ in range(int(seconds * 2)):
            if not self.running:
                break
            time.sleep(0.5)

    # ==================== 流程入口 ====================

    def _print_header(self):
        print("\n" + "=" * 50)
        print(f"  阴阳师自动控制脚本 - [{self.flow_name}]")
        print("  按 Ctrl+C 停止")
        print("=" * 50 + "\n")

    def _print_footer(self):
        print(f"\n{'=' * 50}")
        print(f"  脚本已停止，共点击 {self.click_count} 次")
        print(f"{'=' * 50}")

    def run(self):
        self._print_header()
        while self.running:
            self._run_loop_iteration()
        self._print_footer()

    def _run_loop_iteration(self):
        raise NotImplementedError("子类必须实现 _run_loop_iteration()")


# ==================== 页面状态机流程基类 ====================

class PageFlow(BaseFlow):
    """
    基于页面检测的状态机流程。

    流程按 pages 列表定义的固定路径推进:
      - 每轮截屏 → 匹配所有页面模板 → 确定当前界面
      - 在当前界面的 "下一跳按钮" 上点击 → 推进到下一页面
      - 如果识别不到任何页面 → 尝试返回首页重新开始
      - 战斗页面自动等待，结算后回到循环点继续

    子类需定义:
      pages: list[dict]  页面序列，每项格式：
          {
              "name": str,          # 页面标识
              "desc": str,          # 中文描述（日志用）
              "detect": str|None,   # 检测此页面用的模板 key（None = 自动战斗页）
              "click": str|None,    # 点击以推进的模板 key
              "battle_next": bool,  # 点击后进入战斗
              "settle": bool,       # 结算页面，点击自身即可关闭
              "auto": bool,         # 自动等待页（不截图检测，只轮询）
          }
    """

    pages: list = []
    battle_check_interval: float = 2.0   # 战斗中轮询间隔
    battle_poll_template: str = "battle_win"  # 战斗中轮询检测的结算模板

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._in_battle = False
        self._current_page = None
        self._pages = list(self.pages)  # 拷贝，避免修改类属性

    # ==================== 页面检测 ====================

    def _detect_current_page(self):
        """
        截屏 → 对所有页面模板逐一匹配 → 返回置信度最高的页面 dict。
        无匹配返回 None。
        """
        hwnd = self._get_hwnd()
        if hwnd is None:
            return None

        screenshot = capture_window(hwnd)
        if screenshot.size == 0:
            return None

        best_page = None
        best_conf = 0.0

        for page in self._pages:
            detect_key = page.get("detect")
            if detect_key is None:
                continue  # 跳过战斗等无模板页面

            found, conf, _, _, _, _ = self._match_confidence(
                screenshot, detect_key, self.match_threshold
            )
            # 降低阈值再试
            if not found:
                found, conf, _, _, _, _ = self._match_confidence(
                    screenshot, detect_key, 0.5
                )

            if found and conf > best_conf:
                best_conf = conf
                best_page = page

        if best_page is None:
            return None

        print(f"  [定位] 置信度 {best_conf:.2f}")
        return best_page

    def _navigate_home(self):
        """
        迷路恢复：尝试返回首页。
        优先检测首页模板，找不到则尝试点击首页按钮。
        """
        print("[恢复] 未识别到当前界面，尝试返回首页...")
        for attempt in range(5):
            if not self.running:
                return False
            if self._find_template("home", threshold=0.5):
                print("[恢复] 已到达首页")
                self._wait(1.0)
                return True
            # 尝试点击 home 模板的位置（如果有的话）
            if self._find_and_click("home"):
                self._wait(2.0)
                continue
            self._wait(1.5)
        print("[警告] 无法返回首页，继续检测...")
        return False

    # ==================== 状态机主循环 ====================

    def _run_loop_iteration(self):
        # ---- 战斗中：只轮询结算页面 ----
        if self._in_battle:
            print("[战斗中] 等待战斗结束...")
            found = self._find_template(self.battle_poll_template, threshold=0.5)
            if found:
                self._in_battle = False
                print("[结算] 检测到结算界面！")
                # 点击结算关闭
                self._find_and_click(self.battle_poll_template)
                self._wait(3.0)
                return True
            # 还在战斗，等一会再查
            self._wait(self.battle_check_interval)
            return True

        # ---- 正常模式：检测当前页面 ----
        page = self._detect_current_page()

        if page is None:
            self._navigate_home()
            self._wait(2.0)
            return True

        self._current_page = page["name"]
        print(f"[页面] {page['desc']}")

        # ---- 结算页面：点击关闭即可 ----
        if page.get("settle"):
            self._find_and_click(page["detect"])
            print("[结算] 已关闭结算")
            self._wait(3.0)
            return True

        # ---- 自动战斗页面：设置标记后进入轮询 ----
        if page.get("auto"):
            self._in_battle = True
            print("[战斗] 自动战斗中，等待结算...")
            return True

        # ---- 普通页面：点击下一跳按钮推进 ----
        click_key = page.get("click")
        if click_key:
            self._find_and_click(click_key)
            if page.get("battle_next"):
                self._in_battle = True
                print("[战斗] 进入战斗...")
                return True
            print(f"[推进] {page['desc']} → 下一页面")
            self._wait(3.0)
            return True

        # 无操作的页面
        self._wait(2.0)
        return True
