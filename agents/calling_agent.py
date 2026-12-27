from datetime import datetime


def calling_agent(customer_name, customer_id, choice):
    """
    Simulates an appointment confirmation call.
    Records customer responses and changes of mind.
    """

    follow_up = None

    if choice is None or str(choice).strip() == "":
        status = "no_answer"
        message = "We could not reach you. Our team may contact you again."

    elif str(choice).strip() == "1":
        status = "confirmed"
        message = "Thank you! Your repair visit is confirmed for tomorrow."

        follow_up = input(
            "\nCustomer: Do you want to keep this appointment? "
            "(yes/no): "
        ).strip().lower()

        if follow_up in ["no", "not available", "actually not home"]:
            status = "reschedule"
            message = "Your appointment needs to be rescheduled. Our team will help you."

        elif follow_up == "yes":
            status = "confirmed"
            message = "Your appointment remains confirmed."

        else:
            status = "human_handoff"
            message = "Your response is unclear. Our team will contact you."

    elif str(choice).strip() == "2":
        status = "cancelled"
        message = "Your appointment has been cancelled successfully."

    elif str(choice).strip() == "3":
        status = "reschedule"
        message = "Sure! Our team will help you reschedule your appointment."

    elif str(choice).strip().lower() in ["8", "do not call", "do not call again"]:
        status = "do_not_call"
        message = "We will not call you again."

    else:
        status = "wrong_key"
        message = "Invalid choice. Please press 1, 2 or 3."

    response = {
        "customer_id": customer_id,
        "customer_name": customer_name,
        "input": choice,
        "follow_up": follow_up,
        "status": status,
        "message": message,
        "timestamp": datetime.now().isoformat()
    }

    print("\n--- Calling Agent Response ---")
    print("Customer:", customer_name)
    print("Status:", status)
    print("Message:", message)

    return response