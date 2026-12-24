import os
from dotenv import load_dotenv
from groq import Groq
from groq import BadRequestError
import time
import json

load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

client = Groq(api_key=api_key)

def search_logs(severity="ERROR"):
    #raise ConnectionError("Log service is unavailable")
    with open("application.log", "r", encoding="utf-8") as file:
        logs = file.readlines()

    filtered_logs = []
    for log in logs:
        if severity in log.split()[2:3]:
            filtered_logs.append(log.strip())
    return filtered_logs

#print (search_logs())

def get_metrics(metric_name):
    if metric_name == "cpu":
        return "CPU average: 85% over the last 5 minutes. Normal baseline: 40%."

    elif metric_name == "memory":
        return "Memory average: 70% over the last 5 minutes. Normal baseline: 65%."

    elif metric_name == "disk":
        return "Disk space utilization: 60% over the last 5 minutes. Normal baseline: 55%."

    else:
        return "Unknown metric"
    
#print(get_metrics())
#print(client.models.list())
def build_tool_response(tool_name, status, data=None, error=None):
    return {
        "tool": tool_name,
        "status": status,
        "data": data,
        "error": error
    }

tools = [
    {
        "type": "function",
        "function": {
            "name": "search_logs",
            "description": "Search application logs for errors",
            "parameters": {
                "type": "object",
                "properties": {
                    "severity": {
                        "type": "string",
                        "enum": ["INFO", "WARN", "ERROR"],
                        "description": "Log severity to search for"
                    }
                },
                "required": ["severity"]
            }
        }
    },
    {
    "type": "function",
    "function": {
        "name": "get_metrics",
        "description": "Retrieve system performance metrics",
        "parameters": {
            "type": "object",
            "properties": {
                "metric_name": {
                    "type": "string",
                    "enum": ["cpu", "memory", "disk"],
                    "description": "The metric to retrieve"
                }
            },
            "required": ["metric_name"]
        }
    }
}
]

messages=[
        {
            "role": "system",
            "content": (
            "You are an IT incident triage assistant. "
            "Analyze tool results, explain potential issues, "
            "and recommend appropriate next steps. "
            "Do not invent information."
            "Clearly distinguish observed facts from hypotheses."
            "Do not assume correlation implies causation."
            "If evidence is insufficient, acknowledge uncertainty."
            "Recommend additional checks to validate potential root causes."
            "If a tool fails, explicitly acknowledge the failure and explain how it limits the investigation."
            "Do not treat unavailable evidence as evidence that a problem does not exist."
            )
        },
        {
            "role": "user",
            "content": "Investigate my application warnings. Retrieve only WARN logs and explain the potential issues."
        }
    ]
max_iterations = 10
iteration = 0
tool_registry = {
    "search_logs": search_logs,
    "get_metrics": get_metrics
}
max_retries = 2
retry_count = 0
tool_execution_history = []

while iteration < max_iterations:
    iteration += 1
    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )
    except BadRequestError as e:
        if isinstance(e.body, dict):
            error_code = e.body.get("error", {}).get("code")
        else: 
            error_code = None
        #error_code = "tool_use_failed"
        if error_code == "tool_use_failed" and retry_count < max_retries and iteration < max_iterations:
            retry_count += 1
            print(f"Retrying API call: {retry_count}")
            time.sleep(2 ** retry_count)
            continue
        print(e)
        break
    tool_calls = response.choices[0].message.tool_calls

    assistant_message = response.choices[0].message
    messages.append(assistant_message.model_dump(exclude_none=True))

    if tool_calls:
        for tool_call in tool_calls:
            function_name = tool_call.function.name
            arguments = json.loads(tool_call.function.arguments)
            if function_name in tool_registry:
                try:
                    start_time = time.perf_counter()
                    data = tool_registry[function_name](**arguments)
                    result = build_tool_response(
                        function_name,
                        "success",
                        data=data
                    )
                except TypeError as e:
                    result = build_tool_response(
                        function_name,
                        "error",
                        error=f"Invalid tool arguments: {e}"
                    )
                except Exception as e:
                    result = build_tool_response(
                        function_name,
                        "error",
                        error=f"Tool execution failed: {e}"
                    )
            else:
                result = build_tool_response(
                    function_name,
                    "error",
                    error=f"Unknown tool: {function_name}"
                )
            print(result)
            end_time = time.perf_counter()
            duration_ms = (end_time - start_time) * 1000
            result["duration_ms"] = round(duration_ms, 4)

            tool_execution_history.append(result)
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })
    else:
        print(assistant_message.content)
        break
else:
    print("Maximum iteration limit reached without a final answer.")

print("\nTool Execution History:")
print(json.dumps(tool_execution_history, indent=4))

total_tool_calls = len(tool_execution_history)
successful_tool_calls = 0
total_tool_duration_ms = 0
for record in tool_execution_history:
    if record["status"] == "success":
        successful_tool_calls += 1
        total_tool_duration_ms += record["duration_ms"]

print(f"Total tool calls: {total_tool_calls}")
print(f"Successful tool calls: {successful_tool_calls}")

failed_tool_calls = total_tool_calls - successful_tool_calls
print(f"Failed tool calls: {failed_tool_calls}")

if total_tool_calls > 0:
    success_rate = (successful_tool_calls / total_tool_calls) * 100
else:
    success_rate = 0

print(f"Tool execution success rate: {success_rate:.2f}%")
print(f"Total tool execution time: {total_tool_duration_ms:.4f} ms")


#print(response.choices[0].message.tool_calls)

#print(response.choices[0].message.content)