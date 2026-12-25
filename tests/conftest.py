import pytest_asyncio
from autogen_ext.models.openai import OpenAIChatCompletionClient
from dotenv import  load_dotenv

def pytest_configure(config):
    load_dotenv()


@pytest_asyncio.fixture
async def model_client():
    client = OpenAIChatCompletionClient(model="gpt-4o-mini",  parallel_tool_calls=False)
    yield client
    await client.close()
