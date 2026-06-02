import google.generativeai as genai
import os
from dotenv import load_dotenv
# Configure Gemini API
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Load model
model = genai.GenerativeModel("gemini-2.5-flash")

print("=== AI Decision Coach Bot ===\n")

option1 = input("Enter Option 1: ")
option2 = input("Enter Option 2: ")
priority = input("What matters most to you? ")

prompt = f"""
You are an expert decision coach.

Compare these two options:

Option 1: {option1}
Option 2: {option2}

The user's highest priority is:
{priority}

Provide:
1. Best recommendation
2. Reasoning
3. Possible drawback
4. Confidence score out of 10

Keep the answer concise and easy to understand.
"""

response = model.generate_content(prompt)

print("\n===== DECISION RESULT =====\n")
print(response.text)