import re
from datetime import datetime


APPLIANCES = {
    "air conditioner": [
        "air conditioner", "ac", "a/c", "ఏసీ", "ఎసి", "एसी"
    ],
    "refrigerator": [
        "refrigerator", "fridge", "ఫ్రిజ్",
        "రిఫ్రిజిరేటర్", "फ्रिज"
    ],
    "washing machine": [
        "washing machine", "washer",
        "వాషింగ్ మెషీన్", "वाशिंग मशीन"
    ],
    "microwave": [
        "microwave", "మైక్రోవేవ్", "माइक्रोवेव"
    ]
}


def extract_appliance(text):
    text_lower = text.lower()

    for appliance, words in APPLIANCES.items():
        if any(word in text_lower for word in words):
            return appliance

    return ""


def extract_location(text):
    patterns = [
        r"\bi live in\s+([A-Za-z ]+?)(?:,|\.| near | at |$)",
        r"\blocation is\s+([A-Za-z ]+?)(?:,|\.| near | at |$)",
        r"\bin\s+([A-Za-z ]+?)(?:,|\.| near | at |$)",
        r"నేను\s+([\u0C00-\u0C7F]+)\s*(?:లో|లో నివసిస్తున్నాను)",
        r"मैं\s+([\u0900-\u097F]+)\s+में"
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip()

    return ""


def extract_landmark(text):
    patterns = [
        r"\bnear\s+(.+?)(?:,|\.|$)",
        r"\bopposite\s+(.+?)(?:,|\.|$)",
        r"\bnearby\s+(.+?)(?:,|\.|$)",
        r"దగ్గర\s+(.+?)(?:,|\.|$)",
        r"के पास\s+(.+?)(?:,|\.|$)"
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip()

    return ""


def extract_time(text):
    patterns = [
        r"\b\d{1,2}(?::\d{2})?\s*(?:am|pm)\b",
        r"\b(?:tomorrow\s+)?(?:morning|afternoon|evening)\b",
        r"\bafter lunch\b",
        r"\banytime\b",
        r"\d{1,2}\s*గంటలకు",
        r"ఉదయం|మధ్యాహ్నం|సాయంత్రం|రాత్రి",
        r"మధ్యాహ్నం తర్వాత",
        r"\d{1,2}\s*बजे",
        r"सुबह|दोपहर|शाम|रात"
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(0).strip()

    return ""


def extract_problem(text, appliance):
    text_lower = text.lower()

    problem_keywords = [
        # English
        "not cooling",
        "not working",
        "not starting",
        "making noise",
        "leaking",
        "water leakage",
        "not heating",
        "burning smell",
        "smoke",
        "sparking",
        "broken",
        "not rotating",
        "not draining",
        "not washing",

        # Telugu
        "చల్లగా లేదు",
        "పని చేయడం లేదు",
        "పనిచేయడం లేదు",
        "పనిచేయట్లేదు",
        "పని చేయట్లేదు",
        "శబ్దం",
        "నీరు కారుతోంది",
        "నీరు లీక్ అవుతోంది",
        "వేడి చేయడం లేదు",
        "తిరగడం లేదు",
        "పనిచేయడం ఆగిపోయింది",

        # Hindi
        "ठंडा नहीं हो रहा",
        "काम नहीं कर रहा",
        "काम नहीं कर रही",
        "आवाज आ रही है",
        "पानी लीक हो रहा है",
        "गर्म नहीं हो रहा"
    ]

    found = [
        keyword for keyword in problem_keywords
        if keyword in text_lower
    ]

    return ", ".join(found) if found else ""


def detail_agent(
    appliance="",
    problem="",
    location="",
    landmark="",
    preferred_time="",
    message=None
):
    """
    Extract and validate appliance repair details.

    Supports structured input and basic rule-based
    English, Telugu and Hindi text extraction.
    """

    # Support the existing five-field calling style
    # and single free-text message input.
    if message is None and isinstance(appliance, str):
        if not any([problem, location, landmark, preferred_time]):
            message = appliance

    if message is not None:
        text = str(message).strip()

        appliance = appliance or extract_appliance(text)
        problem = problem or extract_problem(text, appliance)
        location = location or extract_location(text)
        landmark = landmark or extract_landmark(text)
        preferred_time = preferred_time or extract_time(text)

    details = {
        "appliance": str(appliance).strip(),
        "problem": str(problem).strip(),
        "location": str(location).strip(),
        "landmark": str(landmark).strip(),
        "preferred_time": str(preferred_time).strip()
    }

    missing_fields = [
        key for key, value in details.items()
        if not value
    ]

    unclear_time_words = [
        "maybe",
        "sometime",
        "not sure",
        "after lunch"
    ]

    unclear_time = any(
        word in details["preferred_time"].lower()
        for word in unclear_time_words
    )

    if missing_fields:
        status = "incomplete"
        reason = "Some required customer details are missing."

    elif unclear_time:
        status = "human_handoff"
        reason = "Customer's preferred time is unclear."

    else:
        status = "complete"
        reason = "All required customer details were collected."

    return {
        "status": status,
        "details": details,
        "missing_fields": missing_fields,
        "reason": reason,
        "timestamp": datetime.now().isoformat()
    }


if __name__ == "__main__":
    print("\n--- Detail Agent Test ---")

    customer_message = input("Enter customer message: ")

    result = detail_agent(message=customer_message)

    print("\n--- Structured Customer Details ---")

    import json
    print(json.dumps(result, indent=4, ensure_ascii=False))