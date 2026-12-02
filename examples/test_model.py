import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key = os.environ["TOKENPLAN_API_KEY"],
    base_url = os.environ["TOKENPLAN_BASE_URL"],
)

response = client.chat.completions.create(
    model=os.environ["TOKENPLAN_MODEL"],
    messages=[
        {
            "role":"system",
            "content":"You are a helpful assistant."
        },
        {
            "role":"user",
            "content":"hello!"
        }
    ],
    stream=False,
)
print(response.model_dump_json(indent=2))