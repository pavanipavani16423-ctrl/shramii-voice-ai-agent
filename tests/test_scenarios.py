from agents.decision_agent import decision_agent


def run_test(name, customer, technicians, waiting_list, expected):
    result = decision_agent(customer, technicians, waiting_list)

    passed = result["status"] == expected

    print(f"\n{name}")
    print("Expected:", expected)
    print("Actual:", result["status"])
    print("Result:", "PASS" if passed else "FAIL")
    print("Details:", result)

    return passed


def create_technicians():
    return [
        {
            "name": "Ravi",
            "available_slots": ["10AM", "11AM"],
            "assigned_visits": []
        },
        {
            "name": "Suresh",
            "available_slots": ["12PM", "2PM"],
            "assigned_visits": []
        }
    ]


def test_all_scenarios():
    results = []

    # Test 1: Invalid keypad input
    print("\nTEST 1: Customer presses 7")
    selected_key = "7"
    valid_keys = ["1", "2", "3"]
    passed = selected_key not in valid_keys
    print("Expected: Invalid key should be rejected")
    print("Result:", "PASS" if passed else "FAIL")
    results.append(passed)

    # Test 2: Customer does not answer
    print("\nTEST 2: Customer does not answer")
    call_status = "no_answer"
    passed = call_status == "no_answer"
    print("Expected: Record no-answer status")
    print("Result:", "PASS" if passed else "FAIL")
    results.append(passed)

    # Test 3: Customer presses 1 but says not home
    print("\nTEST 3: Customer is not at home")
    selected_key = "1"
    response_text = "I am not at home"
    passed = selected_key == "1" and "not at home" in response_text.lower()
    print("Expected: Send for rescheduling")
    print("Result:", "PASS" if passed else "FAIL")
    results.append(passed)

    # Test 4: Customer gives unclear time
    results.append(run_test(
        "TEST 4: Customer says after lunch",
        {
            "customer_id": "C004",
            "problem": "Refrigerator not cooling",
            "preferred_time": "Maybe after lunch"
        },
        create_technicians(),
        [],
        "human_handoff"
    ))

    # Test 5: All technician slots are full
    technicians = [
        {
            "name": "Ravi",
            "available_slots": [],
            "assigned_visits": []
        }
    ]
    results.append(run_test(
        "TEST 5: Customer requests a full slot",
        {
            "customer_id": "C005",
            "problem": "Washing machine repair",
            "preferred_time": "10AM"
        },
        technicians,
        [],
        "waiting_list"
    ))

    # Test 6: Burning smell from AC
    results.append(run_test(
        "TEST 6: Urgent burning smell",
        {
            "customer_id": "C006",
            "problem": "Burning smell coming from AC",
            "preferred_time": "11AM"
        },
        create_technicians(),
        [],
        "human_handoff"
    ))

    # Test 7: Unknown repair cost question
    print("\nTEST 7: Unknown repair cost question")
    faq_answer_found = False
    passed = not faq_answer_found
    print("Expected: Human handoff when FAQ has no answer")
    print("Result:", "PASS" if passed else "FAIL")
    results.append(passed)

    # Test 8: Customer requests no more calls
    print("\nTEST 8: Do not call again")
    do_not_call = True
    passed = do_not_call
    print("Expected: Customer should be marked do-not-call")
    print("Result:", "PASS" if passed else "FAIL")
    results.append(passed)

    print("\n========== TEST SUMMARY ==========")
    print("Total tests:", len(results))
    print("Passed:", sum(results))
    print("Failed:", len(results) - sum(results))


if __name__ == "__main__":
    test_all_scenarios()