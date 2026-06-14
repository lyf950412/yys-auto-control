"""
活动流程 - 基于页面状态机的自动化

路径: 首页 → 活动页面 → 挑战页面 → 战斗 → 结算 → 循环(挑战→战斗→结算)

通过 FLOW_REGISTRY.config 切换不同活动的模板文件:
    "config": {
        "home_template": "home.png",
        "activity_entry_template": "activity.png",
        "challenge_entry_template": "challenge.png",
        "battle_win_template": "battle_win.png",
    }
"""

from core.base_flow import PageFlow


class ActivityFlow(PageFlow):
    """活动自动化流程 — 页面状态机驱动"""

    flow_name = "自动活动"

    # ---- 模板文件映射（可通过 config 覆盖） ----
    home_template = "home.png"
    activity_entry_template = "activity.png"
    challenge_entry_template = "challenge_entry.png"
    battle_win_template = "battle_win.png"

    match_threshold = 0.8
    loop_interval = 5.0
    click_wait = 0.5
    battle_check_interval = 2.0       # 战斗中每 2 秒检测一次结算
    battle_poll_template = "battle_win"

    def __init__(self, **kwargs):
        # 先构建模板映射（让 super().__init__ 的 config 覆盖生效）
        self.template_names = {
            "home": self.home_template,
            "activity_entry": self.activity_entry_template,
            "challenge_entry": self.challenge_entry_template,
            "battle_win": self.battle_win_template,
        }

        super().__init__(**kwargs)

        # 根据（可能已覆盖的）配置重新构建 template_names
        self.template_names = {
            "home": self.home_template,
            "activity_entry": self.activity_entry_template,
            "challenge_entry": self.challenge_entry_template,
            "battle_win": self.battle_win_template,
        }

        # ---- 页面流程序列 ----
        # detect=None / auto=True = 战斗中（跳过检测，只轮询结算）
        # settle=True           = 结算页（点击自身模板关闭）
        # battle_next=True      = 点击后进入战斗
        self._pages = [
            {
                "name": "home",
                "desc": "游戏首页",
                "detect": "home",
                "click": "activity_entry",
            },
            {
                "name": "activity_entry",
                "desc": "活动页面",
                "detect": "activity_entry",
                "click": "challenge_entry",
            },
            {
                "name": "challenge_entry",
                "desc": "挑战列表",
                "detect": "challenge_entry",
                "click": "challenge_entry",      # 点击挑战按钮进入战斗
                "battle_next": True,
            },
            {
                "name": "battle",
                "desc": "战斗中",
                "detect": None,
                "click": None,
                "auto": True,
            },
            {
                "name": "settlement",
                "desc": "战斗结算",
                "detect": "battle_win",
                "click": "battle_win",            # 点击结算区域关闭
                "settle": True,
            },
        ]
