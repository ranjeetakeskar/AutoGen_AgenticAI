# Multi-Agent Agentic AI – End-to-End Automation

## 🚀 Project Overview

This project demonstrates a **Multi-Agent Agentic AI Automation Framework** built using Python, Microsoft AutoGen, and Model Context Protocol (MCP).

Multiple specialized AI agents collaborate to automate the complete user registration lifecycle, from retrieving user information from a MySQL database to executing REST API calls, validating registration, and storing successful results in an Excel spreadsheet.

The framework combines AI-driven reasoning, agent collaboration, MCP-based tool integration, and automated API validation to achieve an end-to-end workflow.

## 🏗️ Architecture & Workflow

### End-to-End Execution Sequence

1. **Orchestrator Agent:** Initiates and coordinates the multi-agent workflow.
2. **Database Agent:** Connects to the MySQL database and retrieves registration information from multiple tables (`RegistrationDetails` and `Usernames`).
3. **API Contract Agent:** Reads API contract files to understand endpoint specifications, request payloads, and response structures.
4. **API Agent:** Combines database information with API contract specifications to construct and execute the Registration API POST request.
5. **API Validation:** Validates successful registration by executing the Login API GET request and verifying the response.
6. **Excel Agent:** Stores successfully registered and validated user information in an Excel spreadsheet.
7. **Workflow Completion:** Orchestrator coordinates the agents and reports the final execution status.

### Agent Responsibilities

| Agent | Responsibilities |
|---|---|
| Orchestrator Agent | Coordinates agents and manages workflow execution |
| Database Agent | Retrieves and combines registration data from MySQL |
| API Contract Agent | Reads and interprets API specifications |
| API Agent | Executes Registration POST and Login GET requests |
| Excel Agent | Stores successfully validated registration details |

## 🛠️ Technologies & Tools

- **Programming Language:** Python
- **Agent Framework:** Microsoft AutoGen
- **AI / LLM:** OpenAI
- **Agent Communication:** Multi-Agent Collaboration
- **Tool Integration:** Model Context Protocol (MCP)
- **Database:** MySQL
- **API Automation:** REST API 
- **File Integration:** Filesystem MCP
- **Reporting:** Microsoft Excel / Excel MCP
- **Configuration Management:** Python dotenv

## ✨ Key Features

- Multi-agent collaboration and task delegation.
- MCP-based integration with external tools and services.
- Dynamic retrieval and processing of database information.
- API contract-driven request construction.
- End-to-end REST API registration and login validation.
- Conditional execution based on API validation results.
- Automated Excel reporting of successfully registered users.
- Centralized workflow orchestration.
- AI-assisted reasoning and tool utilization.

## 🎯 Expected Outcome

Automate the complete user registration workflow using collaborating AI agents, with database-driven test data, API contract-based request construction, REST API validation, and Excel-based reporting.

The goal is to demonstrate how Agentic AI, AutoGen, and MCP can be integrated to build intelligent, modular, and scalable automation workflows.

## 🙏 Acknowledgments 

This project is inspired by the concepts and hands-on exercises from the following Udemy course:
Agentic AI – Build Multi-Agent Automation Workflows

---

