from agents.detail_agent import detail_agent

print("===== SHRAMII DETAIL AGENT =====")

appliance = input("Appliance name: ")
problem = input("Describe the problem: ")
location = input("Customer location: ")
landmark = input("Nearby landmark: ")
preferred_time = input("Preferred appointment time: ")

result = detail_agent(
    appliance,
    problem,
    location,
    landmark,
    preferred_time
)

print("\n===== CUSTOMER DETAILS =====")
print(result)