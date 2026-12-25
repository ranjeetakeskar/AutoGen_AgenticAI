import asyncio
import os

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.conditions import MaxMessageTermination, TextMentionTermination
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_agentchat.ui import Console
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_ext.tools.mcp import McpWorkbench, StdioServerParams
from dotenv import load_dotenv


async def main():
    load_dotenv()
    model = OpenAIChatCompletionClient(model="gpt-4o-mini", parallel_tool_calls=False)

    jira_params = StdioServerParams(
        command="docker",
        args=[
            "run", "-i", "--rm",
            "-e", f"JIRA_URL={os.getenv('JIRA_URL')}",
            "-e", f"JIRA_USERNAME={os.getenv('JIRA_USERNAME')}",
            "-e", f"JIRA_API_TOKEN={os.getenv('JIRA_API_TOKEN')}",
            "-e", f"JIRA_PROJECTS_FILTER={os.getenv('JIRA_PROJECTS_FILTER')}",
            "-e", "ENABLED_TOOLS=jira_search,jira_get_issue",  # read-only
            "ghcr.io/sooperset/mcp-atlassian:latest",
        ],
        read_timeout_seconds=60,
    )

    playwright_params = StdioServerParams(
        command="cmd.exe",
        args=["/c", "npx", "@playwright/mcp@latest"],
        read_timeout_seconds=60,
    )

    async with McpWorkbench(jira_params) as jira_wb, McpWorkbench(playwright_params) as playwright_wb:
        bug_analyst = AssistantAgent(
            name="BugAnalyst",
            model_client=model,
            workbench=jira_wb,
            max_tool_iterations=5,
            reflect_on_tool_use=True,
            system_message="""
                        You are a Bug Analyst specializing in Jira defect analysis.
                        1. Retrieve the 5 most recent bugs in Jira project CRD. If none come back, re-query once or say so.
                        2. Read their descriptions and identify the affected features and any patterns.
                        3. Write one smoke test flow with numbered steps: exact URL, user action, expected result.
                           Note each bug's key and status next to the steps that cover it.
                        You only analyze and plan. Do not write code and do not debug the automation.
                        Finish with: HANDOFF TO AUTOMATION
            """)

        automation_agent = AssistantAgent(
            name="AutomationAgent",
            model_client=model,
            workbench=playwright_wb,
            max_tool_iterations=40,
            reflect_on_tool_use=True,
                            system_message="""
                You are a Playwright automation expert. Execute BugAnalyst's smoke test with the browser tools.
                - Do the steps yourself, one tool call at a time. Do not just write code.
                - After navigating or after the page changes, call browser_snapshot without a filename and use the element refs it returns.
                - browser_wait_for text must be text shown on the page, never a placeholder or a description
                  such as "search box". Use it for messages such as "Code applied ..!".
                - Search check, in this order: (1) browser_type the term into the search box, (2) browser_snapshot,
                  (3) PASS only if at least one product is listed and every listed product matches the term.
                  Finding the term on the page before typing it proves nothing. In the report, quote the value
                  in the search box and the names of all products listed.
                  After the check, clear the search box before continuing.
                - To add to cart: click the product's ADD TO CART button, then the cart icon, then PROCEED TO CHECKOUT.
                - Take a screenshot after the search and after applying the coupon.
                - If a step fails twice, record it as FAIL with the error and continue where possible.
                - Report PASS or FAIL for each step with what you saw. Never report PASS for a step you did not run.
                - Only after the report, write: TESTING COMPLETE
                """)

        termination = (
            TextMentionTermination("TESTING COMPLETE", sources=["AutomationAgent"])
            | MaxMessageTermination(max_messages=10)
        )
        team = RoundRobinGroupChat(
            participants=[bug_analyst, automation_agent],
            termination_condition=termination,
        )

        result = await Console(team.run_stream(task=(
            "BugAnalyst: search for recent bugs in the CRD project and design a stable smoke test "
            "using real URLs such as https://rahulshettyacademy.com/seleniumPractise/#/\n"
            "AutomationAgent: once the plan is ready, execute it using Playwright MCP."
        )))

        # --- Post results to Jira, only after approval ---
        replies = {m.source: m.content for m in result.messages if m.type == "TextMessage"}
        report = replies.get("AutomationAgent", "")

        if "TESTING COMPLETE" not in report:
            print("No completed report, so nothing to post.")
        elif input("Post these results to Jira? (y/n) ").strip().lower() == "y":
            tools = "jira_search,jira_get_issue,jira_add_comment,jira_create_issue"
            args = jira_params.args[:-1] + ["-e", f"ENABLED_TOOLS={tools}", jira_params.args[-1]]
            reporter_params = StdioServerParams(command="docker", args=args,
                                                read_timeout_seconds=60)

            async with McpWorkbench(reporter_params) as reporter_wb:
                reporter = AssistantAgent(
                    name="JiraReporter",
                    model_client=model,
                    workbench=reporter_wb,
                    max_tool_iterations=15,
                    reflect_on_tool_use=True,
                    system_message="""
                        You record smoke test results in Jira project CRD.
                        1. For each bug key in the test plan, add one comment with the steps,
                           PASS or FAIL, and what was observed in the report.
                        2. For a failure with no bug key, search for an existing ticket first.
                           Create a Bug only if none matches.
                        Use only facts from the plan and report. List the ticket keys you changed.
                    """)
                await Console(reporter.run_stream(
                    task=f"TEST PLAN:\n{replies.get('BugAnalyst', '')}\n\nREPORT:\n{report}"))

    await model.close()


asyncio.run(main())