"""Streamlit chat page for the customer support workflow."""
import uuid

import requests
import streamlit as st

N8N = "http://127.0.0.1:5678"  # called from the server, so this also works in Codespaces
PROFILES = {"A": "Fatima (A)", "B": "Ahmed (B)"}


def clear():
    """Forget the last response and the replay data."""
    st.session_state.payload = None
    st.session_state.result = None


def post(payload: dict, test_url: bool) -> dict:
    path = "webhook-test" if test_url else "webhook"
    try:
        r = requests.post(f"{N8N}/{path}/customer", json=payload, timeout=400)
    except requests.RequestException as e:
        return {"code": None, "reply": f"Cannot reach n8n ({type(e).__name__}). Is it running?"}
    try:
        data = r.json()
    except ValueError:
        data = {}
    if not isinstance(data, dict):
        data = {}
    if r.status_code == 404:
        hint = "click 'Listen for test event' in n8n" if test_url else "publish the workflow in n8n"
        return {"code": 404, "reply": f"The webhook is not active: {hint}."}
    return {
        "code": r.status_code,
        "reply": data.get("reply") or "No reply from the workflow. Check the n8n execution log.",
        "intent": data.get("intent"),
        "reference": data.get("reference"),
    }


st.set_page_config(page_title="Customer support", page_icon="📦")
st.title("📦 Customer support")
if "payload" not in st.session_state:
    clear()

customer = st.selectbox(
    "Customer (simulated identity)", list(PROFILES), format_func=PROFILES.get, on_change=clear
)
test_url = st.checkbox("Test URL", help="Use while n8n is listening for a test event")

with st.form("ask"):
    message = st.text_area("Message", max_chars=500, placeholder="Where is order A101?")
    send = st.form_submit_button("Send", type="primary")

if send:
    if message.strip():
        # A fresh event ID on every send
        st.session_state.payload = {
            "customer": customer, "event": uuid.uuid4().hex, "message": message.strip()
        }
        with st.spinner("Working..."):
            st.session_state.result = post(st.session_state.payload, test_url)
    else:
        clear()
        st.warning("Please write a message first.")

if st.session_state.payload and st.button("Replay same event"):
    with st.spinner("Replaying..."):
        st.session_state.result = post(st.session_state.payload, test_url)

result = st.session_state.result
if result:
    (st.success if result["code"] == 200 else st.error)(result["reply"])
    if result.get("reference"):
        st.write("Reference:")
        st.code(result["reference"], language=None)
    st.caption(
        f"Event {st.session_state.payload['event']} · HTTP {result['code']}"
        f" · intent {result.get('intent') or '-'}"
    )
