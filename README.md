# NetGuard - LAN/Wi-Fi Management Tool

NetGuard is a user-friendly tool for managing devices on your local network. It allows you to discover connected devices, monitor their consumption, set speed limits, and block them entirely. The interface is designed to be self-explanatory, even for users with limited technical knowledge.

## ⚠️ Important Legal and Security Notice

**Do not use this tool on networks you do not own or have explicit administrative authorization to manage.**

Using NetGuard to monitor or control devices on a network without permission is unethical and may be illegal. All actions performed through this tool should be logged. The developers of NetGuard are not responsible for any misuse of this software.

## Features

- **Device Discovery:** Automatically scans the network to find all connected devices.
- **Interactive Dashboard:** A clean and simple web interface to view and manage devices.
- **Per-Device Control:**
  - Block/Unblock internet access.
  - Set upload/download speed limits.
  - (Planned) Schedule access times and set priorities.
- **Real-time Monitoring:** View live data usage for each device.
- **Self-Explanatory UI:** A unique user experience designed to guide you through its features.

## The "Self-Explaining" Feature

NetGuard is built to be intuitive.
- **Quick Tour:** On your first visit, you'll be offered a "Quick Tour". You can also start it anytime by clicking the **[جولة سريعة]** button at the top of the page.
- **Contextual Help:** Every major button has a tooltip that explains its function in simple, Egyptian Arabic. Just hover over the action buttons to see them.
- **RTL Support:** The interface is fully optimized for Right-to-Left (RTL) display.

## Getting Started

### Prerequisites

- Docker and Docker Compose
- Python 3.10+ and pip (for local setup)
- Node.js and npm (for local setup)
- `sudo` privileges for network scanning and control.

### 1. Running with Docker (Recommended)

1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd netguard
    ```

2.  **Build and run the containers:**
    ```bash
    docker-compose up --build
    ```
    *Note: The backend container requires extended privileges (`cap_add: [NET_ADMIN, NET_RAW]`) to perform network scans. This is configured in `docker-compose.yml`.*

3.  **Access NetGuard:**
    -   Open your browser and navigate to `http://localhost:8080`.
    -   The backend API will be available at `http://localhost:8000`.

4.  **Default Login:**
    -   **Username:** `admin`
    -   **Password:** `admin`

### 2. Local Development Setup

1.  **Backend Setup:**
    ```bash
    cd backend
    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

    # Run the server with sudo for network scanning
    sudo .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
    ```

2.  **Frontend Setup (in a new terminal):**
    ```bash
    cd frontend
    npm install
    npm run dev
    ```

3.  **Access NetGuard:**
    -   The frontend will be running at `http://localhost:5173` (or another port specified by Vite).

## Configuration

-   **`backend/app/config.py` (Example):** Create a configuration file for application settings.
-   **`.env` (Example):** Create a `.env` file in the `backend` directory for secrets like `SECRET_KEY` and database URLs.

---
*This project was developed by an AI agent.*
