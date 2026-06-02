# 🤖 AI Decision Coach

AI Decision Coach is a Python-based chatbot powered by Google's Gemini API that helps users make informed decisions between any two options. Users simply enter two choices and specify their highest priority, and the AI generates a recommendation with reasoning, potential drawbacks, and a confidence score.

## 🚀 Features

- Compare any two options
- AI-powered recommendations using Gemini 2.5 Flash
- Personalized decision-making based on user priorities
- Provides reasoning behind recommendations
- Highlights potential drawbacks
- Generates confidence scores
- Simple and interactive interface

## 🛠️ Tech Stack

- Python
- Google Gemini API
- python-dotenv

## 📂 Project Structure

```text
AI-Decision-Coach/
│
├── decision_bot.py
├── .env
├── requirements.txt
└── README.md
```

## ⚙️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/AI-Decision-Coach.git
cd AI-Decision-Coach
```

### 2. Install Dependencies

```bash
pip install google-generativeai python-dotenv
```

### 3. Create a .env File

```env
GOOGLE_API_KEY=your_gemini_api_key_here
```

### 4. Run the Application

```bash
python decision_bot.py
```

## 💡 Example

```text
=== AI Decision Coach Bot ===

Enter Option 1: UPSC
Enter Option 2: MBA
What matters most to you? Social Impact
```

### Output

```text
Recommendation: UPSC

Reason:
UPSC offers greater opportunities for public service and societal impact.

Possible Drawback:
The examination process is highly competitive.

Confidence Score: 9/10
```

## 🧠 How It Works

1. User enters two options.
2. User specifies their most important priority.
3. The application sends the information to Gemini API.
4. Gemini analyzes the options and generates:
   - Recommendation
   - Reasoning
   - Potential drawback
   - Confidence score

## 🎯 Use Cases

- UPSC vs MBA
- Job vs Startup
- Data Science vs Cybersecurity
- Higher Studies vs Employment
- Remote Work vs Office Work
- Any custom decision-making scenario

## 🔮 Future Enhancements

- Web-based interface
- Multi-option comparison
- Decision history tracking
- User authentication
- Voice-based interaction

## 📜 License

This project is open-source and available under the MIT License.
