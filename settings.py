"""
项目统一配置：所有大模型与环境变量由此模块加载。

在项目根目录创建 `.env` 并填入密钥（`.env` 已在 .gitignore，不入库）：

    # DeepSeek（全仓库默认）
    DEEPSEEK_API_KEY=sk-xxx
    DEEPSEEK_BASE_URL=https://api.deepseek.com
    DEEPSEEK_MODEL=deepseek-chat
    DEEPSEEK_TEMPERATURE=1.0

    # 通义千问（第二章多厂商示例，可选）
    QWEN_API_KEY=sk-xxx
    QWEN_MODEL=qwen-plus

    # Redis（第五章 Memory 可选）
    REDIS_URL=redis://localhost:26379

    # OpenWeather（第六章天气查询 Tool）
    OPENWEATHER_API_KEY=你的密钥

子目录脚本在 `import settings` 前，将项目根目录加入 sys.path，或调用 `settings.ensure_root_on_path()`。
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent

_ENV_CANDIDATES = (
    ROOT_DIR / ".env",
    ROOT_DIR / "01_helloworld" / ".env",
)
ENV_FILE = next((p for p in _ENV_CANDIDATES if p.is_file()), _ENV_CANDIDATES[0])
load_dotenv(ENV_FILE, encoding="utf-8")


def _getenv(*keys: str, default: str | None = None) -> str | None:
    """按顺序读取环境变量，兼容历史键名。"""
    for key in keys:
        value = os.getenv(key)
        if value:
            return value
    return default


# ---------------------------------------------------------------------------
# DeepSeek（全仓库默认，OpenAI 兼容接口）
# ---------------------------------------------------------------------------
DEEPSEEK_API_KEY = _getenv("DEEPSEEK_API_KEY", "deepseek-api")
DEEPSEEK_BASE_URL = _getenv("DEEPSEEK_BASE_URL", default="https://api.deepseek.com")
DEEPSEEK_MODEL = _getenv("DEEPSEEK_MODEL", default="deepseek-chat")
DEEPSEEK_TEMPERATURE = float(_getenv("DEEPSEEK_TEMPERATURE", default="1.0") or "1.0")

# ---------------------------------------------------------------------------
# 通义千问（第二章多厂商示例，可选）
# ---------------------------------------------------------------------------
QWEN_API_KEY = _getenv("QWEN_API_KEY", "aliQwen-api")  # 兼容旧键名 aliQwen-api
QWEN_MODEL = _getenv("QWEN_MODEL", default="qwen-plus")
QWEN_BASE_URL = _getenv(
    "QWEN_BASE_URL",
    default="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

# ---------------------------------------------------------------------------
# OpenWeather（第六章天气查询 Tool）
# ---------------------------------------------------------------------------
OPENWEATHER_API_KEY = _getenv("OPENWEATHER_API_KEY")

# ---------------------------------------------------------------------------
# Redis（第五章 Memory 可选）
# ---------------------------------------------------------------------------
REDIS_URL = _getenv("REDIS_URL", default="redis://localhost:26379")

# ---------------------------------------------------------------------------
# MiniMax（已切换为 DeepSeek，保留备查）
# ---------------------------------------------------------------------------
# MINIMAX_API_KEY = _getenv("MINIMAX_API_KEY")
# MINIMAX_BASE_URL = _getenv("MINIMAX_BASE_URL", default="https://api.minimaxi.com/v1")
# MINIMAX_MODEL = _getenv("MINIMAX_MODEL", default="MiniMax-M2.7")
# MINIMAX_TEMPERATURE = float(_getenv("MINIMAX_TEMPERATURE", default="1.0") or "1.0")


def require_api_key() -> str:
    if not DEEPSEEK_API_KEY:
        raise ValueError(
            "环境变量 DEEPSEEK_API_KEY 未配置，请在项目根目录创建 .env 并填入密钥"
        )
    return DEEPSEEK_API_KEY


def require_openweather_api_key() -> str:
    if not OPENWEATHER_API_KEY:
        raise ValueError(
            "环境变量 OPENWEATHER_API_KEY 未配置，请在项目根目录 .env 中填入 OpenWeather 密钥"
        )
    return OPENWEATHER_API_KEY


def require_qwen_api_key() -> str:
    if not QWEN_API_KEY:
        raise ValueError(
            "环境变量 QWEN_API_KEY 未配置，请在项目根目录 .env 中填入通义千问密钥"
        )
    return QWEN_API_KEY


def ensure_root_on_path() -> Path:
    root = str(ROOT_DIR)
    if root not in sys.path:
        sys.path.insert(0, root)
    return ROOT_DIR
