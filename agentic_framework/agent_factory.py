from autogen_agentchat.agents import AssistantAgent

from agentic_framework.mcp_config import MCPConfig


class AgentFactory:

    def __init__(self, model_client):
        self.model_client = model_client
        self.mcp_client = MCPConfig()
        self.workbenches = []

    def _track(self, workbench):
        self.workbenches.append(workbench)
        return workbench

    async def close(self):
        """Stop the MCP servers while the event loop is still running."""
        for workbench in reversed(self.workbenches):
            await workbench.stop()

    async def create_database_agent(self, system_message):
        return AssistantAgent(
            name="DatabaseAgent",
            model_client=self.model_client,
            workbench=self._track(self.mcp_client.get_mysql_workbench()),
            system_message=system_message,
            max_tool_iterations=10,
        )

    async def create_rest_api_agent(self, system_message):
        return AssistantAgent(
            name="APIAgent",
            model_client=self.model_client,
            workbench=self._track(self.mcp_client.get_rest_api_workbench()),
            system_message=system_message,
            max_tool_iterations=10,
        )

    async def create_excel_agent(self, system_message):
        return AssistantAgent(
            name="ExcelAgent",
            model_client=self.model_client,
            workbench=self._track(self.mcp_client.get_excel_workbench()),
            system_message=system_message,
            max_tool_iterations=10,
        )
