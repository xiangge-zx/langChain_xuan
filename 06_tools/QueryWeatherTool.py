from langchain_core.tools import tool
import json
import sys
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import settings


@tool
def get_weather(loc):
    """
    查询即时天气函数

    :param loc: 必要参数，字符串类型，用于表示查询天气的具体城市名称。
                注意，中国的城市需要用对应城市的英文名称代替，例如如果需要查询深圳市天气，
                则 loc 参数需要输入 'Shenzhen'/'shanghai'。
    :return: OpenWeather API 查询即时天气的结果。具体 URL 请求地址为：
             https://home.openweathermap.org/users/sign_in。
             返回结果对象类型为解析之后的 JSON 格式对象，并用字符串形式进行表示，
             其中包含了全部重要的天气信息。
    """
    # Step 1. 构建请求 URL
    url = "https://api.openweathermap.org/data/2.5/weather"

    # Step 2. 设置查询参数，包括城市名、API Key、单位和语言
    params = {
        "q": loc,
        "appid": settings.require_openweather_api_key(),
        "units": "metric",  # 使用摄氏度
        "lang": "zh_cn"  # 输出语言为简体中文
    }

    # Step 3. 发送 GET 请求获取天气数据
    try:
        response = httpx.get(url, params=params, timeout=30)
        response.raise_for_status()
    except httpx.ConnectTimeout as exc:
        raise RuntimeError(
            "OpenWeather API 连接超时（SSL 握手失败），请检查网络/代理后重试"
        ) from exc
    except httpx.HTTPStatusError as exc:
        raise RuntimeError(
            f"OpenWeather API 返回 HTTP {exc.response.status_code}，请检查 OPENWEATHER_API_KEY 与城市名"
        ) from exc

    # Step 4. 解析响应内容为 JSON 并序列化为字符串返回
    data = response.json()
    return json.dumps(data, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    result = get_weather.invoke("深圳")
    print(result)