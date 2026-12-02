from openai import OpenAI

class Model:

    def __init__(
        self,
        api_key:str,
        base_url:str,
        model_name:str,
    ):
        self.model_name = model_name
        self.client = OpenAI(
            api_key = api_key,
            base_url = base_url,
            )

    
    def generate(
        self,
        messages:list[dict],
        tools: list[dict] | None = None,
    ):
        kwargs = {
            "model":self.model_name,
            "messages": messages,
            "stream": False,
        }
        if tools is not None:
            kwargs["tools"] = tools
        response = self.client.chat.completions.create(**kwargs)

        return response
 