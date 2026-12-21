import logging
import os

from dotenv import load_dotenv
from typing import Optional

from langchain_openai import ChatOpenAI

logger = logging.getLogger(__name__)

load_dotenv()
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")


def get_llm(temperature: float = 0.0, model_name: Optional[str] = None):
    """
    获取 DeepSeek 大模型实例
    
    Args:
        temperature: 温度参数
        model_name: 模型名称，默认使用 deepseek-chat
        
    Returns:
        ChatOpenAI 实例
    """
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise RuntimeError("DEEPSEEK_API_KEY is required")
    model = model_name or DEEPSEEK_MODEL
    
    logger.info(f"初始化 DeepSeek 模型: {model}, temperature: {temperature}")
    
    return ChatOpenAI(
        api_key=api_key,
        base_url=DEEPSEEK_BASE_URL,
        model=model,
        temperature=temperature,
        max_tokens=4096
    )
