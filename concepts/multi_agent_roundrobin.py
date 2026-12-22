import asyncio

import autogen_core
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.conditions import MaxMessageTermination
from autogen_agentchat.messages import MultiModalMessage
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_agentchat.ui import Console
from autogen_ext.models.openai import OpenAIChatCompletionClient
from dotenv import load_dotenv

async def main():
    print("Multi model agents!!")
    load_dotenv()
    open_ai_model = OpenAIChatCompletionClient(model="gpt-4o-mini")
    agent_1= AssistantAgent(name= "Math_Teacher", model_client= open_ai_model,
                            system_message="You are math teacher and explain concepts clearly and ask follow up questions")


    agent_2 = AssistantAgent(name="Student", model_client= open_ai_model,
                            system_message="You are curious student and ask questions and show your thinking process!")

    team_chat= RoundRobinGroupChat(participants=([agent_1, agent_2]),
                                          termination_condition= MaxMessageTermination(4))


    await Console(team_chat.run_stream(task="Lets discuss how complex numbers works"))
    await  open_ai_model.close()



asyncio.run(main())