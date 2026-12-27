def detail_agent(
    appliance,
    problem,
    location,
    landmark,
    preferred_time
):
    """Collect and validate customer repair details."""

    details = {
        "appliance": appliance.strip(),
        "problem": problem.strip(),
        "location": location.strip(),
        "landmark": landmark.strip(),
        "preferred_time": preferred_time.strip()
    }

    missing_fields = [
        key for key, value in details.items()
        if not value
    ]

    if missing_fields:
        return {
            "status": "incomplete",
            "missing_fields": missing_fields,
            "details": details
        }

    return {
        "status": "complete",
        "details": details
    }