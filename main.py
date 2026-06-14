"""阴阳师自动控制脚本 - 主入口

支持通过命令行参数选择不同控制流程:
  python main.py              # 运行默认流程 (battle)
  python main.py battle       # 运行战斗流程
  python main.py list         # 列出所有可用流程
  python main.py menu         # 交互式菜单选择
"""

import os
import sys

# 确保项目根目录在 path 中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import (
    WINDOW_TITLES,
    MANUAL_WINDOW_TITLE,
    TEMPLATE_DIR,
    FLOW_REGISTRY,
    DEFAULT_FLOW,
)
from utils.window import find_window_by_title, bring_window_to_front


def _import_class(class_path: str):
    """动态导入类，如 'flows.battle_flow.BattleFlow'"""
    module_path, class_name = class_path.rsplit(".", 1)
    import importlib
    module = importlib.import_module(module_path)
    return getattr(module, class_name)


def _check_window():
    """检查并激活模拟器窗口"""
    print("[初始化] 正在查找模拟器窗口...")
    hwnd = find_window_by_title(WINDOW_TITLES)

    if hwnd is None and MANUAL_WINDOW_TITLE:
        print(f"[初始化] 自动查找失败，尝试手动指定: {MANUAL_WINDOW_TITLE}")
        hwnd = find_window_by_title([MANUAL_WINDOW_TITLE])

    if hwnd is None:
        print("[错误] 未找到模拟器窗口！")
        print(f"  尝试的窗口标题: {WINDOW_TITLES}")
        print("  请确保模拟器已启动，或在 config.py 中设置 MANUAL_WINDOW_TITLE")
        sys.exit(1)

    import win32gui
    title = win32gui.GetWindowText(hwnd)
    print(f"[初始化] 找到窗口: {title} (句柄: {hwnd})")
    bring_window_to_front(hwnd)
    return hwnd


def _check_templates(flow_cls, flow_config: dict = None):
    """检查流程所需的模板文件是否存在（兼容 PageFlow 的 *_template 模式）"""
    flow_config = flow_config or {}

    # 从类属性 *_template 推断模板列表（PageFlow 模式）
    templates = {}
    for attr_name in dir(flow_cls):
        if attr_name.endswith("_template") and not attr_name.startswith("_"):
            key = attr_name.replace("_template", "")
            default_val = getattr(flow_cls, attr_name, None)
            if isinstance(default_val, str):
                filename = flow_config.get(attr_name, default_val)
                templates[key] = filename

    # 如果没有 *_template 属性，降级到 template_names
    if not templates and hasattr(flow_cls, "template_names"):
        templates = flow_cls.template_names

    if not templates:
        print("[初始化] 未配置模板，跳过检查")
        return True

    if not os.path.exists(TEMPLATE_DIR):
        os.makedirs(TEMPLATE_DIR)
        print(f"[初始化] 已创建模板目录: {TEMPLATE_DIR}")
        print(f"  需要的模板文件: {list(templates.values())}")
        return False

    missing = []
    for key, filename in templates.items():
        path = os.path.join(TEMPLATE_DIR, filename)
        if not os.path.exists(path):
            missing.append(filename)

    if missing:
        print(f"[警告] 以下模板文件缺失: {missing}")
        print("  请截取对应界面保存到 templates/ 目录")
        print("  部分功能将不可用，脚本仍会尝试运行")
    else:
        print("[初始化] 所有模板文件已就绪")
    return True


def show_flows():
    """列出所有可用流程"""
    print("\n可用的控制流程:")
    print("-" * 50)
    for key, info in FLOW_REGISTRY.items():
        marker = " (默认)" if key == DEFAULT_FLOW else ""
        print(f"  {key:<15} {info['description']}{marker}")
    print("-" * 50)
    print(f"使用方法: python main.py <流程名>")
    print(f"例如:     python main.py {DEFAULT_FLOW}\n")


def interactive_menu():
    """交互式菜单选择流程"""
    show_flows()
    while True:
        choice = input("请输入流程名称（直接回车=默认）: ").strip()
        if not choice:
            choice = DEFAULT_FLOW
        if choice in FLOW_REGISTRY:
            return choice
        print(f"[错误] 未找到流程 '{choice}'，请重新输入")


def run_flow(flow_name: str):
    """运行指定的流程"""
    if flow_name not in FLOW_REGISTRY:
        print(f"[错误] 未找到流程: {flow_name}")
        print(f"可用流程: {list(FLOW_REGISTRY.keys())}")
        print("使用 'python main.py list' 查看详情")
        sys.exit(1)

    flow_info = FLOW_REGISTRY[flow_name]

    # 1. 检查窗口
    _check_window()

    # 2. 导入流程类
    print(f"[初始化] 加载流程: {flow_name}")
    flow_cls = _import_class(flow_info["class"])

    # 3. 检查模板
    flow_config = flow_info.get("config", {})
    _check_templates(flow_cls, flow_config)

    # 4. 启动流程
    print(f"[启动] {flow_info['description']}")
    controller = flow_cls(**flow_config)
    controller.run()


def main():
    args = sys.argv[1:]

    if not args:
        # 无参数：运行默认流程
        run_flow(DEFAULT_FLOW)
    elif args[0] in ("list", "-l", "--list"):
        show_flows()
    elif args[0] in ("menu", "-m", "--menu"):
        flow_name = interactive_menu()
        run_flow(flow_name)
    elif args[0] in FLOW_REGISTRY:
        run_flow(args[0])
    else:
        print(f"[错误] 未知参数或流程: {args[0]}")
        show_flows()
        sys.exit(1)


if __name__ == "__main__":
    main()
