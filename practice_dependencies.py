
from repopilot.dependency_analyzer import extract_function_calls

code = """
def calculate_total():
    calculate_tax()
    calculate_discount()

def calculate_tax():
    print("Tax calculated")

def calculate_discount():
    print("Discount calculated")
"""

results = extract_function_calls(code)

for item in results:
    print(item)
