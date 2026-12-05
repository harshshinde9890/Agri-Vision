# 🌱 AgriVision – AI-Based Agriculture Management Platform

AgriVision is an AI-powered agriculture management platform designed to help farmers manage their farms, monitor crop activities, access agricultural market information, and receive AI-based crop recommendations.

## 🛠️ Technology Stack

- Frontend: React
- Backend: FastAPI (Python)
- Database: PostgreSQL
- AI Integration: Google Gemini API
- Market Data: data.gov.in API

## 🚀 How to Run the Project

Follow these steps to set up and run AgriVision on your local system.

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AgriVision
```

Replace `YOUR_GITHUB_REPOSITORY_URL` with your actual GitHub repository URL.

### Step 2: Create a Python Virtual Environment

Navigate to the backend folder (the folder containing `requirements.txt`).

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

### Step 3: Activate the Virtual Environment

**For Windows (Command Prompt):**

```bash
venv\Scripts\activate
```

**For Windows (PowerShell):**

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 4: Install Required Dependencies

Make sure your virtual environment is activated.

```bash
pip install -r requirements.txt
```

This command installs all Python dependencies required to run the backend.

### Step 5: Create the `.env` File

Inside the backend folder, create a new file named:

```text
.env
```

Add the following configuration:

```env
APP_NAME=AgriIntel AI

DATABASE_URL=

MARKET_API_KEY=
MARKET_RESOURCE_ID=
MARKET_BASE_URL=https://api.data.gov.in/resource

GEMINI_API_KEY=
GEMINI_MODEL=gemini-2.5-flash
```

**Important:** Add your own configuration values in the `.env` file.

#### A. Get Market API Key and Resource ID

1. Visit [https://www.data.gov.in/](https://www.data.gov.in/).
2. Create an account or log in.
3. Find the agricultural market dataset you want to use.
4. Open the dataset and locate its API/resource information.
5. Generate or obtain your API key.
6. Copy the API key and resource ID into your `.env` file.

Example:

```env
MARKET_API_KEY=your_data_gov_api_key
MARKET_RESOURCE_ID=your_market_resource_id
MARKET_BASE_URL=https://api.data.gov.in/resource
```

#### B. Get Google Gemini API Key

1. Visit [https://aistudio.google.com/apikey](https://aistudio.google.com/apikey).
2. Sign in with your Google account.
3. Create your own Gemini API key.
4. Copy the key into your `.env` file.

Example:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
```

#### C. Configure PostgreSQL Database

Make sure PostgreSQL is installed and running.

Create your AgriVision database and add your database connection URL to `.env`.

Example:

```env
DATABASE_URL=postgresql://username:password@localhost:5432/agrivision
```

Replace the username, password and database name with your actual PostgreSQL configuration.

### Step 6: Run the Backend Server

Make sure you are inside the backend directory and the virtual environment is activated.

Execute:

```bash
uvicorn main.app:app --reload
```

If the server starts successfully, your backend will be available at:

```text
http://127.0.0.1:8000
```

### Step 7: Access FastAPI Documentation

Open the following URL in your browser:

```text
http://127.0.0.1:8000/docs
```

This opens Swagger UI, where you can view and test the available backend API endpoints.

### Step 8: Run the Frontend

Open a new terminal in VS Code.

Navigate to the frontend directory:

```bash
cd frontend
```

Install frontend dependencies:

```bash
npm install
```

Start the frontend:

```bash
npm run dev
```

Open the frontend URL displayed in your terminal (commonly `http://localhost:5173`).

## ⚠️ Important Instructions

1. Every team member must create their own `.env` file.
2. Never upload `.env` or API keys to GitHub.
3. Make sure PostgreSQL is running before starting the backend.
4. Always activate the virtual environment before installing or running Python dependencies.
5. Do not share your personal API keys publicly.
6. If any dependency is missing, install it using `pip install -r requirements.txt`.

## 👨‍💻 Team Collaboration

All team members should pull the latest project changes before starting development.

```bash
git pull origin main
```

After completing development, commit and push your changes using Git.

---

**AgriVision – Smart Farming Through Artificial Intelligence 🌱**