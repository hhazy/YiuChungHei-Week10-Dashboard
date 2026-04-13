import streamlit as st
from agent import SimpleLocalAgent


AGENT = SimpleLocalAgent()


def validate_query(query: str) -> str:
    cleaned_query = query.strip()
    if not cleaned_query:
        return "Please enter a query before submitting."
    if len(cleaned_query) < 3:
        return "Your query is too short. Please enter at least 3 characters."
    return ""


def validate_temperature(value: float) -> str:
    if not 0.0 <= value <= 1.0:
        return "Temperature must be between 0.0 and 1.0."
    return ""


st.set_page_config(page_title="AI Agent Dashboard", page_icon="🤖", layout="wide")

st.title("🤖 AI Agent Dashboard")
st.write(
    "Use this dashboard to configure your settings in the sidebar and run a "
    "simple AI-style response in the main area."
)

with st.sidebar:
    st.header("Configuration")
    tuning_method = st.radio(
        "Tuning Method",
        ["Use Response Mode", "Use Temperature Slider"],
        index=0,
    )

    response_mode = "Balanced"
    temperature = 0.5

    if tuning_method == "Use Response Mode":
        response_mode = st.selectbox(
            "Response Mode",
            AGENT.get_modes(),
            index=0,
        )
        temperature = AGENT.mode_to_temperature(response_mode)
    else:
        temperature = st.slider("Temperature", 0.0, 1.0, 0.5, 0.1)
        response_mode = "Custom"

    show_details = st.checkbox("Show configuration details", value=True)

st.subheader("Main Content")

with st.form("query_form"):
    user_input = st.text_input(
        "Enter your query",
        placeholder="Type your question here...",
    )
    submitted = st.form_submit_button("Submit", type="primary")

if "last_response" not in st.session_state:
    st.session_state.last_response = ""

if submitted:
    query_error = validate_query(user_input)
    temperature_error = validate_temperature(temperature)
    if query_error:
        st.error(query_error)
    elif temperature_error:
        st.error(temperature_error)
    else:
        try:
            with st.spinner("Generating response..."):
                result = AGENT.process(user_input, response_mode, temperature)
            st.session_state.last_response = result
            st.success("Response ready.")
        except Exception as error:
            st.error(f"Agent failed to process your request: {error}")

if st.session_state.last_response:
    st.markdown("### Agent Response")
    st.write(st.session_state.last_response)

if show_details:
    st.markdown("---")
    st.caption("Current configuration")
    st.write(
        {
            "response_mode": response_mode,
            "temperature": temperature,
        }
    )