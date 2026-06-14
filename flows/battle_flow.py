"""战斗流程 - 自动检测结算 -> 点击挑战 -> 循环"""

from core.base_flow import BaseFlow


class BattleFlow(BaseFlow):
    """战斗流程：检测战斗胜利结算 -> 点击挑战按钮 -> 循环"""

    # ---- 流程专属配置 ----
    flow_name = "自动战斗"
    template_names = {
        "challenge": "activity.png",       # 挑战按钮（activity图片范围）
        "battle_win": "battle_win.png",    # 战斗胜利结算界面
    }
    match_threshold = 0.8
    loop_interval = 5.0
    click_wait = 0.5

    def _run_loop_iteration(self):
        """单轮检测 + 点击"""

        # 1. 优先检测战斗胜利结算界面
        print("[检测] 正在检测战斗结算界面...")
        if self._find_and_click("battle_win"):
            print(f"  [结算] 战斗胜利! 已点击 {self.click_count} 次")
            print(f"  [等待 {self.loop_interval}s... 可按 Ctrl+C 停止]")
            self._wait(self.loop_interval)
            return True

        # 2. 未检测到结算界面，检测挑战按钮
        print("[检测] 未检测到结算界面，尝试查找挑战按钮...")
        if self._find_and_click("challenge"):
            print(f"  [挑战] 已点击 {self.click_count} 次")
        else:
            print(f"  [INFO] 本轮未匹配到任何目标")

        # 等待后进入下一轮
        print(f"  [等待 {self.loop_interval}s... 可按 Ctrl+C 停止]")
        self._wait(self.loop_interval)
        return True
