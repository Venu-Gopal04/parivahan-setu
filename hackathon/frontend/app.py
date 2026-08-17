import base64
import copy
import os
import uuid

import requests
import streamlit as st


SARVAM_STT_URL = "https://api.sarvam.ai/speech-to-text"
SARVAM_TRANSLATE_URL = "https://api.sarvam.ai/translate"
SARVAM_TTS_URL = "https://api.sarvam.ai/text-to-speech"

INPUT_LANGUAGES = {
    "Auto detect": "unknown",
    "English": "en-IN",
    "Hindi": "hi-IN",
    "Odia": "od-IN",
}

OUTPUT_LANGUAGES = {
    "Same as detected voice": None,
    "English": "en-IN",
    "Hindi": "hi-IN",
    "Odia": "od-IN",
}

SPEAKERS = ["shubh", "ritu", "pooja", "priya"]

FAKE_RESPONSE = {
    "response_type": "answer",
    "service": {
        "service_id": "od_ll_001",
        "service_name": "Learner's Licence",
        "state": "Odisha",
    },
    "answer": "Here is a demo preparation checklist for a Learner's Licence in Odisha.",
    "documents": [
        {"name": "Proof of age", "required": True},
        {"name": "Proof of address", "required": True},
        {"name": "Recent photograph", "required": True},
        {"name": "Medical certificate when applicable", "required": False},
    ],
    "steps": [
        "Open the official Sarathi service.",
        "Select Odisha and choose the Learner's Licence service.",
        "Complete the form and upload the requested documents.",
        "Pay the applicable fee and book the test slot.",
    ],
    "next_action": "Confirm the vehicle category before applying.",
    "caveats": [
        "This is mock frontend data until the backend endpoint is connected.",
        "Always verify current requirements on the official portal.",
    ],
    "sources": [
        {"title": "Odisha Transport Department", "url": "https://odishatransport.gov.in/"},
        {"title": "Parivahan Sewa", "url": "https://parivahan.gov.in/"},
    ],
    "confidence": {
        "label": "demo",
        "reason": "The response is a hardcoded frontend placeholder.",
    },
    "data_status": "mock",
}


st.set_page_config(
    page_title="Odisha RTO Assistant",
    page_icon="\U0001F697",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root {
        --primary: #1E3A8A;
        --primary-hover: #1D4ED8;
        --primary-soft: #EFF6FF;
        --accent: #F97316;
        --accent-hover: #EA580C;
        --accent-soft: #FFF7ED;
        --background: #F9FAFB;
        --surface: #F1F5F9;
        --surface-strong: #E8EEF6;
        --text: #172033;
        --muted: #64748B;
        --border: #DCE4EE;
        --success: #047857;
    }

    html, body, [class*="css"], .stApp {
        font-family: "Inter", "Roboto", "Segoe UI", Arial, sans-serif;
    }

    .stApp,
    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(circle at 12% 10%, rgba(30, 58, 138, 0.22), transparent 31%),
            radial-gradient(circle at 88% 14%, rgba(249, 115, 22, 0.18), transparent 29%),
            radial-gradient(circle at 72% 82%, rgba(59, 130, 246, 0.12), transparent 30%),
            linear-gradient(135deg, #E7EFFF 0%, #F1F5FF 38%, #F8FAFC 62%, #FFF0E5 100%) !important;
        background-attachment: fixed !important;
        color: var(--text);
    }

    [data-testid="stMain"],
    .stMain,
    section.main {
        background: transparent !important;
    }

    [data-testid="stHeader"] {
        background: rgba(231, 239, 255, 0.72);
        backdrop-filter: blur(10px);
        border-bottom: 1px solid rgba(30, 58, 138, 0.08);
    }

    .block-container {
        max-width: 1060px;
        padding: 1.8rem 1.8rem 7.5rem;
        margin-top: 1rem;
        margin-bottom: 1.5rem;
        background: linear-gradient(
            145deg,
            rgba(249, 250, 251, 0.78),
            rgba(239, 246, 255, 0.68)
        );
        border: 1px solid rgba(148, 163, 184, 0.28);
        border-radius: 30px;
        box-shadow: 0 24px 65px rgba(30, 58, 138, 0.13);
        backdrop-filter: blur(14px);
    }

    h1, h2, h3, h4 {
        color: var(--primary);
        letter-spacing: -0.025em;
    }

    p, li, label {
        line-height: 1.65;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #172554 0%, #1E3A8A 100%);
        border-right: 1px solid rgba(255, 255, 255, 0.10);
        box-shadow: 12px 0 34px rgba(30, 58, 138, 0.12);
    }

    [data-testid="stSidebar"] * {
        color: #F8FAFC;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #FFFFFF;
    }

    [data-testid="stSidebar"] [data-baseweb="input"] > div,
    [data-testid="stSidebar"] [data-baseweb="select"] > div {
        background: #F8FAFC !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 12px !important;
        box-shadow: 0 5px 14px rgba(15, 23, 42, 0.10);
    }

    [data-testid="stSidebar"] input,
    [data-testid="stSidebar"] [data-baseweb="select"] span,
    [data-testid="stSidebar"] [role="combobox"] {
        color: #1E293B !important;
        -webkit-text-fill-color: #1E293B !important;
        caret-color: var(--accent) !important;
    }

    [data-testid="stSidebar"] [data-baseweb="select"] svg {
        fill: var(--primary) !important;
        color: var(--primary) !important;
    }

    [data-testid="stSidebar"] input:disabled {
        color: #64748B !important;
        -webkit-text-fill-color: #64748B !important;
        opacity: 1 !important;
    }

    [data-testid="stSidebar"] [data-testid="stAlert"] {
        background: rgba(255, 255, 255, 0.10) !important;
        border: 1px solid rgba(255, 255, 255, 0.14) !important;
    }

    .hero {
        position: relative;
        overflow: hidden;
        padding: 2.25rem 2.4rem;
        border-radius: 24px;
        background: linear-gradient(135deg, #1E3A8A 0%, #1D4ED8 72%, #F97316 150%);
        box-shadow: 0 20px 48px rgba(30, 58, 138, 0.22);
        border: 1px solid rgba(255, 255, 255, 0.16);
        margin-bottom: 1.15rem;
    }

    .hero:before {
        content: "";
        position: absolute;
        left: 0;
        bottom: 0;
        width: 150px;
        height: 6px;
        background: var(--accent);
        border-radius: 0 8px 0 0;
    }

    .hero:after {
        content: "";
        position: absolute;
        width: 250px;
        height: 250px;
        right: -75px;
        top: -110px;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.10);
    }

    .hero-kicker {
        color: #FED7AA;
        font-size: 0.78rem;
        font-weight: 800;
        letter-spacing: 0.15em;
        text-transform: uppercase;
    }

    .hero h1 {
        color: #FFFFFF;
        font-size: clamp(2rem, 5vw, 3.35rem);
        line-height: 1.05;
        letter-spacing: -0.045em;
        margin: 0.55rem 0 0;
    }

    .hero p {
        color: #DBEAFE;
        max-width: 700px;
        font-size: 1.02rem;
        margin: 0.9rem 0 0;
    }

    .status-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.7rem;
        margin: 1.1rem 0 1.35rem;
    }

    .status-pill {
        padding: 0.52rem 0.84rem;
        border-radius: 999px;
        background: var(--primary-soft);
        border: 1px solid #BFDBFE;
        color: var(--primary);
        font-size: 0.82rem;
        font-weight: 750;
        box-shadow: 0 5px 14px rgba(30, 58, 138, 0.07);
    }

    [data-testid="stChatMessage"] {
        background: var(--surface) !important;
        border: 1px solid var(--border);
        border-left: 4px solid var(--primary);
        border-radius: 18px;
        padding: 0.65rem 0.8rem;
        margin-bottom: 0.95rem;
        box-shadow: 0 10px 26px rgba(30, 58, 138, 0.07);
    }

    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
        background: var(--accent-soft) !important;
        border-left-color: var(--accent);
    }

    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
        background: var(--primary-soft) !important;
        border-left-color: var(--primary);
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        background: #F8FAFC;
        border: 1px solid var(--border) !important;
        border-radius: 16px !important;
        box-shadow: 0 7px 18px rgba(30, 58, 138, 0.05);
    }

    [data-testid="stChatInput"] {
        background: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 18px;
        box-shadow: 0 16px 40px rgba(30, 58, 138, 0.16);
    }

    [data-testid="stChatInput"] textarea {
        color: var(--text) !important;
    }

    [data-testid="stChatInput"] button {
        background: var(--accent) !important;
        color: #FFFFFF !important;
        border-radius: 11px !important;
        border: 0 !important;
        transition: all 0.18s ease !important;
    }

    [data-testid="stChatInput"] button:hover {
        background: var(--accent-hover) !important;
        box-shadow: 0 7px 16px rgba(249, 115, 22, 0.30) !important;
        transform: translateY(-1px);
    }

    div.stButton > button {
        min-height: 2.75rem;
        padding: 0.62rem 1rem;
        border-radius: 12px;
        border: 1px solid #CBD5E1;
        background: #F8FAFC;
        color: var(--primary);
        font-weight: 700;
        box-shadow: 0 5px 13px rgba(30, 58, 138, 0.06);
        transition: all 0.18s ease;
    }

    div.stButton > button:hover {
        background: var(--accent);
        border-color: var(--accent);
        color: #FFFFFF;
        box-shadow: 0 8px 18px rgba(249, 115, 22, 0.25);
        transform: translateY(-1px);
    }

    [data-testid="stAlert"] {
        border-radius: 14px;
        border: 1px solid var(--border);
        box-shadow: 0 5px 14px rgba(30, 58, 138, 0.04);
    }

    [data-testid="stExpander"] {
        background: #F8FAFC;
        border: 1px solid var(--border);
        border-radius: 14px;
    }

    .empty-state {
        padding: 1.45rem;
        border-radius: 18px;
        border: 1px dashed #93C5FD;
        background: var(--primary-soft);
        text-align: center;
        color: #475569;
        margin: 0.9rem 0 1.1rem;
    }

    .footer-note {
        text-align: center;
        color: #64748B;
        font-size: 0.78rem;
        margin-top: 1.35rem;
    }

    @media (max-width: 780px) {
        .hero { padding: 1.6rem 1.4rem; border-radius: 20px; }
        .block-container { padding-left: 1rem; padding-right: 1rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
        <div class="hero-kicker">Odisha Transport Services</div>
        <h1>RTO guidance, made simpler.</h1>
        <p>Ask by text or voice and receive a clear checklist, next steps, confidence and official sources.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "mock_mode" not in st.session_state:
    st.session_state.mock_mode = True
if "api_url" not in st.session_state:
    st.session_state.api_url = "http://127.0.0.1:8000"
if "local_feedback" not in st.session_state:
    st.session_state.local_feedback = []
if "sarvam_api_key" not in st.session_state:
    st.session_state.sarvam_api_key = os.getenv("SARVAM_API_KEY", "")


def response_error(response: requests.Response, service_name: str) -> RuntimeError:
    try:
        payload = response.json()
        detail = payload.get("message") or payload.get("detail") or str(payload)
    except ValueError:
        detail = response.text or "No error details were returned."
    return RuntimeError(f"{service_name} failed ({response.status_code}): {detail}")


def transcribe_audio(audio_file, api_key: str, language_code: str) -> tuple[str, str]:
    response = requests.post(
        SARVAM_STT_URL,
        headers={"api-subscription-key": api_key},
        files={
            "file": (
                "voice-question.wav",
                audio_file.getvalue(),
                audio_file.type or "audio/wav",
            )
        },
        data={
            "model": "saaras:v3",
            "mode": "translate",
            "language_code": language_code,
        },
        timeout=60,
    )
    if not response.ok:
        raise response_error(response, "Sarvam speech recognition")

    payload = response.json()
    transcript = str(payload.get("transcript", "")).strip()
    if not transcript:
        raise RuntimeError("Sarvam did not return a speech transcript.")
    return transcript, str(payload.get("language_code", language_code))


def translate_text(text: str, api_key: str, target_language_code: str) -> str:
    if target_language_code == "en-IN":
        return text

    response = requests.post(
        SARVAM_TRANSLATE_URL,
        headers={
            "api-subscription-key": api_key,
            "Content-Type": "application/json",
        },
        json={
            "input": text[:950],
            "source_language_code": "en-IN",
            "target_language_code": target_language_code,
            "model": "mayura:v1",
            "mode": "modern-colloquial",
            "output_script": "fully-native",
        },
        timeout=30,
    )
    if not response.ok:
        raise response_error(response, "Sarvam translation")

    translated_text = str(response.json().get("translated_text", "")).strip()
    if not translated_text:
        raise RuntimeError("Sarvam did not return translated text.")
    return translated_text


def synthesize_speech(
    text: str,
    api_key: str,
    language_code: str,
    speaker: str,
) -> bytes:
    response = requests.post(
        SARVAM_TTS_URL,
        headers={
            "api-subscription-key": api_key,
            "Content-Type": "application/json",
        },
        json={
            "text": text[:2500],
            "target_language_code": language_code,
            "model": "bulbul:v3",
            "speaker": speaker,
            "pace": 1.0,
        },
        timeout=60,
    )
    if not response.ok:
        raise response_error(response, "Sarvam speech generation")

    audio_items = response.json().get("audios", [])
    if not audio_items:
        raise RuntimeError("Sarvam did not return generated speech audio.")
    return base64.b64decode(audio_items[0])


def request_chat_response(message: str) -> dict:
    if st.session_state.mock_mode:
        message_lower = message.lower()
        response = copy.deepcopy(FAKE_RESPONSE)

        if any(term in message_lower for term in ("ownership", "transfer", "rc transfer")):
            response["service"] = {
                "service_id": "od_transfer_001",
                "service_name": "Vehicle Ownership Transfer",
                "state": "Odisha",
            }
            response["answer"] = "Here is the mock guide for vehicle ownership transfer."
            response["documents"] = [
                {"name": "Registration Certificate", "required": True},
                {"name": "Insurance Certificate", "required": True},
                {"name": "Buyer identity and address proof", "required": True},
                {"name": "Transfer forms", "required": True},
            ]
            response["steps"] = [
                "Open Vehicle Related Services on Parivahan.",
                "Choose Transfer of Ownership.",
                "Complete buyer and seller details.",
                "Upload documents and pay the displayed fee.",
                "Attend RTO verification when requested.",
            ]
        elif any(term in message_lower for term in ("renew", "renewal", "expired licence")):
            response["service"] = {
                "service_id": "od_dl_renew",
                "service_name": "Driving Licence Renewal",
                "state": "Odisha",
            }
            response["answer"] = "Here is the mock guide for driving licence renewal."
            response["documents"] = [
                {"name": "Existing Driving Licence", "required": True},
                {"name": "Recent Photograph", "required": True},
                {"name": "Address Proof when details changed", "required": False},
                {"name": "Medical Certificate when applicable", "required": False},
            ]
            response["steps"] = [
                "Open Driving Licence Services on Sarathi.",
                "Choose Driving Licence Renewal.",
                "Complete the application and upload documents.",
                "Pay the displayed fee.",
                "Attend an appointment when requested.",
            ]
        elif any(term in message_lower for term in ("registration", "register vehicle", "new vehicle")):
            response["service"] = {
                "service_id": "od_vehicle_reg",
                "service_name": "New Vehicle Registration",
                "state": "Odisha",
            }
            response["answer"] = "Here is the mock guide for new vehicle registration."
            response["documents"] = [
                {"name": "Vehicle Invoice", "required": True},
                {"name": "Insurance Certificate", "required": True},
                {"name": "Identity and Address Proof", "required": True},
                {"name": "Dealer Sale Certificate", "required": True},
            ]
            response["steps"] = [
                "Confirm whether the dealer started registration.",
                "Complete owner and vehicle details.",
                "Upload the requested documents.",
                "Pay registration tax and fees.",
                "Complete inspection when required.",
            ]
        else:
            response["service"] = {
                "service_id": "od_ll_001",
                "service_name": "Learner's Licence",
                "state": "Odisha",
            }
            response["answer"] = "Here is the mock guide for a Learner's Licence."
            response["documents"] = [
                {"name": "Proof of Age", "required": True},
                {"name": "Proof of Address", "required": True},
                {"name": "Recent Photograph", "required": True},
            ]
            response["steps"] = [
                "Open Sarathi and select Odisha.",
                "Choose New Learner's Licence.",
                "Complete the application form.",
                "Upload documents and pay the fee.",
                "Book and attend the learner's test.",
            ]
        return response

    try:
        api_response = requests.post(
            f"{st.session_state.api_url.rstrip('/')}/chat",
            json={
                "message": message,
                "session_id": st.session_state.session_id,
                "context": {"state": "Odisha"},
            },
            timeout=30,
        )
        api_response.raise_for_status()
        return api_response.json()
    except requests.RequestException as error:
        return {
            "response_type": "error",
            "answer": "The backend is unavailable. Start P2's FastAPI service or enable mock mode.",
            "caveats": [str(error)],
            "confidence": {"label": "low", "reason": "No backend response was received."},
        }


def response_to_speech_text(response: dict) -> str:
    parts = [str(response.get("answer", ""))]

    service = response.get("service")
    if isinstance(service, dict) and service.get("service_name"):
        parts.append(f"Service: {service['service_name']}.")

    documents = []
    for document in response.get("documents", [])[:6]:
        if isinstance(document, dict):
            documents.append(str(document.get("name", "")))
        else:
            documents.append(str(document))
    documents = [document for document in documents if document]
    if documents:
        parts.append("Documents: " + ", ".join(documents) + ".")

    steps = [str(step) for step in response.get("steps", [])[:5]]
    if steps:
        parts.append("Steps: " + " ".join(steps))

    if response.get("next_action"):
        parts.append(f"Next action: {response['next_action']}")

    return " ".join(part for part in parts if part).strip()[:950]


def attach_voice_response(
    response: dict,
    api_key: str,
    language_code: str,
    speaker: str,
) -> dict:
    voice_response = copy.deepcopy(response)
    speech_text = response_to_speech_text(response)
    if not speech_text:
        return voice_response

    localized_text = translate_text(speech_text, api_key, language_code)
    voice_response["_spoken_text"] = localized_text
    voice_response["_voice_language"] = language_code
    voice_response["_voice_audio"] = synthesize_speech(
        localized_text,
        api_key,
        language_code,
        speaker,
    )
    return voice_response


def send_feedback(answer: str, rating: str) -> None:
    feedback = {
        "session_id": st.session_state.session_id,
        "message": answer,
        "rating": rating,
    }

    if st.session_state.mock_mode:
        st.session_state.local_feedback.append(feedback)
        st.toast("Mock feedback captured locally.")
        return

    try:
        response = requests.post(
            f"{st.session_state.api_url.rstrip('/')}/feedback",
            json=feedback,
            timeout=10,
        )
        response.raise_for_status()
        st.toast("Feedback sent to the backend.")
    except requests.RequestException:
        st.toast("Feedback could not be sent.")


def render_response(response: dict, message_index: int) -> None:
    st.write(response.get("answer", "No answer was returned."))

    if response.get("response_type") == "clarification":
        clarification = response.get("clarification", {})
        options = clarification.get("options", [])
        if options:
            st.info("Please provide one of these options:")
            for option in options:
                st.write(f"- {option}")
        return

    service = response.get("service")
    if isinstance(service, dict):
        with st.container(border=True):
            st.markdown(f"### {service.get('service_name', 'Matched service')}")
            if service.get("state"):
                st.caption(f"Jurisdiction: {service['state']}")
    elif service:
        with st.container(border=True):
            st.markdown(f"### {service}")

    documents = response.get("documents", [])
    if documents:
        st.markdown("#### Document checklist")
        for document_index, document in enumerate(documents):
            if isinstance(document, dict):
                name = document.get("name", "Document")
                required = document.get("required", True)
            else:
                name = str(document)
                required = True
            label = f"{name}{' (required)' if required else ' (if applicable)'}"
            st.checkbox(label, key=f"document_{message_index}_{document_index}")

    steps = response.get("steps", [])
    if steps:
        st.markdown("#### Application steps")
        for step_number, step in enumerate(steps, start=1):
            st.markdown(f"**{step_number}.** {step}")

    if response.get("next_action"):
        st.success(f"Next action: {response['next_action']}")

    confidence = response.get("confidence", {})
    if isinstance(confidence, dict):
        label = confidence.get("label", "unknown")
        reason = confidence.get("reason", "")
    else:
        label = str(confidence)
        reason = ""
    st.markdown(f":green-badge[Confidence: {label.upper()}]")
    if reason:
        st.caption(reason)

    for caveat in response.get("caveats", []):
        st.warning(caveat)

    sources = response.get("sources", [])
    if sources:
        with st.expander("Official sources"):
            for source in sources:
                if isinstance(source, dict):
                    st.markdown(f"- [{source.get('title', 'Source')}]({source.get('url', '#')})")
                else:
                    st.write(f"- {source}")

    if response.get("_voice_error"):
        st.warning(response["_voice_error"])
    if response.get("_voice_audio"):
        st.markdown("#### Spoken response")
        st.audio(response["_voice_audio"], format="audio/wav")
        with st.expander("Spoken text"):
            st.write(response.get("_spoken_text", ""))

    left, right, spacer = st.columns([1, 1, 3])
    with left:
        if st.button("Helpful", key=f"helpful_{message_index}", use_container_width=True):
            send_feedback(response.get("answer", ""), "positive")
    with right:
        if st.button(
            "Not helpful",
            key=f"not_helpful_{message_index}",
            use_container_width=True,
        ):
            send_feedback(response.get("answer", ""), "negative")


voice_prompt = None
voice_source = None
detected_language = None

with st.sidebar:
    st.header("Frontend controls")
    st.toggle(
        "Use mock response",
        key="mock_mode",
        help="Keep enabled until P2 shares the FastAPI endpoint.",
    )
    st.text_input(
        "P2 backend URL",
        key="api_url",
        disabled=st.session_state.mock_mode,
    )
    if st.session_state.mock_mode:
        st.info("Mock mode: no backend is required.")
    else:
        st.success("API mode: requests are sent to P2's backend.")

    st.divider()
    st.header("Sarvam voice assistant")
    show_api_key = st.toggle(
        "Show API key",
        value=False,
        help="Keep disabled when presenting or sharing your screen.",
    )
    sarvam_api_key = st.text_input(
        "Sarvam API key",
        key="sarvam_api_key",
        type="default" if show_api_key else "password",
        help="The key stays in this Streamlit session and is not saved in app.py.",
    ).strip()
    input_language_name = st.selectbox("Spoken input language", INPUT_LANGUAGES)
    output_language_name = st.selectbox("Spoken reply language", OUTPUT_LANGUAGES)
    speaker = st.selectbox("Voice", SPEAKERS)
    speak_responses = st.toggle("Generate spoken replies", value=True)
    st.info("Use the microphone icon inside the chat box for voice questions.")

    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.caption(f"Feedback captured: {len(st.session_state.local_feedback)}")


backend_status = "Mock data" if st.session_state.mock_mode else "P2 FastAPI"
voice_status = "Sarvam ready" if sarvam_api_key else "Voice key needed"
st.markdown(
    f"""
    <div class="status-row">
        <span class="status-pill">{backend_status}</span>
        <span class="status-pill">{voice_status}</span>
        <span class="status-pill">English, Hindi and Odia</span>
    </div>
    """,
    unsafe_allow_html=True,
)

quick_prompts = {
    "Learner's Licence": "What documents are required for a learner's licence?",
    "Licence Renewal": "How do I renew my driving licence?",
    "Ownership Transfer": "How can I transfer vehicle ownership?",
    "New Registration": "How do I register a new vehicle in Odisha?",
}
quick_prompt = None
quick_columns = st.columns(4)
for column, (label, prompt) in zip(quick_columns, quick_prompts.items()):
    with column:
        if st.button(label, key=f"quick_{label}", use_container_width=True):
            quick_prompt = prompt

if not st.session_state.messages:
    st.markdown(
        """
        <div class="empty-state">
            Choose a quick service, type a question, or press the microphone in the chat box.
        </div>
        """,
        unsafe_allow_html=True,
    )


for index, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        if message["role"] == "assistant":
            render_response(message["content"], index)
        else:
            if message.get("source"):
                st.caption(message["source"])
            st.write(message["content"])


chat_submission = st.chat_input(
    "Ask an Odisha RTO question or use the microphone",
    accept_audio=True,
    audio_sample_rate=16000,
)

typed_prompt = quick_prompt
if chat_submission:
    typed_prompt = chat_submission.text.strip()
    voice_recording = chat_submission.audio

    if voice_recording is not None:
        if not sarvam_api_key:
            st.error("Enter your Sarvam API key in the sidebar before using the microphone.")
            typed_prompt = None
        else:
            try:
                with st.spinner("Listening and detecting the language..."):
                    voice_prompt, detected_language = transcribe_audio(
                        voice_recording,
                        sarvam_api_key,
                        INPUT_LANGUAGES[input_language_name],
                    )
                voice_source = f"Voice input detected as {detected_language}"
                st.toast(f"Transcript: {voice_prompt}")
            except (requests.RequestException, RuntimeError, ValueError) as error:
                st.error(str(error))
                typed_prompt = None

submitted_prompt = voice_prompt or typed_prompt
submitted_source = voice_source if voice_prompt else (
    "Quick service question" if quick_prompt else "Typed input"
)

if submitted_prompt:
    st.session_state.messages.append(
        {"role": "user", "content": submitted_prompt, "source": submitted_source}
    )
    with st.chat_message("user"):
        st.caption(submitted_source)
        st.write(submitted_prompt)

    with st.chat_message("assistant"):
        with st.spinner("Preparing your checklist..."):
            response = request_chat_response(submitted_prompt)
            if speak_responses and sarvam_api_key:
                try:
                    reply_language_code = OUTPUT_LANGUAGES[output_language_name]
                    if reply_language_code is None:
                        reply_language_code = (
                            detected_language
                            if detected_language in {"en-IN", "hi-IN", "od-IN"}
                            else "en-IN"
                        )
                    response = attach_voice_response(
                        response,
                        sarvam_api_key,
                        reply_language_code,
                        speaker,
                    )
                except (requests.RequestException, RuntimeError, ValueError) as error:
                    response["_voice_error"] = f"Text response succeeded, but voice failed: {error}"

        assistant_index = len(st.session_state.messages)
        render_response(response, assistant_index)

    st.session_state.messages.append({"role": "assistant", "content": response})

st.markdown(
    '<div class="footer-note">Prototype guidance only. Verify live requirements on official government portals.</div>',
    unsafe_allow_html=True,
)