from bullet_agent.tool import Tool, ToolRegistry
def multiply(a,b):
    return a*b

multiply_tool = Tool("multiply",
"multiply a and b",
{
    "type": "object",
    "properties": {
        "a": {
            "type": "integer",
            "description": "The first integer"
        },
        "b": {
            "type": "integer",
            "description": "The second integer"
        }
    },
    "required": ["a", "b"]
},multiply)

registry = ToolRegistry()
registry.register(multiply_tool)
print(registry.get("multiply").execute(a=3,b=5))
print(registry.get_schemas())