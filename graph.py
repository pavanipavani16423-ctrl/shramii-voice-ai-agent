from dotenv import load_dotenv
load_dotenv()

from datetime import date
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from agents.calling_agent import calling_agent
from agents.detail_agent import detail_agent
from agents.decision_agent import (
    decision_agent,
    generate_tomorrow_schedule
)
from agents.rag_agent import rag_agent

from database.mongo_db import (
    save_call_transcript,
    save_extracted_details,
    save_decision_log
)

from database.postgres_db import save_customer_visit


class AgentState(TypedDict, total=False):
    customer_name: str
    customer_id: str
    choice: str
    question: str
    message: str
    appliance: str
    problem: str
    location: str
    landmark: str
    preferred_time: str
    technicians: list
    waiting_list: list
    visits: list
    call_result: dict
    detail_result: dict
    decision_result: dict
    schedule_result: dict
    rag_result: dict
    customer_details: dict
    final_status: str


def safe_mongo_save(save_function, data):
    """Save data to MongoDB without stopping the workflow."""
    try:
        save_function(data)
        print("MongoDB: Data saved successfully.")
    except Exception as error:
        print("MongoDB save warning:", error)


def safe_postgres_save(customer_details, customer_name):
    """Save a completed customer visit to PostgreSQL."""
    try:
        saved = save_customer_visit(
            customer_name=customer_name,
            appliance_problem=customer_details.get("problem", ""),
            address_landmark=(
                customer_details.get("landmark")
                or customer_details.get("location")
                or ""
            ),
            visit_date=date.today(),
            time_slot=customer_details.get("preferred_time", "")
        )

        if saved:
            print("PostgreSQL: Customer visit saved successfully.")
        else:
            print("PostgreSQL: Visit was not saved.")

    except Exception as error:
        print("PostgreSQL save warning:", error)


def start_router(state):
    if state.get("visits") is not None:
        return "schedule"
    if state.get("question"):
        return "faq"
    if state.get("message"):
        return "details"
    return "calling"


# FAQ Agent
def rag_node(state):
    result = rag_agent(state["question"])

    if result["status"] == "human_handoff":
        safe_mongo_save(save_decision_log, {
            "customer_id": state.get("customer_id", "UNKNOWN"),
            "decision": "human_handoff",
            "status": "human_handoff",
            "reason": result.get(
                "reason",
                "FAQ requires human support"
            )
        })

    return {
        "rag_result": result,
        "final_status": result["status"]
    }


def route_after_rag(state):
    if state["rag_result"]["status"] == "answered":
        return "end"
    return "human_handoff"


# Human handoff
def human_handoff_node(state):
    return {"final_status": "human_handoff"}


# Calling Agent
def calling_node(state):
    result = calling_agent(
        state.get("customer_name", "Customer"),
        state.get("customer_id", "C001"),
        state.get("choice")
    )

    safe_mongo_save(save_call_transcript, {
        "customer_id": state.get("customer_id", "C001"),
        "customer_name": state.get("customer_name", "Customer"),
        "transcript": result.get("message", ""),
        "customer_input": str(state.get("choice", "")),
        "follow_up": result.get("follow_up"),
        "status": result.get("status"),
        "timestamp": result.get("timestamp")
    })

    return {
        "call_result": result,
        "final_status": result["status"]
    }


def route_after_call(state):
    if state["call_result"]["status"] == "confirmed":
        return "details"
    return "end"


# Detail Agent
def detail_node(state):
    if state.get("message"):
        result = detail_agent(message=state["message"])
    else:
        result = detail_agent(
            appliance=state.get("appliance", ""),
            problem=state.get("problem", ""),
            location=state.get("location", ""),
            landmark=state.get("landmark", ""),
            preferred_time=state.get("preferred_time", "")
        )

    customer_details = result["details"].copy()
    customer_details["customer_id"] = state.get(
        "customer_id", "C001"
    )

    safe_mongo_save(save_extracted_details, {
        "customer_id": state.get("customer_id", "C001"),
        "details": customer_details,
        "status": result.get("status")
    })

    # Save completed structured appointment details to PostgreSQL.
    # Free-text extraction tests are not saved as appointments.
    if result.get("status") == "complete" and not state.get("message"):
        customer_details.setdefault(
            "problem", state.get("problem", "")
        )
        customer_details.setdefault(
            "landmark", state.get("landmark", "")
        )
        customer_details.setdefault(
            "location", state.get("location", "")
        )
        customer_details.setdefault(
            "preferred_time", state.get("preferred_time", "")
        )

        safe_postgres_save(
            customer_details,
            state.get("customer_name", "")
        )

    return {
        "detail_result": result,
        "customer_details": customer_details,
        "final_status": result["status"]
    }


def route_after_details(state):
    if state.get("message"):
        return "end"

    status = state["detail_result"]["status"]

    if status == "complete":
        return "decision"

    return "human_handoff"


# Individual appointment decision
def decision_node(state):
    result = decision_agent(
        state["customer_details"],
        state.get("technicians", []),
        state.get("waiting_list", [])
    )

    safe_mongo_save(save_decision_log, {
        "customer_id": state.get("customer_id", "C001"),
        "decision": result.get("status"),
        "status": result.get("status"),
        "decision_details": result
    })

    return {
        "decision_result": result,
        "final_status": result["status"]
    }


# Full schedule generation
def schedule_node(state):
    result = generate_tomorrow_schedule(
        visits=state.get("visits", []),
        technicians=state.get("technicians", []),
        waiting_list=state.get("waiting_list", [])
    )

    safe_mongo_save(save_decision_log, {
        "decision": "schedule_generated",
        "status": "schedule_generated",
        "schedule_details": result
    })

    return {
        "schedule_result": result,
        "final_status": "schedule_generated"
    }


# Build LangGraph workflow
builder = StateGraph(AgentState)

builder.add_node("rag", rag_node)
builder.add_node("human_handoff", human_handoff_node)
builder.add_node("calling", calling_node)
builder.add_node("details", detail_node)
builder.add_node("decision", decision_node)
builder.add_node("schedule", schedule_node)

builder.add_conditional_edges(
    START,
    start_router,
    {
        "faq": "rag",
        "calling": "calling",
        "details": "details",
        "schedule": "schedule"
    }
)

builder.add_conditional_edges(
    "rag",
    route_after_rag,
    {
        "end": END,
        "human_handoff": "human_handoff"
    }
)

builder.add_edge("human_handoff", END)

builder.add_conditional_edges(
    "calling",
    route_after_call,
    {
        "details": "details",
        "end": END
    }
)

builder.add_conditional_edges(
    "details",
    route_after_details,
    {
        "decision": "decision",
        "human_handoff": "human_handoff",
        "end": END
    }
)

builder.add_edge("decision", END)
builder.add_edge("schedule", END)

app = builder.compile()


if __name__ == "__main__":
    import json

    print("\n========== SHRAMII VOICE AI AGENT ==========")
    print("1. Customer FAQ question")
    print("2. Appointment confirmation")
    print("3. Test free-text customer details")

    mode = input("\nChoose option (1, 2 or 3): ").strip()

    if mode == "1":
        question = input("\nCustomer question: ")
        result = app.invoke({"question": question})

    elif mode == "2":
        initial_state = {
            "customer_name": "Ravi Kumar",
            "customer_id": "1",
            "choice": "1",
            "appliance": "Air Conditioner",
            "problem": "AC is not cooling",
            "location": "Tirupati",
            "landmark": "Near bus stand",
            "preferred_time": "10AM",
            "technicians": [
                {
                    "name": "Ravi",
                    "available_slots": ["10AM", "11AM"],
                    "assigned_visits": []
                },
                {
                    "name": "Suresh",
                    "available_slots": ["12PM", "2PM"],
                    "assigned_visits": []
                },
                {
                    "name": "Kiran",
                    "available_slots": ["3PM", "4PM"],
                    "assigned_visits": []
                }
            ],
            "waiting_list": []
        }

        result = app.invoke(initial_state)

    elif mode == "3":
        message = input("\nEnter the customer's message: ")

        result = app.invoke({
            "customer_id": "C001",
            "message": message
        })

    else:
        print("Invalid option.")
        raise SystemExit

    print("\n========== FINAL WORKFLOW RESULT ==========")
    print(json.dumps(result, indent=4, ensure_ascii=False))