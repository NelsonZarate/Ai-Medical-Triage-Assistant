# AI Medical Triage Assistant

## 📖 Brief Report

### What the project does
The **AI Medical Triage Assistant** is a backend system designed to simulate a preliminary medical triage workflow. It uses **CrewAI** to coordinate a team of specialized AI agents (Doctor, Safety, Medication, RAG) that analyze a patient's symptoms, verify the emergency level, and provide a safe, AI-assisted diagnosis. The question-asking phase is now deterministic to avoid repeated questions and reduce LLM calls.

The backend exposes these capabilities via a RESTful **FastAPI** service, integrating a persistent **PostgreSQL** database to store session data safely using SQLAlchemy and Alembic. The project includes a seamless frontend interface built with pure HTML/CSS/JS served via Nginx.

### Implementation Challenges & Solutions
*(Note: You can adapt these points to better reflect your personal challenges during development)*
1. **AI Agent Coordination:** Managing the workflow between multiple agents (Ensure Safety -> Triage -> Doctor Diagnosis -> Medication) and maintaining predictable outputs from LLMs was challenging. *Solution:* Moved the question-asking phase to deterministic rules and removed the Nurse agent from runtime calls to reduce token pressure, avoid rate-limit crashes, and prevent repeated questions. The Safety Agent and RAG Validation steps remain as safeguards.
2. **Containerization Networking:** Making the Frontend, FastAPI backend, and PostgreSQL database talk to each other correctly inside Docker. *Solution:* Organized a shared network in `docker-compose.yaml` and used environment variables to dynamically resolve internal container hosts.
3. **Database Migrations:** Handling state changes and tracking triage sessions securely. *Solution:* Integrated Alembic along with SQLAlchemy to handle structured schema changes robustly.

---

## 🏗️ System Architecture

* **Backend Framework:** FastAPI (Python 3.12)
* **AI Orchestration:** CrewAI (Doctor, Safety, Medication, RAG)
* **Database:** PostgreSQL (with SQLAlchemy ORM + Alembic for migrations)
* **Frontend:** Nginx serving plain HTML/JS/CSS
* **Containerization:** Docker & Docker Compose
* **Package Management:** `uv`
* **CI/CD:** GitHub Actions (configured in `.github/workflows/ci.yaml`)

---

## 🚀 Usage & Installation Guide

### Prerequisites
Make sure you have the following installed on your machine:
* [Docker](https://docs.docker.com/get-docker/) & Docker Compose
* `Make` (optional but highly recommended)
* [uv](https://github.com/astral-sh/uv) (if you intend to run it locally without Docker)

### Installation (Using Make)

1. Clone the repository and navigate to the project root.
2. Ensure you have your `.env` configured (you can run `make env` to copy the example and insert your own api key).
3. Build the containers, start the services, and run database migrations with a single command:
   ```bash
   make all
   ```
   *This command will configure the `.env` file, start the containers in the background, wait for the database to be ready, and apply Alembic migrations automatically.*

### Application Links

* **Frontend UI:** [http://localhost:3000](http://localhost:3000)
* **FastAPI Backend / Auto-Generated API Docs (Swagger UI):** [http://localhost:8000/docs](http://localhost:8000/docs)
* **Adminer (Database GUI):** *Available if configured in your docker-compose*

---

## 🧪 Testing

We use `pytest` for unit and integration testing. Tests ensure the different flows of the triage application (Emergency, Needs More Info, Completed Safely) respond as intended.

To run the tests inside the Docker container:
```bash
make test
```

*Alternative command if not using Make:*
```bash
docker compose exec api uv run pytest
```

---

## 🛠️ Commands (Makefile)

Here are some helpful commands available in the `Makefile`:
* `make up` - Start the containers without rebuilding.
* `make down` - Stop the containers and remove orphans.
* `make logs` - Follow the backend `api` container logs.
* `make shell` - Open a bash shell inside the backend container.
* `make lint` / `make lint-fix` - Run and fix issues via `ruff`.
* `make reset` - Stop containers, clean cache files, and reset the project state.

---

## 🤖 AI Usage

For full details regarding the transparency and responsible use of AI in this project, please see the [AI_Usage.md](AI_Usage.md) file.

