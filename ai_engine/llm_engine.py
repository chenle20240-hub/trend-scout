"""LLM AI 引擎 — 基于 LiteLLM 统一接口，支持多模型切换"""
from litellm import completion
from ai_engine.ai_interface import AIEngine
from ai_engine.prompts import build_trend_prompt, build_recommendation_prompt, build_qa_prompt
from config import AI_API_KEY, AI_MODEL, AI_API_BASE


class LLMEngine(AIEngine):
    def __init__(self):
        self.model = AI_MODEL
        self.api_key = AI_API_KEY
        self.api_base = AI_API_BASE or None

    def _call(self, prompt: str, max_tokens: int = 1500) -> str:
        """调用 LLM"""
        params = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": 0.7,
            "timeout": 120,
        }
        if self.api_key:
            params["api_key"] = self.api_key
        if self.api_base:
            params["api_base"] = self.api_base

        response = completion(**params)
        content = response.choices[0].message.content
        if isinstance(content, list):
            content = "\n".join(
                item.get("text", str(item)) if isinstance(item, dict) else str(item)
                for item in content
            )
        return content or ""

    def analyze_trend(self, trend_data: dict, amazon_stats: dict = None) -> dict:
        """分析品类趋势"""
        prompt = build_trend_prompt(trend_data, amazon_stats or {})
        result = self._call(prompt)
        return {
            "keyword": trend_data.get("keyword", ""),
            "analysis": result,
        }

    def generate_recommendation(self, score_data: dict) -> dict:
        """生成选品建议"""
        prompt = build_recommendation_prompt(score_data)
        result = self._call(prompt)
        return {
            "keyword": score_data.get("keyword", ""),
            "recommendation": result,
        }

    def answer_question(self, question: str, context: dict) -> str:
        """自然语言问答"""
        context_str = "\n".join(f"{k}: {v}" for k, v in context.items()) if context else "暂无数据"
        prompt = build_qa_prompt(question, context_str)
        return self._call(prompt)
