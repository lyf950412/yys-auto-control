# 配置文件
# 所有路径、阈值、坐标等可调参数集中管理

# ==================== 窗口配置 ====================
WINDOW_TITLES = [
    "MuMuNxDevice",
    "MuMu模拟器",
    "网易MuMu",
    "MuMu",
]

MANUAL_WINDOW_TITLE = None

# ==================== 模板匹配配置 ====================
TEMPLATE_DIR = "templates"

MATCH_THRESHOLD = 0.8

# ==================== 截图配置 ====================
SCREENSHOT_DIR = "screenshots"

# ==================== 默认配置（向后兼容） ====================
LOOP_INTERVAL = 5.0
CLICK_WAIT = 0.5
MAX_RETRY = 3

TEMPLATE_NAMES = {
    "challenge": "activity.png",
    "battle_win": "battle_win.png",
}

# ==================== 日志配置 ====================
LOG_DIR = "logs"
LOG_LEVEL = "INFO"

# ==================== 流程注册表 ====================
# 每个流程的 config 会通过 **kwargs 传给构造器，覆盖类的同名属性
FLOW_REGISTRY = {
    # ---- 自动活动 ----
    # 路径: 首页 → 活动页面 → 挑战 → 战斗 → 结算 → 循环
    "activity": {
        "class": "flows.activity_flow.ActivityFlow",
        "description": "自动活动（状态机）",
        "config": {
            # 换活动时替换以下模板文件即可：
            "activity_entry_template": "activity.png",
            "challenge_entry_template": "challenge_entry.png",
            "home_template": "home.png",
            "battle_win_template": "battle_win.png",
        },
    },
    # ---- 自动突破 ----
    # 路径: 首页 → 探索 → 突破列表 → 挑战 → 战斗 → 结算 → 循环
    "breakthrough": {
        "class": "flows.breakthrough_flow.BreakthroughFlow",
        "description": "自动突破（状态机）",
        "config": {
            "home_template": "home.png",
            "exploration_entry_template": "exploration_entry.png",
            "breakthrough_entry_template": "breakthrough_entry.png",
            "challenge_entry_template": "breakthrough_challenge.png",
            "battle_win_template": "battle_win.png",
        },
    },
    # ---- 自动战斗（旧版，简洁模式） ----
    "battle": {
        "class": "flows.battle_flow.BattleFlow",
        "description": "自动战斗：检测结算 → 点击挑战 → 循环",
    },
}

# 默认流程
DEFAULT_FLOW = "activity"
