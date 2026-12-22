from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_agentchat.ui import Console
from autogen_ext.agents.web_surfer import MultimodalWebSurfer
from autogen_ext.models.openai import OpenAIChatCompletionClient
from dotenv import load_dotenv
import asyncio



async  def main():
    print("Multi-modal web surfer!!")
    load_dotenv()
    open_ai_model = OpenAIChatCompletionClient(model="gpt-4o-mini")

    websurfer=MultimodalWebSurfer(model_client=open_ai_model, name="websurfer", headless=False,
                        animate_actions=True)


    teams= RoundRobinGroupChat(participants=[websurfer], max_turns=3)

    await Console(teams.run_stream(task="Navigate to apple store and search for lastest iphone.Handle all captcha. Then summerize your findins"))


    await websurfer.close()
    await  open_ai_model.close()

asyncio.run(main())