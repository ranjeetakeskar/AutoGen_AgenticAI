import os
import sys
from pathlib import Path

from autogen_ext.tools.mcp import StdioServerParams, McpWorkbench

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class ReadOnlyWorkbench(McpWorkbench):
    """Offers only the tools that cannot change files."""

    ALLOWED = {"read_text_file", "read_file", "list_directory", "search_files"}

    async def list_tools(self):
        return [t for t in await super().list_tools() if t["name"] in self.ALLOWED]


class MCPConfig:

    @staticmethod
    def get_mysql_workbench():
        # uv.exe and mysql_mcp_server live in the virtual environment running the test
        uv = Path(sys.executable).parent / "uv.exe"
        if not uv.exists():
            raise FileNotFoundError(f"{uv} not found. Run: pip install uv mysql-mcp-server")

        mysql_params = StdioServerParams(
            command=str(uv),
            # --python makes uv use .venv1 (by default it looks for .venv)
            args=["run", "--no-project", "--python", sys.executable, "mysql_mcp_server"],
            env={
                "MYSQL_HOST": "localhost",
                "MYSQL_PORT": "3306",
                "MYSQL_USER": "root",
                "MYSQL_PASSWORD": os.getenv("MYSQL_PASSWORD", "admin"),
                "MYSQL_DATABASE": "rahulshettyacademy",
            },
            read_timeout_seconds=60,
        )
        return McpWorkbench(server_params=mysql_params)

    @staticmethod
    def get_rest_api_workbench():
        server_path = os.getenv("MCP_REST_API_PATH")
        if not server_path or not Path(server_path).is_file():
            raise FileNotFoundError(f"MCP_REST_API_PATH is not a file: {server_path}")

        rest_api_params = StdioServerParams(
            command="node",
            args=[server_path],
            env={
                "REST_BASE_URL": "https://rahulshettyacademy.com",
                "HEADER_Accept": "application/json",
            },
            read_timeout_seconds=60,
        )
        return McpWorkbench(server_params=rest_api_params)

    @staticmethod
    def get_filesystem_workbench():
        filesystem_params = StdioServerParams(
            command="cmd",
            args=["/c", "npx", "--yes", "@modelcontextprotocol/server-filesystem",
                  str(PROJECT_ROOT)],
            read_timeout_seconds=60,
        )
        return ReadOnlyWorkbench(server_params=filesystem_params)

    @staticmethod
    def get_excel_workbench():
        excel_params = StdioServerParams(
            command="cmd",
            args=["/c", "npx", "--yes", "@negokaz/excel-mcp-server"],
            env={"EXCEL_MCP_PAGING_CELLS_LIMIT": "4000"},
            read_timeout_seconds=60,
        )
        return McpWorkbench(server_params=excel_params)
