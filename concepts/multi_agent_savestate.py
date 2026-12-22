import  asyncio
import json
import os
from pathlib import  Path

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.ui import Console
from autogen_ext.models.openai import OpenAIChatCompletionClient
from  dotenv import load_dotenv
from httpx import delete


async  def main():
    print("Selector Group chat!!")
    load_dotenv()
    open_ai_model = OpenAIChatCompletionClient(model="gpt-4o-mini")
    agent_1=AssistantAgent(model_client=open_ai_model, name="Helper")
    agent_2 = AssistantAgent(model_client=open_ai_model,name="BackupHelper")
    await Console(agent_1.run_stream(task="My favorite color is black"))
    # save the state of agent 1
    agent_1_savestate= await agent_1.save_state()

    filepath = os.getcwd() + "../../memory.json"
    if os.path.exists(filepath):
        os.remove(filepath)
    with open(filepath, "w") as file:
        json.dump(agent_1_savestate,file, default=str)

    with open(filepath, "r") as file:
        saved_state=json.load(file)

    # load the state in to agent 2
    await agent_2.load_state(saved_state)
    await Console(agent_2.run_stream(task="what is my favorite color?"))
    await agent_1.close()
    await  agent_2.close()


asyncio.run(main())





