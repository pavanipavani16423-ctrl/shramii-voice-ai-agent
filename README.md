Shramii Voice AI Agent

AI-Powered Home Appliance Repair Appointment Management System

1. Project Overview

Shramii Voice AI Agent is an AI-powered appointment management system designed to simplify home appliance repair services through an intelligent multi-agent workflow.

The system helps customers confirm, cancel, or reschedule appointments, provide appliance repair details, receive answers to frequently asked questions, and escalate urgent issues to human support.

The application uses Python, LangChain, and LangGraph to coordinate specialized agents and manage customer interactions.

2. Key Features

- Calling Agent: Handles appointment confirmation, cancellation, rescheduling, no-answer scenarios, and invalid keypad responses.
- Detail Agent: Collects appliance information, repair problems, customer location, nearby landmarks, and preferred appointment times.
- Decision Agent: Evaluates technician availability and assigns appointments based on available time slots.
- RAG-Based FAQ Assistant: Retrieves relevant information from the appliance repair FAQ knowledge base using BM25 retrieval.
- Human Handoff: Escalates urgent issues, unclear responses, and unsupported questions for human assistance.
- Multi-Agent Workflow: Coordinates specialized agents using LangGraph.
- Multilingual Dataset: Includes Hindi and English customer interaction examples in JSONL format.
- Database Design: Uses PostgreSQL and MongoDB for structured appointment data and interaction records.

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

4. Technology Stack

Category| Technologies
Programming Language| Python
Agent Framework| LangChain
Workflow Orchestration| LangGraph
Retrieval| BM25, Rank-BM25
Relational Database| PostgreSQL
Document Database| MongoDB
Tracing and Observability| LangSmith
Environment Management| Python Virtual Environment
Configuration| Python-dotenv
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
├── graph.py
├── main.py
├── requirements.txt
├── .gitignore
└── README.md

6. Database Design

PostgreSQL

PostgreSQL is used to manage structured and relational appointment information.

The database contains six tables:

1. "customers" – Stores customer information.
2. "technicians" – Stores technician details and availability.
3. "visits" – Stores appliance repair visit information.
4. "waiting_list" – Stores customers waiting for available appointments.
5. "call_responses" – Stores customer responses during calls.
6. "schedules" – Stores technician appointment schedules.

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

Add the required configuration:

LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://apac.api.smith.langchain.com
LANGSMITH_API_KEY=your_api_key
LANGSMITH_PROJECT=shramii-voice-ai-agent

Configure PostgreSQL and MongoDB connection settings if required by your local environment.

Security: Never upload your ".env" file or expose API keys and database credentials publicly.

8. Running the Application

Run the main application:

python main.py

Run the LangGraph workflow:

python graph.py

The workflow provides options for FAQ queries, appointment confirmation, and free-text customer detail testing.

9. Testing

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

Recorded test result: 8 scenarios passed, 0 failed in the recorded test run.

Some scenarios use simplified mock checks, while others exercise the decision agent.

10. Integration Design

The integration design document is available at:

"docs/integration_design.md"

It describes the proposed API and webhook architecture, database responsibilities, workflow integration, and failure-handling strategy.

11. Current Implementation Status

The current implementation demonstrates:

- Multi-agent workflow orchestration using LangGraph.
- Appointment response handling.
- Customer repair detail collection.
- Technician assignment and escalation decisions.
- BM25-based FAQ retrieval.
- PostgreSQL database schema and sample records.
- MongoDB collections and sample documents.
- Eight scenario test cases.
- Hindi and English example dataset.
- Project documentation and setup instructions.

12. Future Enhancements

- Integrate speech-to-text and text-to-speech for real-time voice conversations.
- Implement more robust Hindi and English free-text information extraction.
- Extend BM25 retrieval into hybrid keyword and vector retrieval.
- Integrate automated scheduling and waiting-list allocation with PostgreSQL.
- Improve automated end-to-end testing.
- Complete and verify LangSmith trace submission.
- Integrate telephony APIs for real customer calls.

13. Conclusion

Shramii Voice AI Agent demonstrates how multi-agent AI workflows can support home appliance repair appointment management.

By combining LangGraph orchestration, specialized agents, retrieval-based FAQ assistance, structured database design, and human escalation, this project provides a foundation for intelligent customer-service automation.

14. GitHub Repository

Project Repository:

https://github.com/pavanipavani16423-ctrl/shramii-voice-ai-agent