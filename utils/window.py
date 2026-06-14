import win32gui


def find_window_by_title(keywords: list[str]) -> int | None:
    """根据标题关键词列表查找窗口句柄，返回第一个匹配的"""
    result = []

    def callback(hwnd, _):
        try:
            if not win32gui.IsWindowVisible(hwnd):
                return True
            title = win32gui.GetWindowText(hwnd)
            if title:
                for kw in keywords:
                    if kw.lower() in title.lower():
                        result.append(hwnd)
                        return False  # 找到就停止枚举
        except Exception:
            pass
        return True

    try:
        win32gui.EnumWindows(callback, None)
    except Exception:
        pass
    return result[0] if result else None


def get_window_rect(hwnd: int) -> tuple[int, int, int, int]:
    """获取窗口的客户区矩形 (left, top, right, bottom)"""
    try:
        rect = win32gui.GetWindowRect(hwnd)
        return rect  # (left, top, right, bottom)
    except Exception:
        return (0, 0, 0, 0)


def bring_window_to_front(hwnd: int):
    """将窗口置顶"""
    try:
        # 如果窗口最小化，先恢复
        if win32gui.IsIconic(hwnd):
            win32gui.ShowWindow(hwnd, 9)  # SW_RESTORE
        win32gui.SetForegroundWindow(hwnd)
    except Exception:
        pass


def get_window_size(hwnd: int) -> tuple[int, int]:
    """获取窗口宽高"""
    left, top, right, bottom = get_window_rect(hwnd)
    return (right - left, bottom - top)


def get_window_center(hwnd: int) -> tuple[int, int]:
    """获取窗口中心坐标"""
    left, top, right, bottom = get_window_rect(hwnd)
    return ((left + right) // 2, (top + bottom) // 2)
