from datetime import date, timedelta
import json


URGENT_KEYWORDS = [
    "burning smell", "smoke", "fire", "sparking",
    "gas leak", "మంట", "పొగ", "आग", "धुआं"
]

UNCLEAR_TIME_KEYWORDS = [
    "maybe", "sometime", "not sure", "after lunch", "anytime"
]


def is_urgent(problem):
    problem = str(problem).lower()
    return any(word in problem for word in URGENT_KEYWORDS)


def is_unclear_time(preferred_time):
    preferred_time = str(preferred_time).lower()
    return (
        not preferred_time
        or any(word in preferred_time for word in UNCLEAR_TIME_KEYWORDS)
    )


def decision_agent(customer_details, technicians, waiting_list):
    """Assign one customer to an available technician."""

    customer_id = customer_details.get("customer_id", "C001")
    problem = customer_details.get("problem", "")
    preferred_time = customer_details.get("preferred_time", "").strip()

    if is_urgent(problem):
        return {
            "status": "human_handoff",
            "reason": "Urgent safety issue requires human support.",
            "customer_id": customer_id
        }

    if is_unclear_time(preferred_time):
        return {
            "status": "human_handoff",
            "reason": "Customer's preferred time is unclear.",
            "customer_id": customer_id
        }

    for technician in technicians:
        technician.setdefault("available_slots", [])
        technician.setdefault("assigned_visits", [])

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

    waiting_list.append({
        "customer_id": customer_id,
        "preferred_time": preferred_time,
        "problem": problem,
        "status": "waiting"
    })

    return {
        "status": "waiting_list",
        "reason": "All technicians are busy during the requested time.",
        "customer_id": customer_id
    }


def generate_tomorrow_schedule(visits, technicians, waiting_list):
    """
    Generate tomorrow's schedule.

    Respect preassigned technicians, release cancelled slots,
    fill released slots from the waiting list and prevent
    duplicate technician/time bookings.
    """

    tomorrow = (
        date.today() + timedelta(days=1)
    ).isoformat()

    schedule = []
    decisions = []
    freed_slots = []
    remaining_waiting_list = []

    for technician in technicians:
        technician.setdefault("available_slots", [])
        technician.setdefault("assigned_visits", [])

    # Clear previous demo assignments so the function can
    # be run repeatedly with the same sample data.
    for technician in technicians:
        technician["assigned_visits"] = []

    occupied_slots = set()

    # Step 1: Release cancelled appointments.
    for visit in visits:
        if str(visit.get("status", "")).lower() != "cancelled":
            continue

        technician_name = visit.get("technician")
        preferred_time = visit.get("preferred_time", "")

        technician = next(
            (t for t in technicians if t["name"] == technician_name),
            None
        )

        if technician is None or not preferred_time:
            decisions.append({
                "customer_id": visit.get("customer_id"),
                "status": "human_handoff",
                "reason": "Cancelled appointment has invalid slot information."
            })
            continue

        slot = (technician_name, preferred_time)

        if slot not in occupied_slots:
            if preferred_time not in technician["available_slots"]:
                technician["available_slots"].append(preferred_time)

            if not any(
                s["technician"] == technician_name
                and s["time"] == preferred_time
                for s in freed_slots
            ):
                freed_slots.append({
                    "technician": technician_name,
                    "time": preferred_time
                })

        decisions.append({
            "customer_id": visit.get("customer_id"),
            "status": "cancelled",
            "reason": "Appointment cancelled; slot released for reassignment."
        })

    # Step 2: Assign all active booked visits.
    for visit in visits:
        status = str(visit.get("status", "")).lower()

        if status == "cancelled":
            continue

        customer_id = visit.get("customer_id")
        problem = visit.get("problem", "")
        preferred_time = visit.get("preferred_time", "")
        requested_technician = visit.get("technician")

        if status in ["human_handoff", "do_not_call"]:
            decisions.append({
                "customer_id": customer_id,
                "status": status,
                "reason": "Visit requires manual handling or no further contact."
            })
            continue

        if is_urgent(problem):
            decisions.append({
                "customer_id": customer_id,
                "status": "human_handoff",
                "reason": "Urgent safety issue requires human support."
            })
            continue

        if is_unclear_time(preferred_time):
            decisions.append({
                "customer_id": customer_id,
                "status": "human_handoff",
                "reason": "Customer's preferred time is unclear."
            })
            continue

        # Respect an existing technician assignment.
        if requested_technician:
            candidates = [
                t for t in technicians
                if t["name"] == requested_technician
            ]
        else:
            candidates = technicians

        assigned = False

        for technician in candidates:
            slot = (technician["name"], preferred_time)

            if (
                preferred_time in technician["available_slots"]
                and slot not in occupied_slots
            ):
                technician["available_slots"].remove(preferred_time)
                occupied_slots.add(slot)

                assignment = {
                    "customer_id": customer_id,
                    "customer_name": visit.get("customer_name", ""),
                    "appliance": visit.get("appliance", ""),
                    "problem": problem,
                    "technician": technician["name"],
                    "time": preferred_time,
                    "date": tomorrow,
                    "status": "assigned"
                }

                technician["assigned_visits"].append(assignment)
                schedule.append(assignment)

                decisions.append({
                    "customer_id": customer_id,
                    "status": "assigned",
                    "reason": "Assigned to the designated technician's available slot."
                })

                assigned = True
                break

        if not assigned:
            decisions.append({
                "customer_id": customer_id,
                "status": "human_handoff",
                "reason": "Requested technician or time slot is unavailable; manual review required."
            })

    # Step 3: Fill released slots from waiting list.
    for customer in waiting_list:
        customer_id = customer.get("customer_id")
        problem = customer.get("problem", "")
        requested_time = customer.get("preferred_time", "")

        if is_urgent(problem):
            decisions.append({
                "customer_id": customer_id,
                "status": "human_handoff",
                "reason": "Urgent waiting-list case requires human support."
            })
            continue

        if is_unclear_time(requested_time):
            remaining_waiting_list.append(customer)
            decisions.append({
                "customer_id": customer_id,
                "status": "human_handoff",
                "reason": "Waiting-list customer's preferred time is unclear."
            })
            continue

        assigned = False

        for freed_slot in list(freed_slots):
            if freed_slot["time"] != requested_time:
                continue

            technician = next(
                (
                    t for t in technicians
                    if t["name"] == freed_slot["technician"]
                ),
                None
            )

            if technician is None:
                continue

            slot = (technician["name"], requested_time)

            if (
                requested_time in technician["available_slots"]
                and slot not in occupied_slots
            ):
                technician["available_slots"].remove(requested_time)
                occupied_slots.add(slot)

                assignment = {
                    "customer_id": customer_id,
                    "customer_name": customer.get("customer_name", ""),
                    "appliance": customer.get("appliance", ""),
                    "problem": problem,
                    "technician": technician["name"],
                    "time": requested_time,
                    "date": tomorrow,
                    "status": "assigned_from_waiting_list"
                }

                technician["assigned_visits"].append(assignment)
                schedule.append(assignment)

                freed_slots.remove(freed_slot)

                decisions.append({
                    "customer_id": customer_id,
                    "status": "assigned_from_waiting_list",
                    "reason": "Cancelled appointment slot successfully filled from waiting list."
                })

                assigned = True
                break

        if not assigned:
            remaining_waiting_list.append(customer)

            decisions.append({
                "customer_id": customer_id,
                "status": "waiting_list",
                "reason": "No matching released slot is available."
            })

    # Step 4: Verify no duplicate technician/time bookings.
    all_slots = [
        (item["technician"], item["time"])
        for item in schedule
    ]

    if len(all_slots) != len(set(all_slots)):
        raise ValueError("Duplicate technician/time booking detected!")

    return {
        "date": tomorrow,
        "schedule": schedule,
        "decisions": decisions,
        "remaining_waiting_list": remaining_waiting_list,
        "unfilled_released_slots": freed_slots,
        "duplicate_booking_check": "PASSED"
    }


if __name__ == "__main__":

    technicians = [
        {
            "name": "Ravi",
            "available_slots": ["10AM", "11AM", "12PM", "2PM"],
            "assigned_visits": []
        },
        {
            "name": "Suresh",
            "available_slots": ["10AM", "11AM", "12PM", "2PM"],
            "assigned_visits": []
        },
        {
            "name": "Kiran",
            "available_slots": ["10AM", "11AM", "12PM", "2PM"],
            "assigned_visits": []
        }
    ]

    # Nine active appointments with fixed technicians.
    visits = [
        {
            "customer_id": "C002",
            "customer_name": "Customer 2",
            "appliance": "AC",
            "problem": "AC not cooling",
            "technician": "Ravi",
            "preferred_time": "11AM",
            "status": "booked"
        },
        {
            "customer_id": "C003",
            "customer_name": "Customer 3",
            "appliance": "AC",
            "problem": "AC not cooling",
            "technician": "Ravi",
            "preferred_time": "12PM",
            "status": "booked"
        },
        {
            "customer_id": "C004",
            "customer_name": "Customer 4",
            "appliance": "AC",
            "problem": "AC not cooling",
            "technician": "Ravi",
            "preferred_time": "2PM",
            "status": "booked"
        },
        {
            "customer_id": "C005",
            "customer_name": "Customer 5",
            "appliance": "Fridge",
            "problem": "Fridge repair",
            "technician": "Suresh",
            "preferred_time": "10AM",
            "status": "booked"
        },
        {
            "customer_id": "C006",
            "customer_name": "Customer 6",
            "appliance": "Fridge",
            "problem": "Fridge repair",
            "technician": "Suresh",
            "preferred_time": "11AM",
            "status": "booked"
        },
        {
            "customer_id": "C007",
            "customer_name": "Customer 7",
            "appliance": "Washing Machine",
            "problem": "Machine repair",
            "technician": "Suresh",
            "preferred_time": "12PM",
            "status": "booked"
        },
        {
            "customer_id": "C008",
            "customer_name": "Customer 8",
            "appliance": "AC",
            "problem": "AC repair",
            "technician": "Kiran",
            "preferred_time": "10AM",
            "status": "booked"
        },
        {
            "customer_id": "C009",
            "customer_name": "Customer 9",
            "appliance": "AC",
            "problem": "AC repair",
            "technician": "Kiran",
            "preferred_time": "11AM",
            "status": "booked"
        },
        {
            "customer_id": "C010",
            "customer_name": "Customer 10",
            "appliance": "Microwave",
            "problem": "Microwave repair",
            "technician": "Kiran",
            "preferred_time": "12PM",
            "status": "booked"
        },

        # C001 cancels Ravi's 10AM appointment.
        {
            "customer_id": "C001",
            "customer_name": "Customer 1",
            "appliance": "AC",
            "problem": "AC not cooling",
            "technician": "Ravi",
            "preferred_time": "10AM",
            "status": "cancelled"
        }
    ]

    waiting_list = [
        {
            "customer_id": "W001",
            "customer_name": "Waiting Customer 1",
            "appliance": "Refrigerator",
            "problem": "Refrigerator repair",
            "preferred_time": "10AM"
        },
        {
            "customer_id": "W002",
            "customer_name": "Waiting Customer 2",
            "appliance": "Washing Machine",
            "problem": "Washing machine repair",
            "preferred_time": "11AM"
        },
        {
            "customer_id": "W003",
            "customer_name": "Waiting Customer 3",
            "appliance": "AC",
            "problem": "AC repair",
            "preferred_time": "10AM"
        },
        {
            "customer_id": "W004",
            "customer_name": "Waiting Customer 4",
            "appliance": "Microwave",
            "problem": "Microwave repair",
            "preferred_time": "12PM"
        }
    ]

    result = generate_tomorrow_schedule(
        visits,
        technicians,
        waiting_list
    )

    print("\n--- TOMORROW'S TECHNICIAN SCHEDULE ---")
    print(json.dumps(result, indent=4, ensure_ascii=False))