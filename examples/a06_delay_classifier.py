"""Assignment 06: phân loại nguyên nhân trễ từ log bảo trì bằng Llama 3."""

import json
import os

LABELS = ["mechanical", "electrical", "weather", "parts_shortage", "other"]
LOGS = [
    "Truck 12: hydraulic pump leaking, waited for repair",
    "Shipment held: heavy flooding on route",
    "Forklift stopped, replacement battery not in stock",
]


def parse_label(text: str) -> str:
    """Trả nhãn hợp lệ; đầu ra sai định dạng thì về 'other'."""
    try:
        label = json.loads(text).get("label")
    except (ValueError, AttributeError):
        return "other"
    return label if label in LABELS else "other"


KEYWORDS = {
    "mechanical": ("pump", "leak", "brake", "engine", "hydraulic", "gearbox"),
    "electrical": ("battery", "wiring", "short circuit", "sensor", "power"),
    "weather": ("flood", "storm", "snow", "typhoon", "fog", "rain"),
    "parts_shortage": ("not in stock", "out of stock", "waiting for part", "backorder"),
}


def keyword_label(log: str) -> str:
    """Đường cơ sở (baseline) bằng từ khóa. Mô hình chỉ đáng dùng nếu đánh bại được cái này."""
    text = log.lower()
    for label in ("parts_shortage", "weather", "electrical", "mechanical"):  # thứ tự ưu tiên
        if any(word in text for word in KEYWORDS[label]):
            return label
    return "other"


def main() -> None:
    from llama_cpp import Llama

    llm = Llama(model_path=os.environ["LLAMA_MODEL_PATH"], n_ctx=2048, verbose=False)
    for log in LOGS:
        out = llm.create_chat_completion(
            temperature=0,
            max_tokens=50,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": (
                        f'Classify the main delay reason. Reply JSON {{"label": x}}, x in {LABELS}.'
                    ),
                },
                {"role": "user", "content": log},
            ],
        )
        print(parse_label(out["choices"][0]["message"]["content"]), "|", log)


if __name__ == "__main__":
    main()
