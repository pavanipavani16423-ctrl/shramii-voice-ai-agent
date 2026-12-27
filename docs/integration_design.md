\# Shramii Voice AI Agent – Integration Design



\## 1. System Overview



Shramii Voice AI Agent manages home appliance repair appointments using multiple AI agents coordinated through LangGraph.



\## 2. Integration Components



| Component | Purpose |

|---|---|

| Customer Interface | Receives customer responses |

| Calling Agent | Handles confirmation, cancellation and rescheduling |

| Detail Agent | Collects appliance and customer details |

| Decision Agent | Checks technician availability |

| RAG Agent | Retrieves answers from the FAQ knowledge base |

| LangGraph | Coordinates agent execution |

| PostgreSQL | Stores customers, visits and schedules |

| MongoDB | Stores transcripts and agent decision logs |

| LangSmith | Intended for tracing and monitoring |



\## 3. API and Webhook Design



The proposed system can use REST APIs and webhooks.



\- POST /appointments/confirm – Confirm an appointment.

\- POST /appointments/cancel – Cancel an appointment.

\- POST /appointments/reschedule – Request rescheduling.

\- POST /customer/details – Submit appliance repair details.

\- POST /faq – Ask a frequently asked question.

\- POST /webhooks/call-response – Receive customer call responses.



These endpoints describe the planned integration. They are not currently implemented as live API endpoints.



\## 4. Database Integration



\*\*PostgreSQL\*\*



Stores structured information:

\- Customers

\- Technicians

\- Visits

\- Waiting list

\- Call responses

\- Final schedules



A unique constraint on technician ID, service date and time slot prevents duplicate technician bookings.



\*\*MongoDB\*\*



Stores flexible information:

\- Call transcripts

\- Extracted customer details

\- Agent decision logs



\## 5. Workflow



1\. Customer receives an appointment call.

2\. Calling Agent records the customer's response.

3\. Detail Agent collects appliance repair information.

4\. RAG Agent retrieves answers to FAQ questions.

5\. Decision Agent checks technician availability.

6\. Available appointments are assigned.

7\. Unavailable slots are added to the waiting list.

8\. Urgent or unclear cases are sent for human assistance.

9\. Appointment and decision information is stored in the databases.



\## 6. Failure Handling



| Failure | Handling |

|---|---|

| No customer response | Record no-answer status |

| Invalid keypad input | Request valid input |

| Missing customer details | Ask for missing information |

| Urgent appliance issue | Human handoff |

| Unknown FAQ question | Human handoff |

| Technician unavailable | Add to waiting list |

| Database connection failure | Log error and retry |

| Duplicate booking | Reject duplicate slot |



\## 7. Workflow Diagram



```mermaid

flowchart TD

&#x20;   A\[Customer Call] --> B\[Calling Agent]

&#x20;   B --> C\[Detail Agent]

&#x20;   C --> D\[LangGraph Workflow]

&#x20;   D --> E\[RAG Agent]

&#x20;   D --> F\[Decision Agent]

&#x20;   F --> G{Technician Available?}

&#x20;   G -->|Yes| H\[Assign Technician]

&#x20;   G -->|No| I\[Waiting List]

&#x20;   F --> J{Urgent or Unclear?}

&#x20;   J -->|Yes| K\[Human Handoff]

&#x20;   H --> L\[PostgreSQL]

&#x20;   I --> L

&#x20;   K --> M\[MongoDB Decision Log]

&#x20;   E --> N\[FAQ Response]

