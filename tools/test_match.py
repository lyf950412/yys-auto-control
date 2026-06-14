"""模板匹配测试工具
测试指定模板在当前窗口中的匹配效果
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import TEMPLATE_DIR, WINDOW_TITLES, MANUAL_WINDOW_TITLE, MATCH_THRESHOLD
from utils.window import find_window_by_title
from utils.screenshot import capture_window
from core.matcher import load_template, match_template


def test_match(template_name: str = None):
    """测试模板匹配"""
    print("=" * 50)
    print("  模板匹配测试工具")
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

    # 列出可用模板
    templates = [
        f for f in os.listdir(TEMPLATE_DIR) if f.endswith((".png", ".jpg"))
    ]
    if not templates:
        print("[错误] 模板目录为空，请先截取模板")
        return

    if template_name:
        if template_name in templates:
            templates = [template_name]
        else:
            print(f"[错误] 模板 '{template_name}' 不存在")
            print(f"可用模板: {templates}")
            return

    # 截图
    print("\n正在截图...")
    screenshot = capture_window(hwnd)
    if screenshot.size == 0:
        print("[错误] 截图失败")
        return

    # 测试每个模板
    for name in templates:
        print(f"\n测试模板: {name}")
        template = load_template(name)
        if template is None:
            continue

        found, offset = match_template(
            screenshot, template, threshold=MATCH_THRESHOLD, save_debug=True
        )
        if found:
            print(f"  [OK] 匹配成功！位置: {offset}")
        else:
            print(f"  [FAIL] 未匹配（阈值: {MATCH_THRESHOLD}）")

    print("\n调试截图已保存到 debug/ 目录")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="模板匹配测试")
    parser.add_argument("template", nargs="?", help="指定测试的模板文件名")
    args = parser.parse_args()

    test_match(args.template)
