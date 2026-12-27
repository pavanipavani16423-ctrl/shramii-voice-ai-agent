def decision_agent(customer_details, technicians, waiting_list):
    """
    Assign a repair appointment to an available technician.
    Handles urgent cases, unclear requests and full slots.
    """

    problem = customer_details.get("problem", "").lower()
    preferred_time = customer_details.get("preferred_time", "").strip()
    customer_id = customer_details.get("customer_id", "C001")

    # Rule 1: Urgent safety issue
    urgent_keywords = ["burning smell", "smoke", "fire", "sparking"]

    if any(word in problem for word in urgent_keywords):
        return {
            "status": "human_handoff",
            "reason": "Urgent safety issue reported by customer.",
            "customer_id": customer_id
        }

    # Rule 2: Customer does not provide a clear time
    unclear_times = ["maybe", "sometime", "after lunch", "not sure"]

    if not preferred_time or any(
        word in preferred_time.lower() for word in unclear_times
    ):
        return {
            "status": "human_handoff",
            "reason": "Customer's preferred time is unclear.",
            "customer_id": customer_id
        }

    # Rule 3: Find an available technician
    for technician in technicians:
        if preferred_time in technician["available_slots"]:
            technician["available_slots"].remove(preferred_time)

            assignment = {
                "customer_id": customer_id,
                "technician": technician["name"],
                "time": preferred_time,
                "status": "assigned"
            }

            technician["assigned_visits"].append(assignment)

            return {
                "status": "assigned",
                "reason": "Technician and requested time slot are available.",
                "assignment": assignment
            }

    # Rule 4: No technician available - add to waiting list
    waiting_entry = {
        "customer_id": customer_id,
        "preferred_time": preferred_time,
        "status": "waiting"
    }

    waiting_list.append(waiting_entry)

    return {
        "status": "waiting_list",
        "reason": "All technicians are busy during the requested time.",
        "customer_id": customer_id
    }