import asyncio
from pathlib import Path

from autogen_agentchat.agents import AssistantAgent, UserProxyAgent
from autogen_agentchat.conditions import MaxMessageTermination
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_agentchat.ui import Console
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_ext.tools.mcp import StdioServerParams, McpServerParams, McpWorkbench
from dotenv import  load_dotenv
from mcp import StdioServerParameters


async  def main():
    print("work bench !!")
    load_dotenv()
    open_ai_model = OpenAIChatCompletionClient(model="gpt-4o-mini")
    project_path = str(Path(__file__).resolve().parent)
    filesystem_params=StdioServerParams( command="cmd.exe",
            args=[
                "/c",
                "npx",
                "-y",
                "@modelcontextprotocol/server-filesystem",
                project_path
            ], read_timeout_seconds=60)

    fs_workbench = McpWorkbench(filesystem_params)

    async  with fs_workbench as fs_wb:

        agent_1= AssistantAgent(model_client= open_ai_model,name="workbenchAgent",
                            workbench=fs_wb,
                            system_message=" you are helpful math tutor. Help student solve their problems. You have access to file system."
                                           " When user says THANKS DONE or similar acknowledge and say 'LESSON COMPLETE' ")

        user_agent = UserProxyAgent(name="student")
        roundRobin_team= RoundRobinGroupChat(participants=[agent_1, user_agent],
                                             termination_condition= MaxMessageTermination(3))

        await  Console(roundRobin_team.run_stream(task="I need help with algebra. please create txt file for student learnings under parent directory"))

        await open_ai_model.close()

asyncio.run(main())