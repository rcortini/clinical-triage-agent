"""JSON logger for every agent step"""

import json
import sys
from datetime import datetime, timezone


def log_step(step: int, response) -> None:
    tool_calls = [
        {"name": block.name, "input": block.input}
        for block in response.content
        if block.type == "tool_use"
    ]

    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "step": step,
        "stop_reason": response.stop_reason,
        "usage": {
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens,
        },
        "tool_calls": tool_calls,
    }

    print(json.dumps(record), file=sys.stderr)
