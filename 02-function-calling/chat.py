import os
from pathlib import Path
import json
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from dotenv import load_dotenv
from azure.ai.projects.models import FunctionTool, Tool, PromptAgentDefinition

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

endpoint = os.environ["FOUNDRY_PROJECT_ENDPOINT"]
agent_name = os.environ["FOUNDRY_AGENT_NAME"]

def calculate_hotel_reimbursement(nights: int, price_per_night: float) -> float:
    return round(nights * min(price_per_night, 137), 2)


with (
    DefaultAzureCredential() as credential,
    AIProjectClient(
        endpoint=endpoint,
        credential=credential,
        allow_preview=True,
    ) as project_client,
):
    func_tool = FunctionTool(
        name="calculate_hotel_reimbursement",
        parameters={
            "type": "object",
            "properties": {
                "nights": {
                    "type": "integer",
                    "description": "Number of hotel nights"
                },
                "price_per_night": {
                    "type": "number",
                    "description": "Actual hotel price per night in euros"
                },
            },
            "required": ["nights", "price_per_night"],
            "additionalProperties": False,
        },
        description="Calculates the total eligible hotel reimbursement in euros.",
        strict=True,
    )

    agent = project_client.agents.get(agent_name=agent_name)
    tools: list[Tool] = agent.versions.latest.definition.tools or []

    function_exists = any(
        tool.type == "function" and tool.name == "calculate_hotel_reimbursement"
        for tool in tools
    )

    if not function_exists:
        tools.append(func_tool)
        agent = project_client.agents.create_version(
            agent_name=agent_name,
            definition=PromptAgentDefinition(
                model="gpt-4.1-mini",
                instructions="Nutze bei Fragen zur Reisekostenrichtlinie die Dateisuche. "
                             "Stütze deine Antwort auf die gefundene Regel und nenne den "
                             "Abschnitt. Wenn die Richtlinie die Frage nicht beantwortet, "
                             "sage das ausdrücklich. Antworte immer auf Deutsch in höchstens "
                             "zwei Sätzen. Erfinde keine Firmenregeln. ",
                tools=tools,
            ),
        )

    openai_client = project_client.get_openai_client(agent_name=agent_name)

    print("Type 'exit' to end the chat.")
    conversation = openai_client.conversations.create()

    while True:
        user_message = input("You: ").strip()
        if user_message.lower() == "exit":
            break
        if not user_message:
            continue

        response = openai_client.responses.create(
            conversation=conversation.id,
            input=[{"role": "user", "content": user_message}],
        )

        tool_outputs = []

        for item in response.output:
            if item.type != "function_call":
                continue

            if item.name != "calculate_hotel_reimbursement":
                raise RuntimeError(f"Unknown function: {item.name}")

            arguments = json.loads(item.arguments)
            amount = calculate_hotel_reimbursement(**arguments)
            print(f"Tool result: EUR {amount:.2f}")

            tool_outputs.append({
                "type": "function_call_output",
                "call_id": item.call_id,
                "output": json.dumps({"reimbursement_eur": amount}),
            })

        if tool_outputs:
            response = openai_client.responses.create(
                conversation=conversation.id,
                input=tool_outputs,
            )

        print(f"Agent: {response.output_text}")