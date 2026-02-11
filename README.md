# AI Research Archaeologist: Detective Genealogy Mapper 🕵️‍♂️📜

> **Genealogy Mapping for Research Papers using Gemini 3's Reasoning & Long-Context Capabilities.**

![Project Banner](thumbnail.png)

### 🎥 Watch the Demo

Check out the project in action:

<a href="https://youtu.be/4ZBpi_KvDyY" target="_blank">
 <img src="https://img.youtube.com/vi/4ZBpi_KvDyY/0.jpg" alt="Watch the video" width="100%" />
</a>

## 🚀 Overview

The **AI Research Archaeologist** is a powerful tool designed to help researchers trace the "ancestry" of scientific papers. It acts as a detective, uncovering the missing links and evolution of ideas across generations of research.

By leveraging **Google's Gemini 3** (with its massive context window and advanced reasoning), this tool goes beyond simple citation tracking. It "reads" the papers, understands the core concepts, and identifies:

*   **Direct Ancestors**: Papers that fundamentally influenced the current work.
*   **Missing Links**: Papers that bridge the gap between two seemingly improved works.
*   **Evolutionary Paths**: How an idea mutated and evolved over time.

## ✨ Key Features

*   **🧬 Genealogy Graphing**: Visualizes the relationships between papers as a family tree.
*   **🧠 Deep Content Understanding**: Uses Gemini 3 to analyze the *full text* of papers, not just abstracts.
*   **🔎 Missing Link Discovery**: Identifies critical papers that are often missed in standard citation lists.
*   **💬 Chat with your Research**: An integrated chatbot that lets you ask questions about the entire genealogy of papers.
*   **📂 Checkpoint System**: Save and restore your research sessions.

## 🛠️ Tech Stack

### Backend
*   **FastAPI**: High-performance web framework for building APIs.
*   **Python**: Core logic and scraping.
*   **Google Gemini API**: The brain of the operation (Reasoning & Long-Context).
*   **Semantic Scholar API**: For fetching paper metadata and citations.
*   **Serper API**: (Optional) For fallback web searches.
*   **LangChain**: For orchestration and agentic workflows.

### Frontend
*   **React (Vite)**: Fast and modern UI framework.
*   **React Flow**: For rendering the interactive genealogy graph.
*   **TailwindCSS**: For sleek, responsive styling.
*   **Lucide React**: For beautiful icons.

## 🏗️ Architecture

```mermaid
graph TD
    User["User 👩‍💻"] -->|"Uploads PDF / Enters DOI"| Frontend["Frontend (React) ⚛️"]
    Frontend -->|"API Requests"| Backend["Backend (FastAPI) 🐍"]
    
    subgraph "Backend Services"
        Backend -->|"Paper Metadata"| SemScholar["Semantic Scholar API 📚"]
        Backend -->|"Reasoning & Extraction"| Gemini["Google Gemini API 🧠"]
        Backend -->|"Web Search (Fallback)"| Serper["Serper API 🌍"]
        
        Gemini -->|"Analysis Result"| Backend
    end
    
    Backend -->|"JSON Graph Data"| Frontend
    Frontend -->|"Visual Graph"| User
```

## 📝 Prerequisites

Before running the project, ensure you have the following installed:

1.  **Node.js** (v18 or higher)
2.  **Python** (v3.10 or higher)
3.  **Git**

### 🔑 Required API Keys

You will need the following API keys. Create `.env` files in both `backend/` and `frontend/` directories (see setup below).

| Service | Variable Name | Description | Get Key Here |
| :--- | :--- | :--- | :--- |
| **Google Gemini** | `GOOGLE_API_KEY` | **REQUIRED.** Powers the AI. | [Google AI Studio](https://aistudio.google.com/apikey) |
| **Semantic Scholar** | `SEMANTIC_SCHOLAR_API_KEY` | **REQUIRED.** For citations. | [Semantic Scholar](https://www.semanticscholar.org/product/api#api-key) |
| **Serper Dev** | `SERPER_API_KEY` | *Optional.* For search. | [Serper.dev](https://serper.dev/) |
| **Clerk** | `CLERK_SECRET_KEY` | *Optional.* Authentication. | [Clerk Dashboard](https://dashboard.clerk.com/) |

---

## 💻 Step-by-Step Setup Guide

### 1. Clone the Repository

```bash
git clone https://github.com/PreetMhala/AI-Research-Archaeologist-Detective-Genealogy-Mapper.git
cd AI-Research-Archaeologist-Detective-Genealogy-Mapper
```

### 2. Backend Setup

Navigate to the backend folder and set up the Python environment.

```bash
cd backend

# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows:
# venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

**Configure Environment Variables:**

Duplicate the example env file and add your keys.

```bash
cp .env.example .env
# Open .env and paste your GOOGLE_API_KEY and SEMANTIC_SCHOLAR_API_KEY
```

**Start the Backend Server:**

```bash
uvicorn app.main:app --reload --port 8000
```
*The backend should now be running at `http://localhost:8000`.*

### 3. Frontend Setup

Open a **new terminal** window, navigate to the project root, then to the frontend folder.

```bash
cd frontend

# Install Node dependencies
npm install
```

**Configure Environment Variables:**

```bash
cp .env.example .env
# Open .env and add VITE_CLERK_PUBLISHABLE_KEY if using auth, otherwise you can leave it proper defaults if handled in code.
```

**Start the Frontend:**

```bash
npm run dev
```
*The frontend should now be running at `http://localhost:5173`.*

## 🎮 How to Use

1.  Open your browser and go to `http://localhost:5173`.
2.  **Upload a PDF** of a research paper or enter its **DOI/Title**.
3.  Click **"Analyze"** to let the Detective work its magic.
4.  Watch as the **Genealogy Graph** is built in real-time.
5.  Click on nodes to see details, or use the **Chat Panel** to ask questions about the papers.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License.
