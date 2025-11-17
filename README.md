# 🧠 Smart Task Planner

A lightweight AI-powered project planner that breaks down high-level goals into **actionable tasks**, with **dependencies** and **estimated timelines** — powered by [OpenAI](https://openai.com/) models.

## 🚀 Features

- ✅ **Natural language input** — e.g., “Launch MVP in 2 weeks.”  
- 🤖 **AI-powered task breakdown** — generates realistic milestones, timelines, dependencies, and priorities.  
- 🧭 **Multiple reasoning modes** — *Conservative*, *Balanced*, *Creative* (affects prompt + temperature).  
- 🗂️ **FastAPI backend** with clean API design.  
- 📝 **Optional MongoDB integration** for plan storage.  
- 🖥️ **Streamlit frontend** — minimal UI to enter goals and view generated plans.  
- 🧪 Easy to extend or integrate with other project management tools.

---

## 🏗️ Project Structure

        smart-task-planner/
        ├── README.md
        ├── requirements.txt
        ├── .env.example
        ├── Dockerfile
        ├── .gitignore
        ├── app/
        │ ├── init.py
        │ ├── main.py # FastAPI entrypoint
        │ ├── routes.py # API endpoints
        │ ├── models.py # Pydantic models
        │ ├── llm_client.py # OpenAI integration
        │ ├── task_generation.py # Prompting + reasoning logic
        │ ├── db.py # MongoDB integration
        │ └── utils.py # Utility helpers
        ├── streamlit_app.py # frontend



---

## 🧰 Tech Stack

- 🐍 Python 3.10+  
- ⚡ [FastAPI](https://fastapi.tiangolo.com/) — REST API backend  
- 🧠 [OpenAI API](https://platform.openai.com/docs/) — LLM reasoning backbone  
- 🧾 [Streamlit](https://docs.streamlit.io/) — simple UI frontend  
- 🐘 [MongoDB](https://www.mongodb.com/docs/) (optional) — persistent storage  
- 🐳 Docker (optional) — containerization

---

## ⚙️ Prerequisites

- Python ≥ 3.10  
- A valid `OPENAI_API_KEY` ([get one here](https://platform.openai.com/account/api-keys))  
- Optional: a running MongoDB instance  
- (Optional) Docker if deploying in containers

---

## 🧪 Installation

### 1. Clone the repo
```bash
git clone https://github.com/your-username/smart-task-planner.git
cd smart-task-planner
```

### 2. Create and activate a virtual environment
```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```
### 4. Environment Variables and Configuration
- Copy `.env.example` to `.env` and fill in your `OPENAI_API_KEY`.
- If using MongoDB, set `MONGODB_URI` and `MONGODB_DB` in `.env`.

### 5. Run the FastAPI backend and frontend
```bash 
uvicorn main:app --reload
streamlit run streamlit_app.py
```

## 🧠 LLM Modes
        Mode	        Temperature	    Behavior
        Conservative	0.05	        Realistic schedules, fewer stretch tasks
        Balanced	    0.25	        Practical mix of core and optional tasks
        Creative	    0.75	        Adds stretch goals, parallel tasks, novel ideas

## 🧭 Roadmap / Future Enhancements

    📅 Gantt chart visualization in frontend

    🧭 Integration with JIRA / Trello / Slack

    📊 More advanced scheduling logic (working days, resource limits)

    🛡️ User authentication for personal plans

    🧠 Fine-tuned LLM prompt templates per domain (e.g., marketing, software dev)

## 🛡️ Security Notes

        Do not commit .env files or API keys.
        Rotate your OPENAI_API_KEY if it was exposed.
        Use environment secrets or secret managers in production.
        Enable usage limits on your OpenAI account to avoid unexpected charges.


## 📄 License

This project is licensed under the MIT License — feel free to use, modify, and distribute it with attribution.