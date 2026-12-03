import json

from bullet_agent.model import Model
from bullet_agent.tool import ToolRegistry
from bullet_agent.run import Run
from bullet_agent.context import ContextSnapshot
from bullet_agent.trajectory import Step, Event

class ToolCallingLoop:
    def execute(
        self,
        model: Model,
        registry: ToolRegistry,
        run: Run,
    ) -> None:
# 其实run相当于是把loop里的许多参数打包起来了，包括id，state等等
        
        while not run.state.is_finished and run.state.step_count < run.state.max_step:


            run.state.step_count +=1
            cur_step = Step(run.run_id,run.state.step_count)
            tools_schemas = registry.get_schemas()
            contextsnapshot = ContextSnapshot(run.run_id,run.state.step_count,run.state.messages,tools_schemas)
            run.context_history.append(contextsnapshot)
            response = model.generate(
                messages = run.state.messages,
                tools = tools_schemas,
            )
            cur_event = Event(
                        event_type="model_response",
                        data=response.model_dump()
                        )
            cur_step.append(cur_event)
            message = response.choices[0].message
            assistant_message = message.model_dump(exclude_none = True)
            run.state.messages.append(assistant_message)
            if message.tool_calls :
                for tool_call in message.tool_calls:
                    name = tool_call.function.name
                    arguments = tool_call.function.arguments
                    call_id = tool_call.id
                    cur_step.append(
                        Event(
                            event_type="tool_call",
                            data={
                                "tool_call_id": call_id,
                                "name": name,
                                "arguments": arguments,
                            }
                        )
                    )
                
                    args = json.loads(arguments)
                    tool = registry.get(name)
                    result = tool.execute(**args)
                    cur_step.append(
                        Event(
                            event_type="tool_result",
                            data={
                                "tool_call_id": call_id,
                                "name": name,
                                "result": result,
                            }
                        )
                    )
                    run.state.messages.append(
                        {
                            "role":"tool",
                            "tool_call_id":call_id,
                            "content":str(result),
                        }
                    )
            else:
                run.state.final_answer = message.content
                run.state.is_finished = True

            # 9. 将 Step 添加到 Trajectory（暂时）
            run.trajectory.append(cur_step)
