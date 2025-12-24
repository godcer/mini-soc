# Mini SOC & SIEM Platform

A defensive, blue-team focused Security Operations Center (SOC) dashboard and Security Information and Event Management (SIEM) tool. This project ingests logs in real-time, correlates events using a stateful detection engine, and generates alerts for security analysts.

![Dashboard Preview](dashboard_preview.png)

## Features

*   **Real-time Log Ingestion**: Watches log files (e.g., `logs/*.log`) for new entries.
*   **Normalization**: Parses raw logs (SSH, Web) into a Unified Event Format.
*   **Detection Engine**:
    *   **Brute Force Detection**: Flags multiple failed logins from a single IP.
    *   **Web Reconnaissance**: Identifies malicious URI patterns (SQLi, XSS payloads).
    *   **Suspicious Activity**: Correlates login successes after brute force attempts.
*   **Analyst Dashboard**: React-based UI for monitoring live feeds and managing alerts.
*   **Alert Lifecycle**: Triage, investigate, and resolve incidents.

## Architecture

![Architecture](architecture.svg)

`Log Source` -> **Ingestor** -> **Normalizer** -> **Detection Engine** -> **Database (SQLite)** -> **API (FastAPI)** -> **Dashboard (React)**

## Tech Stack

*   **Backend**: Python 3.10+, FastAPI, SQLAlchemy, SQLite, Watchdog
*   **Frontend**: React, Vite, TailwindCSS, Lucide Icons
*   **Analysis**: Regex-based parsing, Stateful sliding-window correlation

## Getting Started

### Prerequisites

*   **Python 3.10+**
*   **Node.js & npm**

### Installation

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/your-username/mini-soc.git
    cd mini-soc
    ```

2.  **Run the Setup & Start Script**
    ```bash
    # This script handles everything: identifying venv, starting backend, and launching frontend.
    python start.py
    ```

    *If you prefer manual setup:*
    *   Backend: `python -m venv venv` -> `pip install -r requirements.txt` -> `uvicorn src.main:app --reload`
    *   Frontend: `cd frontend` -> `npm install` -> `npm run dev`

### Access the Dashboard
Open **http://localhost:5173** in your browser.

## Project Structure

```
├── src/
│   ├── ingestor/      # File watching logic
│   ├── normalizer/    # Log parsing and formatting
│   ├── detector/      # Detection rules and engine
│   ├── storage/       # Database models
│   ├── api/           # REST API endpoints
│   └── main.py        # Application entry point
├── frontend/          # React Dashboard
├── logs/              # Log file directory
└── tests/             # Verification scripts
```

## Security & Ethics

This tool is designed for **defensive educational purposes only**. It performs passive monitoring and does not engage in active scanning, exploitation, or offensive actions. 
