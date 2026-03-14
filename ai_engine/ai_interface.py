"""AI 引擎抽象接口 — 参考 Amazon Product Analyzer"""
from abc import ABC, abstractmethod


class AIEngine(ABC):
    @abstractmethod
    def analyze_trend(self, trend_data: dict) -> dict:
        """分析品类趋势，返回结构化报告"""
        pass

    @abstractmethod
    def generate_recommendation(self, category_data: dict) -> dict:
        """生成选品建议"""
        pass

    @abstractmethod
    def answer_question(self, question: str, context: dict) -> str:
        """自然语言问答"""
        pass
