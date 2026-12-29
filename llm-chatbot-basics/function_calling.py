import requests
import json
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

api_key = os.getenv("api_key_01")

#---------------------------------------------------------
#3 – Function Calling
#---------------------------------------------------------

def add_numbers(a, b):
  return a + b

def multiply_numbers(a, b):
  return a * b

tools = [
  {
    "type": "function",
    "function": {
      "name": "add_numbers",
      "description": "Add two numbers together."
                     "if there is more than one expression in "
                     "the user input, do not call the function."
                     "there should be a + sign between "
                     "the two numbers in the user input, e.g. 5 + 3."
                     "otherwise, the function will not be called!!!"
                     "Only call the function when user asks for addition,"
                     "and the user has provided two numbers with a + sign between them.",
      "parameters": {
        "type": "object",
        "properties": {
          "a": {"type": "number", "description": "The first addend."},
          "b": {"type": "number", "description": "The second addend."},
        },
        "required": ["a", "b"],
        "additionalProperties": False
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "multiply_numbers",
      "description": "Multiply two numbers together."
                     "if there is more than one expression in "
                     "the user input, do not call the function."
                     "there should be a * sign between "
                     "the two numbers in the user input, e.g. 5 * 3."
                     "otherwise, the function will not be called!!!"
                     "Only call the function when user asks for multiplication,"
                     "and the user has provided two numbers with a * sign between them.",
      "parameters": {
        "type": "object",
        "properties": {
          "a": {"type": "number", "description": "The first factor."},
          "b": {"type": "number", "description": "The second factor."},
        },
        "required": ["a", "b"],
        "additionalProperties": False
      }
    }
  }
]

while True:
  user_input = input("User: ")
  if user_input.lower() == "exit":
    break

  response = requests.post(
    url="https://openrouter.ai/api/v1/chat/completions",
    headers={
      "Authorization": f"Bearer {api_key}",
      "Content-Type": "application/json",
    },
    json={
      "model": "deepseek/deepseek-v4.1-flash-1214",
      "messages":[{"role": "system",
                   "content": "Answer the question directly without "
                              "fluff, and don't explain anything "
                              "about our code."},
                  {"role": "user", "content": user_input},
                  ],
      "tools": tools,
    },
  )

  response.raise_for_status()
  assistant_message = response.json()["choices"][0]["message"]
  tool_calls = assistant_message.get("tool_calls", [])

  if not tool_calls:
    print("Bot:", assistant_message.get("content", ""))
    print()
  else:
      for call in tool_calls:
        function_name = call["function"]["name"]
        params = json.loads(call["function"]["arguments"])

        if function_name == "add_numbers":
          result = add_numbers(params["a"], params["b"])
        elif function_name == "multiply_numbers":
          result = multiply_numbers(params["a"], params["b"])
        else:
          result = f"Unknown function: {function_name}"

      print(f"Bot: (tool call: {function_name}) ", result)
      print()


