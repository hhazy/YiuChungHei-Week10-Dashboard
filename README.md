# Sentinel Streamlit App

## System Overview
This project is a simple Streamlit interface connected to a local agent module.
The app collects user questions, sends them to `agent.py`, calls the DeepSeek API, waits for the response, then shows the result in the UI.

Main files:
- `app.py`: Streamlit user interface and input validation/error handling
- `agent.py`: local agent logic and DeepSeek API request handling
- `.env`: API configuration (`DEEPSEEK_API_KEY`, optional base/model)

## How to Run the App
1. Create and activate a virtual environment (optional but recommended).
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Ensure `.env` has:
   - `DEEPSEEK_API_KEY=...`
   - `DEEPSEEK_API_BASE=https://api.deepseek.com` (optional)
   - `DEEPSEEK_MODEL=deepseek-chat` (optional)
4. Start Streamlit:
   - `streamlit run app.py`

If your environment injects proxy variables, start with them unset for direct API access:
- `unset HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy`

## Features Implemented
- Streamlit page title and short description
- Sidebar configuration:
  - choose tuning method (response mode or temperature slider)
  - choose response mode (`Balanced`, `Creative`, `Precise`) or custom temperature
- Main form:
  - text input for user query
  - submit button
- Loading indicator while generating response
- Response display section when result is ready
- Input validation in `app.py` (query and temperature checks)
- Clear UI error messages when API or processing fails
- DeepSeek integration in `agent.py` (request, response parsing, config from `.env`)

## Design Decisions
- **Separation of concerns**:
  - `app.py` handles UI, validation, and user-facing errors
  - `agent.py` handles API communication and response generation
- **Beginner-friendly structure**:
  - small helper methods with direct logic
  - minimal dependencies (`streamlit`, `requests`)
- **Resilience for local environments**:
  - agent clears proxy-related environment variables before API calls to reduce tunnel-related failures.
