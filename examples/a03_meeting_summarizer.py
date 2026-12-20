"""Assignment 03: tóm tắt cuộc họp bằng Azure OpenAI.
   python a03_meeting_summarizer.py transcript.txt
"""
import json
import os
import sys

from openai import AzureOpenAI

SYSTEM = """Tóm tắt biên bản họp. Trả về JSON với các khóa:
summary (string), decisions (list), action_items (list gồm task, owner, due).
Không bịa; thiếu thông tin thì để null."""


def main() -> None:
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding="utf-8") as f:
            text = f.read()
    else:
        text = "An: deploy staging trước thứ Sáu. Bình: đồng ý, tôi lo phần CI."
    client = AzureOpenAI(
        azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
        api_key=os.environ["AZURE_OPENAI_API_KEY"],
        api_version=os.environ["AZURE_OPENAI_API_VERSION"],
    )
    res = client.chat.completions.create(
        model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
        response_format={"type": "json_object"},
        messages=[{"role": "system", "content": SYSTEM},
                  {"role": "user", "content": text}],
    )
    print(json.dumps(json.loads(res.choices[0].message.content), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
