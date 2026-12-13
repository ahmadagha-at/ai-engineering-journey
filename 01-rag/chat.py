import os
from pathlib import Path

from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

endpoint = os.environ["FOUNDRY_PROJECT_ENDPOINT"]
agent_name = os.environ["FOUNDRY_AGENT_NAME"]

with (
    DefaultAzureCredential() as credential,
    AIProjectClient(
        endpoint=endpoint,
        credential=credential,
        allow_preview=True,
    ) as project_client,
):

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
        print(f"Agent: {response.output_text}")
