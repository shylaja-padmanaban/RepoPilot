from src.repopilot.analyzer import extract_metadata

code = """
import os

def calculate(a, b):
    return a + b

class Student:
    pass
"""

result = extract_metadata(code)

for item in result:
    print(item)