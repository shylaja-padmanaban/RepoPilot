
from src.repopilot.search import search_code

metadata = [
    {"file": "main.py", "type": "function", "name": "calculate_total", "line": 5},
    {"file": "math.py", "type": "class", "name": "Calculator", "line": 2},
    {"file": "math.py", "type": "function", "name": "calculate_average", "line": 10},
]

print("All matching results:")

results = search_code(metadata, "calculate")

for item in results:
    print(item)

print("\nFunctions only:")

results = search_code(metadata, "calculate", "function")

for item in results:
    print(item)
print("\nEmpty search:")

results = search_code(metadata, "")

print(results)