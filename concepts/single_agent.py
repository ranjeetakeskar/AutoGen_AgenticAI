import os
import asyncio
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.ui import Console
from autogen_ext.models.openai import OpenAIChatCompletionClient
from dotenv import load_dotenv



async def main():
    load_dotenv()
    print("Single agent - Assistant Agent!!")
    open_ai_model=OpenAIChatCompletionClient(model="gpt-4o-mini")
    assistant= AssistantAgent(name="assistant", model_client= open_ai_model)
    await Console(assistant.run_stream(task="What is 25*30"))
    await open_ai_model.close()



asyncio.run(main())