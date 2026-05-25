# AI Usage Report

In accordance with the transparency-over-prohibition stance on AI use, this document details the artificial intelligence tools utilized during the development of this project by the team members.

---

**GitHub Copilot / ChatGPT /Gemini**
*   **Documentation (`README.md`, `AI_Usage.md`):** Used AI to assist in drafting, structuring, and polishing the main project documentation, ensuring clear explanations of the system's architecture and usage.
*   **Contribution Guidelines (`CONTRIBUTING.md`):** Used AI for the documentation and creation of the `CONTRIBUTING.md` file, generating a standard and comprehensive guide for future contributors.
*   **Docker Troubleshooting:** Consulted AI to help diagnose and resolve issues encountered while setting up Docker and Docker Compose containerization for the project.
*   **Initial Task Development:** Employed AI to assist with scaffolding the initial project structure and developing the foundational tasks, helping to accelerate the setup phase of the backend and AI agent integration.
* **Agent File Structure:** Assisted in determining the necessary file structure for the AI agents.
* **Agent Definitions:** Helped create the core configuration for agents (Backstory, Roles, Tasks, and Descriptions).
* **Logical Flow (`triage.py`):** Aided in creating the logical flow of agents, including which should act first, why, and when to stop the triage process.
* **Nurse Interactive Flow:** Helped develop the function allowing the Nurse agent to ask questions one-by-one to gather more patient information.
* **Schema Descriptions:** Fully generated the Pydantic class descriptions in `schemas.py`.
* **Commit Messages:** Assisted in generating clean, readable, and easily identifiable commit messages.
* **Frontend Development:** Fully created the structure and logic of the frontend interface.
* **Token Optimization:** Assisted in creating the function to compact the conversation history sent to the AI API, optimizing and reducing token usage.
* **Deterministic Triage Decision:** AI guidance was used to remove the Nurse agent from runtime and replace the question-asking phase with deterministic rules. This change was recommended to prevent repeated questions, reduce LLM calls, and eliminate rate-limit crashes caused by large context payloads.
* **Testing (`pytest`):** Utilized AI to help draft unit and integration tests, ensuring robust validation of the active triage flows and API endpoints.

---

> **Declaration:** All code, documentation, and configuration generated or assisted by AI has been thoroughly reviewed, understood, and manually adjusted where needed to fit the specific requirements of the project. We are capable of explaining and defending all parts of this implementation.
