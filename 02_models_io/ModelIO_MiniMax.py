"""
第二章 DeepSeek 调试入口：Model I/O / ChatModel / 标准参数 / AIMessage

用法（在项目根目录、已激活 .venv）：
  python 02_models_io/ModelIO_MiniMax.py --v03
  python 02_models_io/ModelIO_MiniMax.py --v10
  python 02_models_io/ModelIO_MiniMax.py --messages
  python 02_models_io/ModelIO_MiniMax.py --params          # 每温连调 3 次，只打剥离 thinking 后的正文
  python 02_models_io/ModelIO_MiniMax.py --params --temps 0,0.7,1
  python 02_models_io/ModelIO_MiniMax.py --limits
  python 02_models_io/ModelIO_MiniMax.py --all

PyCharm 调试：文件底部改 `PYCHARM_RUN.scenario` 后 Debug 本文件或 `main()`，
与命令行各场景一一对应（无需配 Program arguments）。
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

import settings as cfg

PARAMS_PROMPT = "写一首关于秋天的四行短诗。"
PARAMS_RUNS = 3
_THINKING_TAGS = ("think", "redacted_thinking")


def _strip_thinking_block(text: str, tag: str) -> str:
    open_tag, close_tag = f"<{tag}>", f"</{tag}>"
    while open_tag in text:
        start = text.find(open_tag)
        end = text.find(close_tag, start)
        if end == -1:
            break
        text = text[:start] + text[end + len(close_tag) :]
    return text


def _quiet_third_party_logs() -> None:
    for name in ("httpx", "httpcore", "openai", "langchain", "langchain_core"):
        logging.getLogger(name).setLevel(logging.WARNING)


def content_for_display(raw: str | list) -> str:
    """去掉模型 thinking 块，只保留给用户看的正文。"""
    if isinstance(raw, list):
        parts = [
            b.get("text", "")
            for b in raw
            if isinstance(b, dict) and b.get("type") == "text"
        ]
        text = "\n".join(parts)
    else:
        text = raw or ""
    for tag in _THINKING_TAGS:
        text = _strip_thinking_block(text, tag)
    return text.strip()


def dump_aimessage(response: Any, *, label: str = "AIMessage") -> None:
    """结构化打印 AIMessage，便于 debug。"""
    sep = "=" * 60
    print(sep)
    print(f"[{label}] type(response) = {type(response).__name__}")
    msg_type = getattr(response, "type", None)
    if msg_type is not None:
        print(f"  response.type     = {msg_type!r}")
    print(f"  response.content  = {response.content!r}")
    name = getattr(response, "name", None)
    if name is not None:
        print(f"  response.name     = {name!r}")
    meta = getattr(response, "response_metadata", None)
    if meta is not None:
        try:
            print("  response_metadata =")
            print(json.dumps(meta, ensure_ascii=False, indent=2, default=str))
        except TypeError:
            print(f"  response_metadata = {meta!r}")
    usage = getattr(response, "usage_metadata", None)
    if usage is not None:
        try:
            print("  usage_metadata    =")
            print(json.dumps(usage, ensure_ascii=False, indent=2, default=str))
        except TypeError:
            print(f"  usage_metadata    = {usage!r}")
    tool_calls = getattr(response, "tool_calls", None)
    if tool_calls is not None:
        print(f"  tool_calls        = {tool_calls!r}")
    invalid_tool_calls = getattr(response, "invalid_tool_calls", None)
    if invalid_tool_calls is not None:
        print(f"  invalid_tool_calls= {invalid_tool_calls!r}")
    msg_id = getattr(response, "id", None)
    if msg_id:
        print(f"  response.id       = {msg_id!r}")
    extra = getattr(response, "additional_kwargs", None)
    if extra:
        print(f"  additional_kwargs = {extra!r}")
    print(sep)
    print("[raw repr]")
    print(repr(response))
    print(sep)


def build_chat_openai(
    temperature: float | None = None,
    *,
    max_tokens: int | None = None,
    stop: list[str] | None = None,
) -> ChatOpenAI:
    kwargs: dict[str, Any] = {
        "model": cfg.DEEPSEEK_MODEL,
        "api_key": cfg.require_api_key(),
        "base_url": cfg.DEEPSEEK_BASE_URL,
        "temperature": temperature if temperature is not None else cfg.DEEPSEEK_TEMPERATURE,
    }
    if max_tokens is not None:
        kwargs["max_tokens"] = max_tokens
    if stop is not None:
        kwargs["stop"] = stop
    return ChatOpenAI(**kwargs)


def build_init_chat_model(
    temperature: float | None = None,
    *,
    max_tokens: int | None = None,
    stop: list[str] | None = None,
):
    kwargs: dict[str, Any] = {
        "model": cfg.DEEPSEEK_MODEL,
        "model_provider": "openai",
        "api_key": cfg.require_api_key(),
        "base_url": cfg.DEEPSEEK_BASE_URL,
        "temperature": temperature if temperature is not None else cfg.DEEPSEEK_TEMPERATURE,
    }
    if max_tokens is not None:
        kwargs["max_tokens"] = max_tokens
    if stop is not None:
        kwargs["stop"] = stop
    return init_chat_model(**kwargs)


def demo_v03() -> None:
    print("\n>>> demo: 0.3 ChatOpenAI + invoke(字符串)\n")
    llm = build_chat_openai()
    response = llm.invoke("你是谁")
    dump_aimessage(response, label="v03 完整 response")
    print(f"\n>>> .content 仅正文:\n{response.content}\n")


def demo_v10() -> None:
    print("\n>>> demo: 1.0 init_chat_model + invoke(字符串)\n")
    model = build_init_chat_model()
    response = model.invoke("你是谁")
    dump_aimessage(response, label="v10 完整 response")
    print(f"\n>>> .content 仅正文:\n{response.content}\n")


def demo_messages() -> None:
    print("\n>>> demo: ChatModel 消息列表（非字符串糖）\n")
    llm = build_chat_openai()
    messages = [
        SystemMessage(content="你是一个肌肉男"),
        SystemMessage(content="我可以回答健身相关问题"),
        HumanMessage(content="你是谁？"),
    ]
    response = llm.invoke(messages)
    dump_aimessage(response, label="messages 列表 invoke")


def demo_params_compare(temperatures: list[float], *, debug: bool = False) -> list[dict[str, Any]]:
    """temperature 对比；debug=True 时不压日志、逐步保留 response 变量便于断点查看。"""
    if not debug:
        _quiet_third_party_logs()

    results: list[dict[str, Any]] = []

    for temp in temperatures:
        print(f"temperature={temp}")
        model = build_init_chat_model(temperature=temp)
        for i in range(PARAMS_RUNS):
            print(f"--- 第 {i + 1} 次 ---")
            # 断点打在这一行：Step Into 可跟 invoke；F8 后看 response / model / temp
            response = model.invoke(PARAMS_PROMPT)
            text = content_for_display(response.content)

            results.append(
                {
                    "temperature": temp,
                    "run": i + 1,
                    "response": response,
                    "display_text": text,
                }
            )

            if debug:
                dump_aimessage(response, label=f"params temp={temp} 第{i + 1}次")

            print(text)
            print()

    return results


def demo_limits() -> None:
    print("\n>>> demo: max_tokens / stop 边界控制\n")
    prompt = "用三句话介绍 LangChain，每句不超过20字"

    print("--- max_tokens=10（构造器传入）---")
    llm = build_chat_openai(max_tokens=20)
    r1 = llm.invoke(prompt)
    print(r1.content)
    print()

    print('--- stop=["，"]（bind 单次覆盖）---')
    llm = build_chat_openai()
    r2 = llm.bind(stop=["，"]).invoke("列举三个编程语言，用中文逗号分隔")
    print(r2.content)
    print()


def parse_temps(raw: str | None) -> list[float]:
    if not raw:
        return [0.0, 0.7, 1.0]
    return [float(x.strip()) for x in raw.split(",") if x.strip()]


def run_all(temperatures: list[float], *, debug: bool = False) -> None:
    banner = lambda name: print("\n" + "#" * 60 + f"\n# {name}\n" + "#" * 60)
    banner("0.3 ChatOpenAI")
    demo_v03()
    banner("1.0 init_chat_model")
    demo_v10()
    banner("消息列表")
    demo_messages()
    banner("temperature 对比")
    demo_params_compare(temperatures, debug=debug)
    banner("max_tokens / stop")
    demo_limits()


Scenario = Literal["v03", "v10", "messages", "params", "limits", "all"]


@dataclass
class PyCharmRun:
    """PyCharm 里 Debug 时用的场景配置，与命令行参数一一对应。"""

    scenario: Scenario = "params"
    temps: tuple[float, ...] = (0.0, 0.7, 1.0)
    debug: bool = True


def dispatch(
    scenario: Scenario,
    *,
    temperatures: list[float] | None = None,
    debug: bool = False,
) -> Any:
    temps = list(temperatures) if temperatures is not None else [0.0, 0.7, 1.0]
    if scenario == "v03":
        return demo_v03()
    if scenario == "v10":
        return demo_v10()
    if scenario == "messages":
        return demo_messages()
    if scenario == "params":
        return demo_params_compare(temps, debug=debug)
    if scenario == "limits":
        return demo_limits()
    if scenario == "all":
        return run_all(temps, debug=debug)
    raise ValueError(f"未知 scenario: {scenario!r}")


def main(argv: list[str] | None = None) -> None:
    cli_argv = sys.argv[1:] if argv is None else argv
    if USE_PYCHARM_RUN and not cli_argv:
        dispatch(
            PYCHARM_RUN.scenario,
            temperatures=list(PYCHARM_RUN.temps),
            debug=PYCHARM_RUN.debug,
        )
        return

    parser = argparse.ArgumentParser(
        description="第二章 DeepSeek Model I/O 调试（LangChain 1.0 + OpenAI 兼容）"
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--v03", action="store_true", help="0.3 风格 ChatOpenAI")
    group.add_argument("--v10", action="store_true", help="1.0 风格 init_chat_model")
    group.add_argument(
        "--messages", action="store_true", help="SystemMessage + HumanMessage 列表"
    )
    group.add_argument(
        "--params",
        action="store_true",
        help="temperature 对比：每温连调 3 次，只打剥离 thinking 后的正文（默认 0 / 0.7 / 1）",
    )
    group.add_argument(
        "--limits", action="store_true", help="max_tokens / stop 轻量演示"
    )
    group.add_argument("--all", action="store_true", help="顺序跑全部 demo")
    parser.add_argument(
        "--temps",
        type=str,
        default=None,
        help="覆盖温度列表，逗号分隔（用于 --params / --all），如 0,0.7,1",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="调试模式：不压第三方日志；--params 时打印完整 AIMessage",
    )
    args = parser.parse_args(cli_argv or None)
    temps = parse_temps(args.temps)

    dispatch(
        _scenario_from_args(args),
        temperatures=temps,
        debug=args.debug,
    )


def _scenario_from_args(args: argparse.Namespace) -> Scenario:
    if args.v03:
        return "v03"
    if args.v10:
        return "v10"
    if args.messages:
        return "messages"
    if args.params:
        return "params"
    if args.limits:
        return "limits"
    if args.all:
        return "all"
    raise ValueError("未指定 demo 场景")


# --- PyCharm 调试区：改下面配置后 Debug 本文件或 main()，无需 Program arguments ---
# scenario 与命令行对应关系：
#   "v10"      ← python ModelIO_MiniMax.py --v10
#   "messages" ← python ModelIO_MiniMax.py --messages
#   "params"   ← python ModelIO_MiniMax.py --params --temps 0,0.7,1
#   "limits"   ← python ModelIO_MiniMax.py --limits
#   "all"      ← python ModelIO_MiniMax.py --all
USE_PYCHARM_RUN = True
PYCHARM_RUN = PyCharmRun(
    scenario="params",
    temps=(0.0, 0.7, 1.0),
    debug=True,
)

if __name__ == "__main__":
    main()
