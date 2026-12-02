from collections.abc import Callable
from typing import Any


class Tool:

    def __init__(
        self,
        name: str,
        description: str,
        parameters: dict,
        func: Callable[..., Any],
    ):
        self.name = name
        self.description = description
        self.parameters = parameters
        self.func = func

    def to_schema(self) -> dict:
        return {
            "type" : "function",
            "function" : {
                "name" : self.name,
                "description" : self.description,
                "parameters" : self.parameters
            }
        }

    def execute(self, **kwargs) -> Any:
        return self.func(**kwargs)

class ToolRegistry:

    def __init__(self):
        self._tools = {}

    def register(self, tool: Tool) -> None:
        if tool.name in self._tools:
          raise ValueError(f"the tool '{tool.name}' exists")
        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool:
        if name not in self._tools:
            raise KeyError(f"the tool '{name}' doesn't exists")
        return self._tools[name]

    def get_schemas(self) -> list[dict]:
        return [tool.to_schema() for tool in self._tools.values()]
