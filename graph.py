from dotenv import load_dotenv
load_dotenv()
from typing import TypedDict
from langgraph.graph import StateGraph, START, END

from agents.calling_agent import calling_agent
from agents.detail_agent import detail_agent
from agents.decision_agent import decision_agent
from agents.rag_agent import rag_agent


class AgentState(TypedDict, total=False):
    customer_name: str
    customer_id: str
    choice: str
    question: str
    appliance: str
    problem: str
    location: str
    landmark: str
    preferred_time: str
    technicians: list
    waiting_list: list
    call_result: dict
    detail_result: dict
    decision_result: dict
    rag_result: dict
    customer_details: dict
    final_status: str


# Decide whether to answer an FAQ question or process an appointment.
def start_router(state: AgentState):
    if state.get("question"):
        return "faq"
    return "calling"


# RAG node
def rag_node(state: AgentState):
    result = rag_agent(state["question"])

    return {
        "rag_result": result,
        "final_status": result["status"]
    }


def route_after_rag(state: AgentState):
    if state["rag_result"]["status"] == "answered":
        return "end"
    return "human_handoff"


def human_handoff_node(state: AgentState):
    return {
        "final_status": "human_handoff"
    }


# Calling node
def calling_node(state: AgentState):
    result = calling_agent(
        state["customer_name"],
        state["customer_id"],
        state.get("choice")
    )

    return {
        "call_result": result,
        "final_status": result["status"]
    }


def route_after_call(state: AgentState):
    status = state["call_result"]["status"]

    if status == "confirmed":
        return "collect_details"

    return "end"


# Detail collection node
def detail_node(state: AgentState):
    result = detail_agent(
        state.get("appliance", ""),
        state.get("problem", ""),
        state.get("location", ""),
        state.get("landmark", ""),
        state.get("preferred_time", "")
    )

    customer_details = result["details"]
    customer_details["customer_id"] = state["customer_id"]

    return {
        "detail_result": result,
        "customer_details": customer_details,
        "final_status": result["status"]
    }


def route_after_details(state: AgentState):
    if state["detail_result"]["status"] == "complete":
        return "make_decision"

    return "end"


# Decision node
def decision_node(state: AgentState):
    result = decision_agent(
        state["customer_details"],
        state["technicians"],
        state["waiting_list"]
    )

    return {
        "decision_result": result,
        "final_status": result["status"]
    }


# Build LangGraph workflow
builder = StateGraph(AgentState)

builder.add_node("rag", rag_node)
builder.add_node("human_handoff", human_handoff_node)
builder.add_node("calling", calling_node)
builder.add_node("details", detail_node)
builder.add_node("decision", decision_node)

builder.add_conditional_edges(
    START,
    start_router,
    {
        "faq": "rag",
        "calling": "calling"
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
        "collect_details": "details",
        "end": END
    }
)

builder.add_conditional_edges(
    "details",
    route_after_details,
    {
        "make_decision": "decision",
        "end": END
    }
)

builder.add_edge("decision", END)

app = builder.compile()


if __name__ == "__main__":

    print("\n--- Voice AI Agent System ---")
    print("1. Customer FAQ question")
    print("2. Appointment confirmation")

    mode = input("\nChoose option (1 or 2): ").strip()

    if mode == "1":

        question = input("\nCustomer question: ")

        result = app.invoke({
            "question": question
        })

        print("\n========== FINAL RESULT ==========")
        print(result)

    elif mode == "2":

        initial_state = {
            "customer_name": "Pavani",
            "customer_id": "C001",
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

        print("\n========== FINAL RESULT ==========")
        print(result)

    else:
        print("Invalid option. Please choose 1 or 2.")