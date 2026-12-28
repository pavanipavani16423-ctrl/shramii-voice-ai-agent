import pytest
from agents.decision_agent import (
    decision_agent,
    generate_tomorrow_schedule
)


def create_technicians():
    return [
        {
            "name": "Ravi",
            "available_slots": ["10AM", "11AM"],
            "assigned_visits": []
        },
        {
            "name": "Suresh",
            "available_slots": ["12PM"],
            "assigned_visits": []
        }
    ]


# TEST 1: Available technician assignment
def test_available_technician_assignment():
    technicians = create_technicians()

    result = decision_agent(
        {"customer_id": "C001", "problem": "AC repair",
         "preferred_time": "10AM"},
        technicians, []
    )

    assert result["status"] == "assigned"
    assert result["assignment"]["technician"] == "Ravi"


# TEST 2: No available slot
def test_no_available_slot():
    result = decision_agent(
        {"customer_id": "C002", "problem": "AC repair",
         "preferred_time": "5PM"},
        create_technicians(), []
    )

    assert result["status"] == "waiting_list"


# TEST 3: Urgent safety issue
def test_urgent_issue_human_handoff():
    result = decision_agent(
        {"customer_id": "C003", "problem": "Burning smell from AC",
         "preferred_time": "10AM"},
        create_technicians(), []
    )

    assert result["status"] == "human_handoff"
    assert "Urgent" in result["reason"]


# TEST 4: Unclear preferred time
def test_unclear_time_human_handoff():
    result = decision_agent(
        {"customer_id": "C004", "problem": "Fridge repair",
         "preferred_time": "Maybe after lunch"},
        create_technicians(), []
    )

    assert result["status"] == "human_handoff"


# TEST 5: Missing preferred time
def test_missing_time_human_handoff():
    result = decision_agent(
        {"customer_id": "C005", "problem": "Washing machine repair"},
        create_technicians(), []
    )

    assert result["status"] == "human_handoff"


# TEST 6: Cancelled slot filled from waiting list
def test_cancelled_slot_filled_from_waiting_list():
    technicians = [
        {"name": "Ravi", "available_slots": [], "assigned_visits": []}
    ]

    visits = [
        {
            "customer_id": "C006",
            "problem": "AC repair",
            "technician": "Ravi",
            "preferred_time": "10AM",
            "status": "cancelled"
        }
    ]

    waiting_list = [
        {
            "customer_id": "W001",
            "problem": "Fridge repair",
            "preferred_time": "10AM"
        }
    ]

    result = generate_tomorrow_schedule(
        visits, technicians, waiting_list
    )

    assert any(
        item["customer_id"] == "W001"
        and item["status"] == "assigned_from_waiting_list"
        for item in result["schedule"]
    )


# TEST 7: Duplicate technician/time booking prevention
def test_duplicate_booking_prevention():
    technicians = [
        {"name": "Ravi", "available_slots": ["10AM"],
         "assigned_visits": []}
    ]

    visits = [
        {
            "customer_id": "C007",
            "problem": "AC repair",
            "technician": "Ravi",
            "preferred_time": "10AM",
            "status": "booked"
        },
        {
            "customer_id": "C008",
            "problem": "Fridge repair",
            "technician": "Ravi",
            "preferred_time": "10AM",
            "status": "booked"
        }
    ]

    result = generate_tomorrow_schedule(visits, technicians, [])

    assert len(result["schedule"]) == 1
    assert result["duplicate_booking_check"] == "PASSED"
    assert any(
        item["customer_id"] == "C008"
        and item["status"] == "human_handoff"
        for item in result["decisions"]
    )


# TEST 8: Urgent waiting-list case
def test_urgent_waiting_list_handoff():
    waiting_list = [
        {
            "customer_id": "W008",
            "problem": "Smoke coming from washing machine",
            "preferred_time": "10AM"
        }
    ]

    result = generate_tomorrow_schedule(
        [], create_technicians(), waiting_list
    )

    assert any(
        item["customer_id"] == "W008"
        and item["status"] == "human_handoff"
        for item in result["decisions"]
    )


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])