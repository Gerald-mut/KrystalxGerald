# services/deepseek.py
import requests
import logging
from config import DEEPSEEK_API_KEY, DEEPSEEK_API_URL, DEEPSEEK_MODEL

logger = logging.getLogger(__name__)

def query_deepseek(system_prompt: str, user_prompt: str) -> str:
    """
    Sends a query to the DeepSeek chat completion API.
    Returns the generated response string, or None if the API key is missing or the request fails.
    """
    if not DEEPSEEK_API_KEY:
        logger.warning("DEEPSEEK_API_KEY is not set in environment.")
        return None

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}"
    }

    payload = {
        "model": DEEPSEEK_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "stream": False,
        "temperature": 0.3
    }

    url = DEEPSEEK_API_URL
    if not url.endswith("/chat/completions") and not url.endswith("/v1/chat/completions"):
        if url.endswith("/"):
            url += "chat/completions"
        else:
            url += "/chat/completions"

    try:
        response = requests.post(
            url,
            json=payload,
            headers=headers,
            timeout=10.0
        )
        if response.status_code == 200:
            result = response.json()
            choices = result.get("choices", [])
            if choices:
                return choices[0].get("message", {}).get("content", "").strip()
            logger.error("DeepSeek API response returned empty choices: %s", result)
            return None
        else:
            logger.error(
                "DeepSeek API error: %d - %s", 
                response.status_code, 
                response.text
            )
            return None
    except Exception as e:
        logger.error("Exception occurred while calling DeepSeek API: %s", str(e))
        return None
