"""Assignment 05: tạo CV bằng Llama 3 chạy local (LLAMA_MODEL_PATH = file GGUF)."""

import os

from llama_cpp import Llama

PROFILE = {
    "name": "Nguyen Van A",
    "role": "DevOps Engineer",
    "skills": ["Kubernetes", "AWS", "CI/CD"],
    "experience": "3 năm vận hành hạ tầng",
}


def main() -> None:
    llm = Llama(model_path=os.environ["LLAMA_MODEL_PATH"], n_ctx=4096, verbose=False)
    out = llm.create_chat_completion(
        temperature=0.3,
        max_tokens=700,
        messages=[
            {
                "role": "system",
                "content": (
                    "Viết CV dạng Markdown. Chỉ dùng dữ liệu được cung cấp, không bịa thành tích."
                ),
            },
            {"role": "user", "content": str(PROFILE)},
        ],
    )
    print(out["choices"][0]["message"]["content"])


if __name__ == "__main__":
    main()
