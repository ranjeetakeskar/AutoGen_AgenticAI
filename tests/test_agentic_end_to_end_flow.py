"""
End-to-end agent execution sequence
1. Database Agent retrieves data from RegistrationDetails and UserNames.
2. Python reads the register and login requests from the Postman collection.
3. API Agent sends the registration request, then the login request.
4. If login succeeds, Excel Agent records the registered user details.
5. The test verifies that the new email is in the Excel file.
"""
import json
import time
from pathlib import Path

import pytest
from autogen_agentchat.conditions import MaxMessageTermination, TextMentionTermination
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_agentchat.ui import Console
from openpyxl import Workbook, load_workbook

from agentic_framework.agent_factory import AgentFactory

# This file is in <project>/tests/
PROJECT_ROOT = Path(__file__).resolve().parent.parent
EXCEL_PATH = str(PROJECT_ROOT / "newdata.xlsx")
COLLECTION_PATH = PROJECT_ROOT / "EcomBasic.postman_collection.json"

HEADERS = ["ID Number", "First Name", "Last Name", "Phone Number",
           "Occupation", "Gender", "Email", "Registration Date"]


def create_new_excel():
    # Delete the previous run's file, then start a fresh one with only the headers.
    # Close the file in Excel first, or Windows will not allow the delete.
    Path(EXCEL_PATH).unlink(missing_ok=True)
    workbook = Workbook()
    workbook.active.title = "RegistrationData"
    workbook.active.append(HEADERS)
    workbook.save(EXCEL_PATH)


def load_api_contract():
    collection = json.loads(COLLECTION_PATH.read_text(encoding="utf-8"))
    # Only register and login; this leaves out the order request and its token
    return json.dumps(
        [item["request"] for item in collection["item"]
         if item["name"].lower() in ("register", "login")], indent=2)


@pytest.mark.asyncio
async def test_scenario1(model_client):
    factory = AgentFactory(model_client)

    database_agent = await factory.create_database_agent(system_message="""
        You are a database specialist. Your only job is to fetch data. Other agents
        handle the API calls and Excel, so stop after DATABASE_DATA_READY. Your tools
        run SQL only.

        1. Pick one random record from the RegistrationDetails table that also has a
           matching record in the UserNames table. The two tables are linked by their
           id_number column.
        2. Get the id number, first name, last name, phone number, occupation and gender. Do not
           return the password or the stored email.
        3. Output them under the heading REGISTRATION_DATA, then write
           DATABASE_DATA_READY.

        The email in the task is new, so it is not in the database. Never search for it.
        That is expected and is not a problem: registering it is the API agent's job.
        Report only data returned by your tools. If a query fails, say why.
        """)

    api_agent = await factory.create_rest_api_agent(system_message="""
        You are an API testing specialist with access to a REST API tool.

        Base URL: https://rahulshettyacademy.com/
        Content-Type: application/json

        Your task:
        1. Find the REGISTRATION_DATA message from the database agent. If it is missing
           or incomplete, report what is missing, state "API_TESTING_FAILED", and stop.
        2. Use the API contract in the task for URLs and field names. Never guess an
           endpoint.
        3. Build the registration body:
           - email: use the exact email given in the task.
           - password and confirm password: SecurePass123
           - mobile: the phone number digits only, exactly 10 digits
           - role: customer
           - name, occupation and gender: copy from REGISTRATION_DATA
        4. Send the registration request on its own and wait for its response.
           Never call registration and login in the same turn.
        5. If registration succeeds, send the login request using the same email and
           password. If it fails, skip login.
        6. For each request, report the request body, status code, response body and
           success/failure. Judge success from both the status code and the response body.

        Send exactly two requests: one registration and one login. Never log in with the
        email or password from REGISTRATION_DATA: that account was not registered by
        this test.

        Call the tool straight away. Do not reply with a plan or say what you will do;
        write your report only after you have the tool responses.

        Report only responses you actually received from the tools.

        End with "API_TESTING_COMPLETE" if registration and login both succeeded.
        Otherwise end with "API_TESTING_FAILED".
        """)

    excel_agent = await factory.create_excel_agent(system_message="""
        You are an Excel data management specialist. Act only on the result of the API
        agent's testing.

        Your task:
        1. Check the API agent's final message. Proceed only if it contains
           "API_TESTING_COMPLETE" and reports a successful login. Otherwise, save nothing,
           state why, and end with "EXCEL_SKIPPED".
        2. Take the data from the registration request body that the API agent reported,
           as these are the values actually registered. Use REGISTRATION_DATA only for
           extra fields not in that body.
        3. Open the Excel file given in the task, using its full path.
        4. Read the existing headers and rows. Append one new row under the matching
           columns, with the date and time given in the task. Never overwrite existing rows.
        5. Save, then read the row back and confirm it matches.
        6. If verified, write "EXCEL_COMPLETE" and "REGISTRATION PROCESS COMPLETE".
           Otherwise end with "EXCEL_FAILED" and the error.

        Never invent or fill in missing values.
        """)

    termination = (
        TextMentionTermination("REGISTRATION PROCESS COMPLETE", sources=["ExcelAgent"])
        | TextMentionTermination("EXCEL_SKIPPED", sources=["ExcelAgent"])
        | TextMentionTermination("EXCEL_FAILED", sources=["ExcelAgent"])
        | MaxMessageTermination(max_messages=10)
    )

    team = RoundRobinGroupChat(
        participants=[database_agent, api_agent, excel_agent],
        termination_condition=termination,
    )

    # Short, so the model is less likely to mistype it
    email = f"user_{int(time.time())}@example.com"
    now = time.strftime("%Y-%m-%d %H:%M:%S")
    create_new_excel()
    api_contract = load_api_contract()

    try:
        task_result = await Console(team.run_stream(task=f"""
        Execute the sequential user registration process.
        
        STEP 1 - DatabaseAgent (FIRST):
        Get random registration data from the database tables and format it clearly.
        
        STEP 2 - APIAgent:
        Call the registration API, wait for its response, then call the login API.
        Use the database data for name, phone, occupation and gender only.
        Register and log in with this email: {email}
        API contract:
        {api_contract}
        
        STEP 3 - ExcelAgent:
        Save the successfully registered user's details to this Excel file: {EXCEL_PATH}
        Use the sheet RegistrationData. The registration date and time is {now}.
        
        Each agent must finish its work before the next one begins.
        """))
    finally:
        await factory.close()

    final = task_result.messages[-1]
    assert final.source == "ExcelAgent", task_result.stop_reason
    assert "REGISTRATION PROCESS COMPLETE" in final.to_text(), final.to_text()

    # Check the file itself rather than trusting the agent's report
    workbook = load_workbook(EXCEL_PATH)
    assert any(email in row
               for sheet in workbook.worksheets
               for row in sheet.iter_rows(values_only=True)), \
        f"{email} not found in {EXCEL_PATH}"
