"""
自动突破流程 - 基于页面状态机的自动化

路径: 首页 → 探索页面 → 突破列表 → 挑战 → 战斗 → 结算 → 循环(突破列表→...→结束)

模板配置:
    config: {
        "home_template": "home.png",
        "exploration_entry_template": "exploration.png",
        "breakthrough_entry_template": "breakthrough_list.png",
        "challenge_entry_template": "breakthrough_challenge.png",
        "battle_win_template": "battle_win.png",
    }
"""

from core.base_flow import PageFlow


class BreakthroughFlow(PageFlow):
    """自动突破流程 — 页面状态机驱动"""

    flow_name = "自动突破"

    # ---- 模板文件映射（可通过 config 覆盖） ----
    home_template = "home.png"
    exploration_entry_template = "exploration_entry.png"
    breakthrough_entry_template = "breakthrough_entry.png"
    challenge_entry_template = "breakthrough_challenge.png"
    battle_win_template = "battle_win.png"

    match_threshold = 0.8
    loop_interval = 5.0
    click_wait = 0.5
    battle_check_interval = 2.0
    battle_poll_template = "battle_win"

    def __init__(self, **kwargs):
        self.template_names = {
            "home": self.home_template,
            "exploration_entry": self.exploration_entry_template,
            "breakthrough_entry": self.breakthrough_entry_template,
            "challenge_entry": self.challenge_entry_template,
            "battle_win": self.battle_win_template,
        }

        super().__init__(**kwargs)

        self.template_names = {
            "home": self.home_template,
            "exploration_entry": self.exploration_entry_template,
            "breakthrough_entry": self.breakthrough_entry_template,
            "challenge_entry": self.challenge_entry_template,
            "battle_win": self.battle_win_template,
        }

        # ---- 页面流程序列 ----
        self._pages = [
            {
                "name": "home",
                "desc": "游戏首页",
                "detect": "home",
                "click": "exploration_entry",
            },
            {
                "name": "exploration",
                "desc": "探索页面",
                "detect": "exploration_entry",
                "click": "breakthrough_entry",
            },
            {
                "name": "breakthrough_list",
                "desc": "突破列表",
                "detect": "breakthrough_entry",
                "click": "challenge_entry",
            },
            {
                "name": "challenge",
                "desc": "挑战确认",
                "detect": "challenge_entry",
                "click": "challenge_entry",    # 点击挑战进入战斗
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
                "click": "battle_win",
                "settle": True,
            },
        ]
