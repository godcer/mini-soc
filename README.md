# 🛡️ Mini SOC & SIEM Platform
### Advanced Security Operations Center Dashboard & Simulation Engine

![Cyber Security](https://img.shields.io/badge/Security-Blue%20Team-blue?style=for-the-badge&logo=shield)
![Python](https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/Frontend-React%20%2B%20Vite-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

> **A professional-grade defensive security tool designed to simulate, detect, and visualize cyber threats in real-time.**

---

## 🎥 Live Demonstration

![Mini SOC Demo](mini_soc_demo.webp)

*Watch the system detect a Brute Force attack, generate a deduplicated alert, and facilitate incident resolution in real-time.*

---

## 🚀 Project Overview

The **Mini SOC Platform** is a fully functional Security Information and Event Management (SIEM) prototype. It bridges the gap between raw log data and actionable security intelligence.

Unlike static dashboards, this project features a **stateful detection engine** that correlates events over time, implementing advanced logic to reduce "alert fatigue" common in real-world SOCs.

### Key Features

#### 🧠 Intelligent Detection Engine
*   **Stateful Correlation**: Tracks user behavior across time windows (e.g., detecting 5 failed logins followed by a success).
*   **Confidence Scoring**: Assigns dynamic scores (0-100) to alerts based on pattern matching reliability.
*   **Smart Deduplication**: Aggregates identical alerts from the same source to keep the console clean.
*   **Cooldown Throttling**: Automatically silences noisy entities to prevent system overload.

#### 👁️ Cyber SOC Dashboard
*   **Real-Time Visualization**: WebSocket-driven "Live Stream" of ingesting logs.
*   **Interactive Simulations**: Built-in Red Team modules to trigger **Brute Force** and **Web Reconnaissance** attacks for testing.
*   **Threat Intelligence Map**: Geospatial visualization of attack origins.
*   **Incident Lifecycle**: Full workflow support (`OPEN` → `INVESTIGATING` → `RESOLVED`) with audit trails.

---

## 🏗️ Architecture

```mermaid
graph LR
    subgraph "Ingestion Layer"
        L[Log Files] -->|FileWatcher| P[Normalizer]
    end
    
    subgraph "Core Logic"
        P -->|UnifiedEvent| D[Detection Engine]
        D -->|State Tracking| M[In-Memory Store]
        D -->|Alert?| DB[(SQLite Database)]
    end
    
    subgraph "Presentation"
        DB -->|API| F[FastAPI Backend]
        F <-->|WebSocket| UI[React Dashboard]
    end
```

## 🛠️ Technology Stack

*   **Backend**: Python 3.10+, FastAPI, SQLAlchemy, Watchdog, PyYAML
*   **Frontend**: React 18, Vite, TailwindCSS, Lucide Icons, Framer Motion
*   **Persistence**: SQLite (Relational), File Systems (Logs)
*   **DevOps**: Virtual Environment, Automated Setup Script

---

## ⚡ Getting Started

### Prerequisites
*   Python 3.10+
*   Node.js & npm

### Installation
1.  **Clone the Repository**
    ```bash
    git clone https://github.com/your-username/mini-soc.git
    cd mini-soc
    ```

2.  **One-Click Launch**
    ```bash
    # This magic script sets up the venv, installs deps, and launches everything.
    python start.py
    ```

3.  **Access the Dashboard**
    Open **http://localhost:5173** to enter the SOC.

---

## 🛡️ Security & Ethics

> [!IMPORTANT]
> **Defensive Tool Only**: This platform is engineered strictly for **Blue Team** operations and educational defense simulation.

*   **No Active Scanning**: The detection engine is passive-only.
*   **Safe Simulation**: Built-in simulations (Brute Force, Web Scan) target *localhost only* and write to local dummy logs.
*   **Privacy First**: No PII enrichment or external data exfiltration.
*   **Operational Safety**: Includes rate-limiting and circuit breakers to prevent system resource exhaustion.

---

## 👨‍💻 Author

Built with ❤️ by a Security Engineer who loves clean code and dark mode.
