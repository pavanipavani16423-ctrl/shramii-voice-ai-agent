Shramii Voice AI Agent

AI-Powered Home Appliance Repair Appointment Management System

1. Project Overview

Shramii Voice AI Agent is an AI-powered customer support and appointment management system designed to simplify home appliance repair services through an intelligent multi-agent workflow.

The system supports customer appointment confirmation, cancellation, rescheduling, appliance repair detail collection, frequently asked questions (FAQs), technician assignment, waiting-list management, and human escalation.

Built using Python, LangChain, LangGraph, and specialized AI agents, the application demonstrates how AI-driven workflows can automate customer service operations.

2. Key Features

- Calling Agent: Handles appointment confirmation, cancellation, rescheduling, no-answer scenarios, and invalid keypad responses.
- Detail Agent: Collects appliance information, repair problems, customer locations, nearby landmarks, and preferred appointment times.
- Decision Agent: Evaluates technician availability and manages appointment assignment.
- RAG-Based FAQ Assistant: Uses BM25 retrieval to find relevant information from the appliance repair FAQ knowledge base.
- LLM Integration: Uses Groq with the GPT-OSS 120B model to generate FAQ responses.
- Human Handoff: Escalates urgent issues, unclear responses, and unsupported questions to human support.
- Multi-Agent Workflow: Coordinates specialized agents through LangGraph.
- Technician Scheduling: Supports technician assignment, cancellation handling, and waiting-list reassignment.
- Database Integration: Uses PostgreSQL and MongoDB to manage appointment and customer interaction records.
- FastAPI Integration: Provides REST API endpoints for FAQ queries, customer detail collection, and health checks.
- LangSmith Observability: Supports workflow tracing and monitoring.
- Multilingual Dataset: Includes Hindi and English customer interaction examples in JSONL format.

3. System Architecture

The application follows a modular multi-agent architecture.

                 Customer Input
                       |
                       v
                LangGraph Workflow
                       |
             +---------+---------+
             |                   |
             v                   v
         FAQ Request       Appointment Request
             |                   |
             v                   v
          RAG Agent          Calling Agent
                                 |
                                 v
                            Detail Agent
                                 |
                                 v
                           Decision Agent
                                 |
                  +--------------+--------------+
                  |              |              |
                  v              v              v
             Technician     Waiting List    Human Handoff
             Assignment      Management      / Escalation
                  |
                  v
             Final Response

              FastAPI Layer
                    |
          +---------+----------+
          |         |          |
          v         v          v
         FAQ     Customer    Health
                  Details    Check

4. Technology Stack

Category| Technologies
Programming Language| Python
Agent Framework| LangChain
Workflow Orchestration| LangGraph
Large Language Model| Groq – GPT-OSS 120B
Retrieval| BM25, Rank-BM25
API Framework| FastAPI
API Server| Uvicorn
Relational Database| PostgreSQL
Document Database| MongoDB
Tracing and Observability| LangSmith
Configuration Management| Python-dotenv
Version Control| Git and GitHub

5. Project Structure

shramii-voice-ai-agent/
│
├── agents/
│   ├── __init__.py
│   ├── calling_agent.py
│   ├── detail_agent.py
│   ├── decision_agent.py
│   └── rag_agent.py
│
├── data/
│   ├── customers.json
│   ├── technicians.json
│   ├── waiting_list.json
│   ├── faq.txt
│   └── hindi_english_examples.jsonl
│
├── database/
│   ├── mongo_db.py
│   └── postgres_db.py
│
├── docs/
│   ├── demo_script.md
│   └── integration_design.md
│
├── tests/
│   ├── __init__.py
│   ├── test_decision_agent.py
│   └── test_scenarios.py
│
├── api.py
├── graph.py
├── main.py
├── requirements.txt
├── .gitignore
└── README.md

6. Database Design

PostgreSQL

PostgreSQL is used to manage structured and relational appointment information.

The database contains six tables:

1. customers: Stores customer information.
2. technicians: Stores technician details and availability.
3. visits: Stores appliance repair visit information.
4. waiting_list: Stores customers waiting for available appointments.
5. call_responses: Stores customer responses during calls.
6. schedules: Stores technician appointment schedules.

A unique constraint on technician, service date, and time slot helps prevent duplicate technician bookings.

MongoDB

MongoDB is used to organize flexible customer interaction and agent decision records.

Collections:

- "call_transcripts"
- "extracted_details"
- "agent_decision_logs"

These collections support storing call transcripts, extracted customer information, and agent decision records.

7. Installation and Setup

Prerequisites

- Python 3.10 or above
- PostgreSQL
- MongoDB
- Git

Clone the Repository

git clone https://github.com/pavanipavani16423-ctrl/shramii-voice-ai-agent.git

cd shramii-voice-ai-agent

Create a Virtual Environment

python -m venv venv

Activate the environment on Windows:

venv\Scripts\activate

Install Dependencies

pip install -r requirements.txt

Configure Environment Variables

Create a ".env" file in the project root directory.

Configure the required environment variables:

GROQ_API_KEY=your_groq_api_key

LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://aws.api.smith.langchain.com
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT=shramii-voice-ai-agent

Configure PostgreSQL and MongoDB connection settings according to your local database setup.

Security: Never upload ".env" files or expose API keys and database credentials publicly.

8. Running the Application

Run the Main Application

python main.py

Run the LangGraph Workflow

python graph.py

The workflow provides options for FAQ queries, appointment confirmation, and free-text customer detail testing.

9. FastAPI Application

The project includes a FastAPI layer that exposes selected workflow functionality through REST API endpoints.

Start the API Server

uvicorn api:app --reload

The API runs locally at:

http://127.0.0.1:8000

Available API Endpoints

Method| Endpoint| Description
GET| "/"| Returns the API welcome message and running status.
GET| "/health"| Checks API health status.
POST| "/faq"| Accepts an FAQ question and invokes the workflow.
POST| "/customer-details"| Accepts customer ID and repair details and invokes the workflow.

Interactive API Documentation

FastAPI automatically provides interactive Swagger documentation.

Open:

http://127.0.0.1:8000/docs

Use the Swagger interface to test the available API endpoints.

Note: The API is currently configured for local development and testing. External deployment and telephony integration are separate enhancements.

10. Testing

Run the scenario test suite:

python -m tests.test_scenarios

The eight test scenarios cover:

1. Customer presses an invalid keypad option.
2. Customer does not answer the call.
3. Customer initially confirms but reports being unavailable.
4. Customer provides an unclear preferred time.
5. All technicians are unavailable for the requested slot.
6. Customer reports a burning smell.
7. Customer asks an unsupported repair-cost question.
8. Customer requests not to receive further calls.

Recorded Test Result: 8 scenarios passed, 0 failed in the recorded test run.

Some scenarios use simplified mock checks, while others exercise the decision agent.

11. Integration Design

The integration design document is available at:

"docs/integration_design.md"

It describes the API architecture, database responsibilities, workflow integration, and failure-handling strategy.

12. Current Implementation Status

The current implementation demonstrates:

- Multi-agent workflow orchestration using LangGraph.
- Appointment response handling.
- Customer repair detail collection.
- Technician assignment and scheduling decisions.
- Waiting-list reassignment and duplicate booking prevention.
- BM25-based FAQ retrieval.
- Groq LLM integration for FAQ response generation.
- PostgreSQL database integration.
- MongoDB interaction record storage.
- FastAPI REST endpoints.
- LangSmith workflow tracing.
- Eight scenario test cases.
- Hindi and English example dataset.
- Project documentation and setup instructions.

13. Future Enhancements

- Integrate speech-to-text and text-to-speech for real-time voice conversations.
- Implement more robust Hindi and English free-text information extraction.
- Extend BM25 retrieval into hybrid keyword and vector retrieval.
- Improve automated end-to-end testing.
- Deploy the FastAPI application to a cloud environment.
- Integrate telephony APIs for real customer calls.
- Improve real-time technician availability and scheduling integration.

14. Conclusion

Shramii Voice AI Agent demonstrates how multi-agent AI workflows can support home appliance repair appointment management.

By combining LangGraph orchestration, specialized AI agents, retrieval-based FAQ assistance, Groq LLM integration, FastAPI, PostgreSQL, MongoDB, and human escalation, the project provides a foundation for intelligent customer-service automation.

15. GitHub Repository

Project Repository:

https://github.com/pavanipavani16423-ctrl/shramii-voice-ai-agent