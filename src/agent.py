import os
from anthropic import Anthropic
from .apis import dispatch_tool
from .logging_utils import log_step
from .tools import TOOLS

def run_agent(question: str, max_steps: int = 10) -> dict:

    # initialize the Anthropic client
    client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    messages = [{"role": "user", "content": question}]
    
    for step in range(max_steps):
        response = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=4096,
            tools=TOOLS,
            messages=messages,
        )
        
        log_step(step, response)  # token usage, tool calls, etc.
        
        if response.stop_reason == "end_turn":
            # Agent stopped without calling finalize_answer — record as failure mode
            return {"status": "incomplete", "messages": messages}
        
        # Process tool calls
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                if block.name == "finalize_answer":
                    return {"status": "done", "answer": block.input, "steps": step + 1}
                result = dispatch_tool(block.name, block.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result,
                })
        
        messages.append({"role": "assistant", "content": response.content})
        messages.append({"role": "user", "content": tool_results})
    
    return {"status": "step_limit_exceeded", "messages": messages}