from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.conditions import MaxMessageTermination, TextMessageTermination
from autogen_agentchat.teams import SelectorGroupChat
from autogen_agentchat.ui import Console
from autogen_ext.models.openai import OpenAIChatCompletionClient
from dotenv import load_dotenv
import asyncio



async def main():
    print("Selector group chat!!")
    load_dotenv()
    open_ai_model = OpenAIChatCompletionClient(model="gpt-4o-mini")
    research = AssistantAgent(name="ResearchAgent", model_client=open_ai_model,
        system_message="your are researcher. your role is to gather information about research and provide"
                       "information only, Do not write or create content -just provide the research data and facts")

    writer = AssistantAgent(name="WriteAgent", model_client=open_ai_model,
                              system_message="your are writer. your role is to take  researcher information and"
                                             "create well written articles.wait for research to be provided, and write the content")

    critic  = AssistantAgent(name="CriticAgent", model_client=open_ai_model,
                            system_message="you are critic. Review the written content and provide feedback. Say TERMINATE when satisfied with the final word")



    text_message= TextMessageTermination("TERMINATE")
    max_message = MaxMessageTermination(max_messages=5)

    terminate= text_message |  max_message

    selector= SelectorGroupChat(participants=[critic, writer, research], model_client=open_ai_model,
                               allow_repeated_speaker=True, termination_condition=terminate)



    await Console(selector.run_stream(task="Research on solar power energy"))


asyncio.run(main())

