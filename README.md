\# Shramii Voice AI Agent



\## 1. Project Overview



Shramii Voice AI Agent is an AI-based home appliance repair appointment management system.



It helps customers confirm, cancel, or reschedule appointments, collect appliance repair details, answer frequently asked questions, and assign technicians.



The system uses LangGraph to coordinate multiple agents.



\## 2. Technologies Used



\- Python

\- LangChain

\- LangGraph

\- LangSmith

\- BM25 Retrieval

\- PostgreSQL

\- MongoDB

\- Python-dotenv



\## 3. Project Structure



```text

shramii-voice-ai-agent/

│

├── agents/

│   ├── calling\_agent.py

│   ├── detail\_agent.py

│   ├── decision\_agent.py

│   └── rag\_agent.py

│

├── data/

│   └── faq.txt

│

├── database/

├── docs/

├── tests/

│   ├── test\_decision\_agent.py

│   └── test\_scenarios.py

│

├── graph.py

├── main.py

├── requirements.txt

├── README.md

└── .env

