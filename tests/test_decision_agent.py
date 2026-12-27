from agents.decision_agent import decision_agent

technicians = [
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
]

waiting_list = []

# Test 1: Available technician
customer = {
    "customer_id": "C001",
    "problem": "AC is not cooling",
    "preferred_time": "10AM"
}

result = decision_agent(customer, technicians, waiting_list)
print("TEST 1:", result)

# Test 2: Urgent problem
customer = {
    "customer_id": "C002",
    "problem": "Burning smell from AC",
    "preferred_time": "11AM"
}

result = decision_agent(customer, technicians, waiting_list)
print("TEST 2:", result)

# Test 3: Full slot
customer = {
    "customer_id": "C003",
    "problem": "Washing machine repair",
    "preferred_time": "10AM"
}

result = decision_agent(customer, technicians, waiting_list)
print("TEST 3:", result)

# Test 4: Unclear time
customer = {
    "customer_id": "C004",
    "problem": "Refrigerator not cooling",
    "preferred_time": "Maybe after lunch"
}

result = decision_agent(customer, technicians, waiting_list)
print("TEST 4:", result)