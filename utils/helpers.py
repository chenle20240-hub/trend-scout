"""通用工具函数"""
from datetime import datetime, timedelta


def today_str():
    """返回今日日期字符串"""
    return datetime.now().strftime("%Y-%m-%d")


def format_growth(rate: float) -> str:
    """格式化增长率显示"""
    pct = rate * 100
    if pct > 0:
        return f"+{pct:.1f}%"
    return f"{pct:.1f}%"


def format_score(score: float) -> str:
    """根据分数返回评级"""
    if score >= 80:
        return "A (强烈推荐)"
    elif score >= 60:
        return "B (值得关注)"
    elif score >= 40:
        return "C (谨慎评估)"
    else:
        return "D (不建议)"


def score_color(score: float) -> str:
    """根据分数返回颜色"""
    if score >= 80:
        return "#22c55e"
    elif score >= 60:
        return "#3b82f6"
    elif score >= 40:
        return "#f59e0b"
    return "#ef4444"
