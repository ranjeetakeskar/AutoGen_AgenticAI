import os
from pathlib import Path

import autogen_core
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.messages import MultiModalMessage
from autogen_agentchat.ui import Console
from autogen_ext.models.openai import OpenAIChatCompletionClient
from dotenv import load_dotenv
from autogen_core import Image
import asyncio


async def main():
    print("multi model assistant agent!!")
    load_dotenv()
    open_ai_model = OpenAIChatCompletionClient(model="gpt-4o-mini")
    multi_model_assistant= AssistantAgent(name="multimodelassistant", model_client= open_ai_model)
    image=Image.from_file(Path(os.path.join(os.getcwd()+"../../Image.png")))
    multi_model_message=  MultiModalMessage(content=["What do you see in image?", image], source="user")
    await Console(multi_model_assistant.run_stream(task= multi_model_message))
    await open_ai_model.close()


asyncio.run(main())