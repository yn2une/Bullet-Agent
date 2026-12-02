import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    api_key=os.environ["TOKENPLAN_API_KEY"],
    base_url=os.environ["TOKENPLAN_BASE_URL"],
)


tools = [
    {
        "type":"function",
        "function":{
            "name":"multiply",
            "description":"Calculate the product of two numbers.",
            "parameters":{
                "type":"object",
                "properties":{
                    "a":{
                        "type":"number",
                        "description":"The first number"
                    },
                    "b":{
                        "type":"number",
                        "description":"The second number"
                    }
                },
                "required":["a","b"]
            }
        }
    }
]

response = client.chat.completions.create(
    model=os.environ["TOKENPLAN_MODEL"],
    messages=[
        {
            "role": "user",
            "content": "请使用工具计算 12345 乘以 67890。"
        }
    ],
    tools=tools,
    tool_choice="auto",
    stream=False,
)
print(response.model_dump_json(indent=2))