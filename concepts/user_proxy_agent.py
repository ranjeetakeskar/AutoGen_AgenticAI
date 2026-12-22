
import  asyncio
from autogen_agentchat.agents import AssistantAgent, UserProxyAgent
from autogen_agentchat.conditions import TextMessageTermination, TextMentionTermination
from autogen_agentchat.messages import MultiModalMessage
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_agentchat.ui import Console
from autogen_ext.models.openai import OpenAIChatCompletionClient
from dotenv import  load_dotenv


async  def main():
    print("user proxy agents- Human in loop!!")
    load_dotenv()
    open_ai_model = OpenAIChatCompletionClient(model="gpt-4o-mini")
    agent_1= AssistantAgent(name="Math_tutor", model_client= open_ai_model,
                   system_message=" you are helpful math tutor. Help student solve their problems."
                                  " When user says THANKS DONE or similar acknowledge and say 'LESSON COMPLETE' ")

    user_agent= UserProxyAgent(name="student")
    termination = TextMentionTermination(
        text="THANKS DONE",
        sources=["student"]
    )

    round_robin=RoundRobinGroupChat(participants=[user_agent, agent_1],
                        termination_condition= termination)

    await Console(round_robin.run_stream(task="I need help with algebra problem "))
    await  open_ai_model.close()



asyncio.run(main())