import os
from dotenv import load_dotenv
from groq import Groq
from groq import BadRequestError
import time
import json

load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

client = Groq(api_key=api_key)

def search_logs():
    return """
    ERROR: Database connection timeout
    ERROR: HikariCP connection pool exhausted
    ERROR: Request processing exceeded 5000 ms
    """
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

tools = [
    {
        "type": "function",
        "function": {
            "name": "search_logs",
            "description": "Search application logs for errors",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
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
            "content": "My Spring Boot application is running slowly, investigate the possible root cause."
        }
    ]
max_iterations = 5
iteration = 0
tool_registry = {
    "search_logs": search_logs,
    "get_metrics": get_metrics
}
max_retries = 2
retry_count = 0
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
                    result = tool_registry[function_name](**arguments)
                except TypeError as e:
                    result = f"Invalid tool arguments: {e}"
                except Exception as e:
                    result = f"Tool execution failed: {e}"
            else:
                result = f"Unknown tool: {function_name}"
            print(result)
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })
    else:
        print(assistant_message.content)
        break
else:
    print("Maximum iteration limit reached without a final answer.")
#print(response.choices[0].message.tool_calls)

#print(response.choices[0].message.content)