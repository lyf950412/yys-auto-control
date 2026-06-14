# 阴阳师自动控制脚本

通过模板匹配 + 鼠标控制，自动化阴阳师（MuMu 模拟器）的重复性操作。

**核心能力**：页面状态机检测 → 识别当前界面 → 按固定路径自动点击推进 → 迷路自动回首页

## 项目结构

```
autocontrol/
├── main.py                   # 入口，支持命令行选择流程
├── config.py                 # 全局配置 + 流程注册表
├── requirements.txt          # 依赖
│
├── core/                     # 核心模块
│   ├── base_flow.py          # BaseFlow + PageFlow 基类（状态机）
│   ├── clicker.py            # 拟人化鼠标点击（贝塞尔轨迹+随机抖动）
│   └── matcher.py            # OpenCV 模板匹配
│
├── flows/                    # 各控制任务流程
│   ├── activity_flow.py      # 活动流程（状态机）
│   ├── breakthrough_flow.py  # 突破流程（状态机）
│   └── battle_flow.py        # 通用战斗流程（简洁版）
│
├── utils/                    # 系统工具
│   ├── window.py             # 窗口查找/置顶
│   └── screenshot.py         # 窗口截图
│
├── templates/                # 模板图片（各流程共用）
├── tools/                    # 辅助调试工具
├── debug/  logs/  screenshots/   # 运行时输出
```

## 快速开始

### 安装

```bash
pip install -r requirements.txt
```

### 运行

```bash
python main.py                 # 默认流程（活动）
python main.py breakthrough    # 突破流程
python main.py battle          # 通用战斗流程
python main.py list            # 列出所有可用流程
python main.py menu            # 交互式菜单选择
```

按 `Ctrl+C` 停止。

## 状态机原理

脚本不是盲目按固定顺序点击，而是 **先识别当前界面，再决定下一步操作**：

```
截屏 → 匹配所有页面模板 → 确定当前页面
         ↓ 找到了
    执行该页面的点击操作 → 推进到下一页
         ↓ 没找到
    迷路恢复：尝试返回首页重新开始
```

每个流程定义一条 **页面路径**：

```
活动流程:  首页 → 活动页 → 挑战列表 → 战斗 → 结算 → 循环
突破流程:  首页 → 探索页 → 突破列表 → 挑战 → 战斗 → 结算 → 循环
```

## 配置说明

### 流程注册表 (`config.py`)

```python
FLOW_REGISTRY = {
    "activity": {
        "class": "flows.activity_flow.ActivityFlow",
        "description": "自动活动（状态机）",
        "config": {
            "activity_entry_template": "activity.png",    # 可替换
            "challenge_entry_template": "challenge_entry.png",
            "home_template": "home.png",
            "battle_win_template": "battle_win.png",
        },
    },
}
```

### 切换活动

只需两步：
1. 截取新活动的入口按钮，保存到 `templates/`
2. 修改 `config.py` 中对应的模板文件名

```python
"config": {
    "activity_entry_template": "spring_event.png",   # 换成新活动
}
```

### 添加新流程

1. 在 `flows/` 下新建文件，继承 `PageFlow`
2. 定义 `template_names` 和 `pages`（页面序列）
3. 在 `config.py` 的 `FLOW_REGISTRY` 中注册

## 模板文件

各流程需要的模板（放到 `templates/` 目录）：

| 流程 | 模板文件 | 说明 |
|------|----------|------|
| 通用 | `home.png` | 游戏首页标识 |
| 通用 | `battle_win.png` | 战斗胜利结算界面 |
| 活动 | `activity.png` | 活动入口按钮 |
| 活动 | `challenge_entry.png` | 活动挑战列表按钮 |
| 突破 | `exploration_entry.png` | 探索页面标识 |
| 突破 | `breakthrough_entry.png` | 突破列表标识 |
| 突破 | `breakthrough_challenge.png` | 突破挑战确认按钮 |

## 拟人化特性

脚本从轨迹、节奏、落点三个维度模拟人类操作，降低被检测风险：

- **贝塞尔曲线移动**：鼠标弧形移动，非直线
- **中途微抖动**：跟随路径加入 2~5 次小偏移
- **缓入缓出速度**：起点和终点附近明显减速
- **点击随机化**：按下到释放有间隔，目标位置有偏移
- **区域随机落点**：在识别到的按钮范围内随机取点，不点同一像素
