Shramii Voice AI Agent – 3-Minute Demo



1\. Project Introduction



Shramii Voice AI Agent is an AI-based home appliance repair appointment management system. It helps customers confirm, cancel, or reschedule appointments and collect repair details.



2\. Technologies



\- Python

\- LangChain and LangGraph

\- LangSmith

\- BM25-based FAQ retrieval

\- PostgreSQL

\- MongoDB



3\. Live Workflow Demo



1\. Run "python graph.py".

2\. Select option 2 for appointment confirmation.

3\. Respond to the confirmation prompt.

4\. Show the detail collection result.

5\. Show the technician assignment result.



The workflow demonstrates coordination between the calling, detail, decision, and FAQ agents.



4\. Test Results



Run "python -m tests.test\_scenarios".



The eight scenario checks pass, covering wrong key, no answer, cancellation, unclear time, unavailable slot, urgent issue, unknown FAQ, and do-not-call request.



5\. Database Demonstration



\- PostgreSQL stores customer, technician, visit, waiting-list, call-response, and schedule records.

\- A unique technician/date/time-slot constraint helps prevent double booking.

\- MongoDB stores call transcripts, extracted details, and agent decision logs.

\- A human-handoff filter identifies cases requiring staff attention.



6\. Current Limitations



The current project demonstrates a simulated calling workflow. Live telephony, deployed API/webhook integration, automatic database integration, and complete Hindi speech recognition are not implemented.



LangSmith client connectivity works, but trace submission currently returns HTTP 403. Successful trace submission has not been verified.



7\. Conclusion



This project demonstrates a modular multi-agent appointment-management workflow with FAQ retrieval, technician assignment, database design, and scenario testing.

