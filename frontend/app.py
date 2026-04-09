import streamlit as st
import requests
import os

def _normalize_backend_url(raw_url: str) -> str:
    raw_url = raw_url.strip().rstrip("/")
    if raw_url.startswith(("http://", "https://")):
        return raw_url
    return f"https://{raw_url}"


BACKEND_URL = _normalize_backend_url(
    os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
)


def _get_backend_status() -> dict:
    try:
        response = requests.get(f"{BACKEND_URL}/status", timeout=5)
        if response.status_code == 200:
            return response.json()
    except Exception:
        pass
    return {"has_document": False, "filename": None, "chunks": 0}


st.set_page_config(
    page_title="CivicSense.AI | Civic Document Intelligence",
    page_icon="🏙️",
    layout="wide",
)


def _load_global_styles() -> None:
    """Inject custom CSS for a modern landing-style layout and navbar."""

    st.markdown(
        """
                <style>
                /* Overall page */
                .main {
                    /* Softer, neutral dark background instead of strong blue */
                    background: radial-gradient(circle at top left, #111827, #020202);
                    color: #e5e7eb;
                    font-family: "Inter", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
                }

                /* Tighter content width & less top padding */
                .block-container {
                    max-width: 1180px;
                    padding-top: 1.2rem;
                    padding-bottom: 3rem;
                }

                /* Top navbar */
                .civicsense-navbar {
                        position: sticky;
                        top: 0;
                        z-index: 999;
                        background: rgba(15, 23, 42, 0.96);
                        backdrop-filter: blur(10px);
                        border-bottom: 1px solid rgba(148, 163, 184, 0.25);
                    padding: 0.55rem 1.6rem 0.4rem 1.6rem;
                    margin: -0.8rem -3rem 0.4rem -3rem;
                }

                .civicsense-navbar-inner {
                        display: flex;
                        align-items: center;
                        justify-content: space-between;
                        max-width: 1100px;
                        margin: 0 auto;
                }

                .civicsense-logo {
                        display: flex;
                        flex-direction: column;
                }

                .civicsense-logo-title {
                    font-weight: 800;
                    letter-spacing: 0.08em;
                    text-transform: uppercase;
                    font-size: 0.9rem;
                    color: #f97316; /* warm accent instead of bright blue */
                }

                .civicsense-logo-subtitle {
                        font-size: 0.65rem;
                        text-transform: uppercase;
                        color: #9ca3af;
                }

                .civicsense-nav-links {
                        display: flex;
                        gap: 0.75rem;
                }

                .civicsense-nav-button button {
                    border-radius: 999px !important;
                    padding: 0.3rem 1.1rem !important;
                    border: 1px solid transparent !important;
                    background: transparent !important;
                    color: #e5e7eb !important;
                    font-size: 0.85rem !important;
                    transition: background 0.15s ease, border-color 0.15s ease, color 0.15s ease;
                }

                .civicsense-nav-button-active button {
                    border-radius: 999px !important;
                    padding: 0.3rem 1.1rem !important;
                    border: 1px solid #f97316 !important;
                    background: rgba(248, 171, 84, 0.15) !important;
                    color: #ffedd5 !important;
                }

                /* Hero section */
                .civicsense-hero-title {
                    font-size: 3rem;
                    line-height: 1.05;
                    font-weight: 800;
                    letter-spacing: -0.04em;
                    margin-bottom: 0.75rem;
                    background: linear-gradient(120deg, #f97316, #ec4899, #22c55e);
                    -webkit-background-clip: text;
                    color: transparent;
                }

                .civicsense-hero-tagline {
                        font-size: 1.05rem;
                        color: #cbd5f5;
                        max-width: 520px;
                }

                .civicsense-pill {
                        display: inline-flex;
                        align-items: center;
                        gap: 0.4rem;
                        font-size: 0.75rem;
                        text-transform: uppercase;
                        letter-spacing: 0.14em;
                        color: #a5b4fc;
                        padding: 0.25rem 0.9rem;
                        border-radius: 999px;
                        border: 1px solid rgba(129, 140, 248, 0.6);
                        background: rgba(15, 23, 42, 0.8);
                        margin-bottom: 0.75rem;
                }

                .civicsense-metric-card {
                        border-radius: 1rem;
                        padding: 0.9rem 1rem;
                        background: radial-gradient(circle at top left, #1e293b, #020617);
                        border: 1px solid rgba(51, 65, 85, 0.9);
                }

                .civicsense-metric-value {
                        font-size: 1.3rem;
                        font-weight: 700;
                        color: #e5e7eb;
                }

                .civicsense-metric-label {
                        font-size: 0.8rem;
                        color: #9ca3af;
                }

                .civicsense-section-title {
                        font-size: 1.3rem;
                        font-weight: 700;
                        margin-bottom: 0.2rem;
                }

                .civicsense-section-kicker {
                        font-size: 0.75rem;
                        text-transform: uppercase;
                        letter-spacing: 0.18em;
                        color: #9ca3af;
                        margin-bottom: 0.6rem;
                }

                .civicsense-card-grid {
                        display: grid;
                        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
                        gap: 1rem;
                }

                .civicsense-card {
                    border-radius: 1rem;
                    padding: 0.9rem 1rem;
                    background: linear-gradient(145deg, rgba(15, 23, 42, 0.95), rgba(30, 64, 175, 0.9));
                    border: 1px solid rgba(55, 65, 81, 0.9);
                    box-shadow: 0 18px 40px rgba(15, 23, 42, 0.7);
                    transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
                }

                .civicsense-card:hover {
                    transform: translateY(-2px);
                    box-shadow: 0 28px 60px rgba(15, 23, 42, 0.9);
                    border-color: rgba(96, 165, 250, 0.9);
                }

                .civicsense-card h4 {
                        margin: 0 0 0.4rem 0;
                        font-size: 0.95rem;
                }

                .civicsense-card p {
                        margin: 0;
                        font-size: 0.8rem;
                        color: #d1d5db;
                }

                .civicsense-chip-row {
                        display: flex;
                        flex-wrap: wrap;
                        gap: 0.4rem;
                        margin-top: 0.5rem;
                }

                .civicsense-chip {
                        font-size: 0.7rem;
                        padding: 0.15rem 0.55rem;
                        border-radius: 999px;
                        border: 1px solid rgba(148, 163, 184, 0.7);
                        color: #e5e7eb;
                }

                .civicsense-qa-panel {
                    border-radius: 1.1rem;
                    padding: 1rem 1.1rem;
                    background: radial-gradient(circle at top left, #020617, #020617);
                    border: 1px solid rgba(148, 163, 184, 0.6);
                    box-shadow: 0 18px 40px rgba(15, 23, 42, 0.75);
                }

                .civicsense-qa-label {
                        font-size: 0.8rem;
                        color: #9ca3af;
                        margin-bottom: 0.25rem;
                }

                .civicsense-answer-bubble {
                        border-radius: 0.9rem;
                        padding: 0.9rem 1rem;
                        margin-top: 0.6rem;
                        background: linear-gradient(135deg, rgba(22, 163, 74, 0.16), rgba(21, 128, 61, 0.02));
                        border: 1px solid rgba(34, 197, 94, 0.4);
                }

                .civicsense-answer-title {
                        font-size: 0.8rem;
                        text-transform: uppercase;
                        letter-spacing: 0.15em;
                        color: #bbf7d0;
                        margin-bottom: 0.2rem;
                }

                .civicsense-chat-shell {
                    border-radius: 1.35rem;
                    padding: 1rem;
                    background: linear-gradient(180deg, rgba(2, 6, 23, 0.96), rgba(15, 23, 42, 0.9));
                    border: 1px solid rgba(71, 85, 105, 0.85);
                    box-shadow: 0 24px 60px rgba(2, 6, 23, 0.72);
                }

                .civicsense-chat-header {
                    display: flex;
                    justify-content: space-between;
                    align-items: flex-start;
                    gap: 1rem;
                    margin-bottom: 0.9rem;
                }

                .civicsense-chat-title {
                    font-size: 1.35rem;
                    font-weight: 800;
                    letter-spacing: -0.03em;
                    color: #f8fafc;
                }

                .civicsense-chat-subtitle {
                    font-size: 0.84rem;
                    color: #94a3b8;
                    max-width: 700px;
                }

                .civicsense-status-chip {
                    display: inline-flex;
                    align-items: center;
                    gap: 0.35rem;
                    border-radius: 999px;
                    padding: 0.3rem 0.7rem;
                    border: 1px solid rgba(249, 115, 22, 0.5);
                    background: rgba(249, 115, 22, 0.12);
                    color: #fed7aa;
                    font-size: 0.75rem;
                    white-space: nowrap;
                }

                .civicsense-prompt-grid {
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
                    gap: 0.8rem;
                    margin: 0.75rem 0 1rem 0;
                }

                .civicsense-prompt-card {
                    border-radius: 1rem;
                    padding: 0.9rem 1rem;
                    background: rgba(15, 23, 42, 0.84);
                    border: 1px solid rgba(71, 85, 105, 0.85);
                }

                .civicsense-side-note {
                    border-radius: 1rem;
                    padding: 0.95rem 1rem;
                    background: linear-gradient(180deg, rgba(17, 24, 39, 0.96), rgba(2, 6, 23, 0.92));
                    border: 1px solid rgba(55, 65, 81, 0.9);
                }

                .civicsense-timeline {
                        border-left: 1px solid rgba(148, 163, 184, 0.5);
                        padding-left: 0.8rem;
                }

                .civicsense-timeline-step {
                        margin-bottom: 0.9rem;
                }

                .civicsense-timeline-step-title {
                        font-size: 0.85rem;
                        font-weight: 600;
                }

                .civicsense-timeline-step-body {
                    font-size: 0.8rem;
                    color: #cbd5f5;
                }

                .civicsense-footer {
                    margin-top: 2.5rem;
                    padding-top: 1rem;
                    border-top: 1px solid rgba(31, 41, 55, 0.9);
                    font-size: 0.75rem;
                    color: #6b7280;
                    display: flex;
                    justify-content: space-between;
                    gap: 1rem;
                    flex-wrap: wrap;
                }

                /* Hide Streamlit default menu, footer, and deploy button */
                #MainMenu {visibility: hidden;}
                footer {visibility: hidden;}
                .stDeployButton {display: none !important;}
                [data-testid="baseButton-header"] {display: none !important;}
                </style>
                """,
        unsafe_allow_html=True,
    )


def _set_page(page: str) -> None:
    st.session_state["civicsense_page"] = page


def _set_question(question: str) -> None:
    st.session_state["civicsense_prefill_question"] = question


def _ensure_chat_state() -> None:
    if "civicsense_chat_history" not in st.session_state:
        st.session_state["civicsense_chat_history"] = []


def _ask_backend(question: str, audience: str) -> tuple[bool, str]:
    try:
        response = requests.post(
            f"{BACKEND_URL}/ask",
            params={"question": question, "audience": audience},
            timeout=60,
        )
    except Exception as exc:
        return False, f"Could not reach the backend. {exc}"

    if response.status_code != 200:
        return False, response.text

    try:
        payload = response.json()
    except Exception:
        return False, response.text

    if "error" in payload:
        return False, payload["error"]

    return True, payload.get("answer", "No answer returned.")


def _navbar() -> None:
    if "civicsense_page" not in st.session_state:
        st.session_state["civicsense_page"] = "Home"

    current = st.session_state["civicsense_page"]
    if current == "Products":
        current = "Ask C.AI"
        st.session_state["civicsense_page"] = current

    st.markdown(
        """
                <div class="civicsense-navbar">
                    <div class="civicsense-navbar-inner">
                        <div class="civicsense-logo">
                            <span class="civicsense-logo-title">CIVICSENSE.AI</span>
                            <span class="civicsense-logo-subtitle">Civic document intelligence for every citizen</span>
                        </div>
                    </div>
                </div>
                """,
        unsafe_allow_html=True,
    )

    nav_cols = st.columns([3, 1, 1, 1, 1, 3])
    with nav_cols[1]:
        klass = (
            "civicsense-nav-button-active"
            if current == "Home"
            else "civicsense-nav-button"
        )
        with st.container():
            st.markdown(f"<div class='{klass}'>", unsafe_allow_html=True)
            st.button("Home", key="nav_home", on_click=_set_page, args=("Home",))
            st.markdown("</div>", unsafe_allow_html=True)
    with nav_cols[2]:
        klass = (
            "civicsense-nav-button-active"
            if current == "Ask C.AI"
            else "civicsense-nav-button"
        )
        with st.container():
            st.markdown(f"<div class='{klass}'>", unsafe_allow_html=True)
            st.button(
                "Ask C.AI", key="nav_ask", on_click=_set_page, args=("Ask C.AI",)
            )
            st.markdown("</div>", unsafe_allow_html=True)
    with nav_cols[3]:
        klass = (
            "civicsense-nav-button-active"
            if current == "Data"
            else "civicsense-nav-button"
        )
        with st.container():
            st.markdown(f"<div class='{klass}'>", unsafe_allow_html=True)
            st.button("Data", key="nav_data", on_click=_set_page, args=("Data",))
            st.markdown("</div>", unsafe_allow_html=True)
    with nav_cols[4]:
        klass = (
            "civicsense-nav-button-active"
            if current == "About"
            else "civicsense-nav-button"
        )
        with st.container():
            st.markdown(f"<div class='{klass}'>", unsafe_allow_html=True)
            st.button("About", key="nav_about", on_click=_set_page, args=("About",))
            st.markdown("</div>", unsafe_allow_html=True)


def _page_home() -> None:
    hero_left, hero_right = st.columns([1.5, 1])

    with hero_left:
        st.markdown(
            """
                        <div class="civicsense-pill">
                            <span>🚦 CivicSense.AI</span>
                            <span>Making public documents speak human</span>
                        </div>
                        """,
            unsafe_allow_html=True,
        )
        st.markdown(
            """
                        <div class="civicsense-hero-title">
                            Understand complex civic documents in seconds, not weeks.
                        </div>
                        <p class="civicsense-hero-tagline">
                            CivicSense.AI turns dense policy reports, tenders, guidelines, and research PDFs into
                            conversational answers that any citizen, official, or community group can understand.
                        </p>
                        """,
            unsafe_allow_html=True,
        )

        col_metrics = st.columns(3)
        with col_metrics[0]:
            st.markdown(
                """
                                <div class="civicsense-metric-card">
                                    <div class="civicsense-metric-value">10x</div>
                                    <div class="civicsense-metric-label">Faster discovery of key clauses</div>
                                </div>
                                """,
                unsafe_allow_html=True,
            )
        with col_metrics[1]:
            st.markdown(
                """
                                <div class="civicsense-metric-card">
                                    <div class="civicsense-metric-value">1 PDFs</div>
                                    <div class="civicsense-metric-label">Left unread in citizen inboxes</div>
                                </div>
                                """,
                unsafe_allow_html=True,
            )
        with col_metrics[2]:
            st.markdown(
                """
                                <div class="civicsense-metric-card">
                                    <div class="civicsense-metric-value">24/7</div>
                                    <div class="civicsense-metric-label">AI civic assistant availability</div>
                                </div>
                                """,
                unsafe_allow_html=True,
            )

    with hero_right:
        st.markdown(
            """
                        <div class="civicsense-qa-panel">
                            <div class="civicsense-section-kicker">Live product preview</div>
                            <div class="civicsense-section-title">Ask the loaded civic document</div>
                            <p style="font-size:0.8rem;color:#9ca3af;margin-bottom:0.8rem;">
                                Review the active source in the <b>Data</b> page, then ask natural language questions like:
                            </p>
                            <ul style="font-size:0.78rem;color:#cbd5f5;padding-left:1.2rem;margin-top:0;">
                                <li>"What are the eligibility criteria for this scheme?"</li>
                                <li>"Summarize obligations for the local body in plain language."</li>
                                <li>"Which section talks about citizen grievance redressal?"</li>
                            </ul>
                            <div class="civicsense-chip-row">
                                <span class="civicsense-chip">Retrieval-Augmented Generation (RAG)</span>
                                <span class="civicsense-chip">PDF-native</span>
                                <span class="civicsense-chip">Grounded answers</span>
                            </div>
                        </div>
                        """,
            unsafe_allow_html=True,
        )

    st.markdown(
        """
                <div class="civicsense-section-kicker">The problem we address</div>
                <div class="civicsense-section-title">Public information is available, but not accessible.</div>
                <p style="font-size:0.88rem;color:#e5e7eb;max-width:780px;">
                    Civic life is driven by documents: policies, tender notices, circulars, regulatory guidelines,
                    master plans, and environmental impact assessments. Each of these runs into hundreds of pages
                    of technical language, cross‑references, and legal clauses. Citizens, journalists, and even
                    officials struggle to extract the <em>one paragraph</em> they truly care about.
                </p>
                <p style="font-size:0.86rem;color:#9ca3af;max-width:780px;">
                    CivicSense.AI tackles this friction by letting people <strong>talk to their documents</strong>.
                    Instead of scanning PDFs line by line, users can ask, "What changes for my ward?" or
                    "How does this policy impact small businesses?"—and receive grounded, contextual answers
                    sourced directly from the text.
                </p>
                """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
                <div class="civicsense-section-kicker">Why CivicSense.AI</div>
                <div class="civicsense-section-title">Key advantages at a glance</div>
                """,
        unsafe_allow_html=True,
    )

    st.markdown("<div class='civicsense-card-grid'>", unsafe_allow_html=True)
    st.markdown(
        """
                <div class="civicsense-card">
                    <h4>Citizen-first understanding</h4>
                    <p>
                        Converts heavy civic documents into conversational answers that match how
                        people naturally ask questions, without requiring legal or technical background.
                    </p>
                </div>
                """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
                <div class="civicsense-card">
                    <h4>Grounded, document‑aware responses</h4>
                    <p>
                        Uses Retrieval‑Augmented Generation (RAG) over your exact PDF, keeping the model
                        anchored to policy text instead of hallucinating unsupported claims.
                    </p>
                </div>
                """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
                <div class="civicsense-card">
                    <h4>Designed for civic workflows</h4>
                    <p>
                        Optimized for typical documents in governance—tenders, RTI responses, impact assessments,
                        consultation papers, and urban planning reports.
                    </p>
                </div>
                """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
                <div class="civicsense-card">
                    <h4>Transparent and explainable</h4>
                    <p>
                        Encourages trust by aligning answers with underlying sections, making it easy
                        to cross‑verify interpretations and share context with others.
                    </p>
                </div>
                """,
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

    # Subtle footer like a software product site
    st.markdown(
        """
                <div class="civicsense-footer">
                        <span>© 2026 CivicSense.AI · Built for civic transparency.</span>
                        <span>Have feedback? Share your ideas with the CivicSense team.</span>
                </div>
                """,
        unsafe_allow_html=True,
    )


def _page_products() -> None:
    status = _get_backend_status()

    st.markdown(
        """
                <div class="civicsense-section-kicker">Products</div>
                <div class="civicsense-section-title">Civic Q&A over your PDFs</div>
                <p style="font-size:0.86rem;color:#9ca3af;max-width:760px;">
                    Upload any civic document—policies, circulars, budget briefs, project proposals—and
                    instantly ask questions in natural language. The assistant will reason over the
                    contents of your PDF using a vector store and retrieval‑augmented generation.
                </p>
                """,
        unsafe_allow_html=True,
    )

    col_left, col_right = st.columns([1.1, 1])

    with col_left:
        st.markdown(
            """
                        <div class="civicsense-qa-panel">
                            <div class="civicsense-qa-label">Step 1 · Upload a PDF</div>
                        """,
            unsafe_allow_html=True,
        )

        if status.get("has_document"):
            st.success(
                f"Saved document available: {status.get('filename') or 'Uploaded PDF'} "
                f"({status.get('chunks', 0)} chunks indexed). You can refresh and keep asking questions without re-uploading."
            )

        uploaded_file = st.file_uploader("Upload a civic document (PDF)", type="pdf")

        if uploaded_file is not None:
            with st.spinner("Uploading and processing your PDF with CivicSense.AI..."):
                try:
                    res = requests.post(
                        f"{BACKEND_URL}/upload",
                        files={"file": uploaded_file},
                    )
                except Exception as exc:  # Network/connection issues
                    st.error(
                        "Could not reach the backend. Please ensure it is running."
                    )
                    st.code(str(exc))
                    res = None

            if res is not None:
                if res.status_code == 200:
                    try:
                        upload_payload = res.json()
                        st.success(
                            f"PDF uploaded and indexed successfully: {upload_payload.get('filename', uploaded_file.name)}."
                        )
                    except Exception:
                        st.success("PDF uploaded and indexed successfully.")
                else:
                    st.error("PDF upload failed.")
                    st.code(res.text)
                    st.stop()

        st.markdown(
            """
                            <div class="civicsense-qa-label">Step 2 · Ask a question</div>
                        </div>
                        """,
            unsafe_allow_html=True,
        )

        question = st.text_input(
            "Ask a question from the uploaded document",
            placeholder="e.g. What are the key responsibilities of the local authority?",
        )

        audience_label = st.radio(
            "Choose answer style",
            options=["General citizen", "Lawyer"],
            horizontal=True,
            help="General citizen gives a plain-language answer. Lawyer gives a more formal, detailed legal-style answer.",
        )
        audience = "lawyer" if audience_label == "Lawyer" else "general"

        ask_col1, ask_col2 = st.columns([1, 2])
        with ask_col1:
            ask_clicked = st.button("Ask CivicSense.AI", type="primary")
        with ask_col2:
            st.caption("The answer will be generated using the RAG backend.")

        if ask_clicked:
            if not question:
                st.warning("Please enter a question first.")
                st.stop()

            with st.spinner("Thinking over your document..."):
                try:
                    res = requests.post(
                        f"{BACKEND_URL}/ask",
                        params={"question": question, "audience": audience},
                    )
                except Exception as exc:
                    st.error(
                        "Could not reach the backend. Please ensure it is running."
                    )
                    st.code(str(exc))
                    st.stop()

            if res.status_code != 200:
                st.error("Backend error while generating an answer.")
                st.code(res.text)
                st.stop()

            try:
                payload = res.json()
                if "error" in payload:
                    st.error(payload["error"])
                else:
                    answer = payload.get("answer", "No answer returned.")
                    st.markdown(
                        """
                                                <div class="civicsense-answer-bubble">
                                                    <div class="civicsense-answer-title">Answer from your document</div>
                                                """,
                        unsafe_allow_html=True,
                    )
                    st.write(answer)
                    st.markdown("</div>", unsafe_allow_html=True)
            except Exception:
                st.error("Invalid response from backend.")
                st.code(res.text)

    with col_right:
        st.markdown("\n")
        st.markdown(
            """
                        <div class="civicsense-section-kicker">Typical civic use cases</div>
                        <div class="civicsense-timeline">
                            <div class="civicsense-timeline-step">
                                <div class="civicsense-timeline-step-title">Citizens reading new policies</div>
                                <div class="civicsense-timeline-step-body">
                                    Quickly understand how a new scheme, ward notification, or planning regulation
                                    affects a specific neighborhood or demographic group.
                                </div>
                            </div>
                            <div class="civicsense-timeline-step">
                                <div class="civicsense-timeline-step-title">Officials briefing stakeholders</div>
                                <div class="civicsense-timeline-step-body">
                                    Generate concise, plain‑language explanations of technical clauses to share with
                                    elected representatives, departments, and citizen groups.
                                </div>
                            </div>
                            <div class="civicsense-timeline-step">
                                <div class="civicsense-timeline-step-title">Journalists and researchers</div>
                                <div class="civicsense-timeline-step-body">
                                    Surface relevant sections across large reports to support investigations,
                                    data stories, and comparative analysis across multiple policy documents.
                                </div>
                            </div>
                            <div class="civicsense-timeline-step">
                                <div class="civicsense-timeline-step-title">Community advocacy</div>
                                <div class="civicsense-timeline-step-body">
                                    Equip resident welfare associations and NGOs with instant access to the
                                    clauses that matter for planning objections, RTI follow‑ups, and hearings.
                                </div>
                            </div>
                        </div>
                        """,
            unsafe_allow_html=True,
        )


def _page_ask() -> None:
    status = _get_backend_status()
    _ensure_chat_state()

    st.markdown(
        """
                <div class="civicsense-section-kicker">Ask C.AI</div>
                <div class="civicsense-section-title">A grounded civic Q&A workspace</div>
                <p style="font-size:0.86rem;color:#9ca3af;max-width:760px;">
                    Chat with the configured document in a focused analyst workspace. CivicSense.AI uses
                    the saved PDF context to answer in plain language or with a more legal drafting style.
                </p>
                """,
        unsafe_allow_html=True,
    )

    hero_left, hero_right = st.columns([1.55, 0.95])

    with hero_left:
        st.markdown(
            """
                        <div class="civicsense-chat-shell">
                            <div class="civicsense-chat-header">
                                <div>
                                    <div class="civicsense-chat-title">Ask C.AI</div>
                                    <div class="civicsense-chat-subtitle">
                                        Ask targeted questions, compare interpretations, and switch between a citizen-friendly
                                        answer and a lawyer-style explanation without leaving the conversation.
                                    </div>
                                </div>
                                <div class="civicsense-status-chip">Saved context</div>
                            </div>
                        """,
            unsafe_allow_html=True,
        )

        if status.get("has_document"):
            st.caption(
                f"Active document: {status.get('filename') or 'Configured PDF'} | "
                f"{status.get('chunks', 0)} indexed chunks"
            )
        else:
            st.warning("No preloaded document is available yet. Configure the backend document before deployment.")

        st.markdown(
            """
                        <div class="civicsense-prompt-grid">
                            <div class="civicsense-prompt-card">
                                <strong>Summaries</strong><br/>
                                Ask for a short explanation of the most important obligations, exclusions, or deadlines.
                            </div>
                            <div class="civicsense-prompt-card">
                                <strong>Clause discovery</strong><br/>
                                Find the exact passages discussing eligibility, compliance requirements, or grievance handling.
                            </div>
                            <div class="civicsense-prompt-card">
                                <strong>Comparative framing</strong><br/>
                                Switch between a plain answer for citizens and a lawyer-style reading for formal review.
                            </div>
                        </div>
                        """,
            unsafe_allow_html=True,
        )

        audience_label = st.radio(
            "Choose answer style",
            options=["General citizen", "Lawyer"],
            horizontal=True,
            help="General citizen gives a plain-language answer. Lawyer gives a more formal, detailed legal-style answer.",
        )
        audience = "lawyer" if audience_label == "Lawyer" else "general"

        suggestion_cols = st.columns(3)
        suggestions = [
            "Summarize the key obligations in this document.",
            "Which section discusses eligibility criteria?",
            "What is the grievance redressal process?",
        ]
        for idx, suggestion in enumerate(suggestions):
            with suggestion_cols[idx]:
                st.button(
                    suggestion,
                    key=f"suggestion_{idx}",
                    use_container_width=True,
                    on_click=_set_question,
                    args=(suggestion,),
                    disabled=not status.get("has_document"),
                )

        for message in st.session_state["civicsense_chat_history"]:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        prompt = st.chat_input(
            "Ask about the loaded document",
            disabled=not status.get("has_document"),
        )
        if not prompt and st.session_state.get("civicsense_prefill_question"):
            prompt = st.session_state.pop("civicsense_prefill_question")

        if prompt:
            user_content = f"{prompt}\n\n`Audience: {audience_label}`"
            st.session_state["civicsense_chat_history"].append(
                {"role": "user", "content": user_content}
            )
            with st.chat_message("user"):
                st.markdown(user_content)

            with st.chat_message("assistant"):
                with st.spinner("Thinking over your document..."):
                    ok, answer = _ask_backend(prompt, audience)
                if ok:
                    st.markdown(answer)
                    st.session_state["civicsense_chat_history"].append(
                        {"role": "assistant", "content": answer}
                    )
                else:
                    st.error(answer)
                    st.session_state["civicsense_chat_history"].append(
                        {"role": "assistant", "content": f"Error: {answer}"}
                    )

        st.markdown("</div>", unsafe_allow_html=True)

    with hero_right:
        st.markdown(
            """
                        <div class="civicsense-side-note">
                            <div class="civicsense-section-kicker">Workspace notes</div>
                            <div class="civicsense-section-title">How to use Ask C.AI effectively</div>
                            <div class="civicsense-timeline">
                                <div class="civicsense-timeline-step">
                                    <div class="civicsense-timeline-step-title">Start with one document</div>
                                    <div class="civicsense-timeline-step-body">
                                        The backend serves one preloaded document, so users can start asking questions immediately.
                                    </div>
                                </div>
                                <div class="civicsense-timeline-step">
                                    <div class="civicsense-timeline-step-title">Switch answer modes</div>
                                    <div class="civicsense-timeline-step-body">
                                        Use General citizen for clarity and Lawyer when you want more formal language and interpretive nuance.
                                    </div>
                                </div>
                                <div class="civicsense-timeline-step">
                                    <div class="civicsense-timeline-step-title">Ask clause-level questions</div>
                                    <div class="civicsense-timeline-step-body">
                                        Questions about deadlines, obligations, authorities, exclusions, and procedures work best.
                                    </div>
                                </div>
                            </div>
                        </div>
                        """,
            unsafe_allow_html=True,
        )


def _page_data() -> None:
    status = _get_backend_status()

    st.markdown(
        """
                <div class="civicsense-section-kicker">Data</div>
                <div class="civicsense-section-title">Current knowledge source</div>
                <p style="font-size:0.86rem;color:#9ca3af;max-width:760px;">
                    This deployed application uses one preloaded document. Uploads are disabled, and Ask C.AI
                    always answers from the document currently configured on the backend.
                </p>
                """,
        unsafe_allow_html=True,
    )

    left_col, right_col = st.columns([1.15, 0.85])

    with left_col:
        st.markdown(
            """
                        <div class="civicsense-qa-panel">
                            <div class="civicsense-section-kicker">Loaded document</div>
                            <div class="civicsense-section-title">Production document overview</div>
                        """,
            unsafe_allow_html=True,
        )

        if status.get("has_document"):
            st.success(
                f"Current active document: {status.get('filename') or 'Configured PDF'} "
                f"({status.get('chunks', 0)} chunks indexed)."
            )
            if status.get("title"):
                st.markdown(f"**Title:** {status.get('title')}")
            if status.get("source_url"):
                st.markdown(f"**Source:** {status.get('source_url')}")
            if status.get("summary"):
                st.markdown(f"**Summary:** {status.get('summary')}")
        else:
            st.error("No production document is loaded on the backend.")

        st.info("Uploads are disabled in the deployed application.")

        st.markdown("</div>", unsafe_allow_html=True)

    with right_col:
        st.markdown(
            """
                        <div class="civicsense-side-note">
                            <div class="civicsense-section-kicker">What happens next</div>
                            <div class="civicsense-timeline">
                                <div class="civicsense-timeline-step">
                                    <div class="civicsense-timeline-step-title">1. Preloaded source</div>
                                    <div class="civicsense-timeline-step-body">
                                        The backend ships with one preprocessed document state so no user upload is required.
                                    </div>
                                </div>
                                <div class="civicsense-timeline-step">
                                    <div class="civicsense-timeline-step-title">2. Stable experience</div>
                                    <div class="civicsense-timeline-step-body">
                                        Every visitor queries the same loaded document, which keeps answers and demos consistent.
                                    </div>
                                </div>
                                <div class="civicsense-timeline-step">
                                    <div class="civicsense-timeline-step-title">3. Conversation</div>
                                    <div class="civicsense-timeline-step-body">
                                        Move to Ask C.AI to use a chat-style interface for grounded Q&A.
                                    </div>
                                </div>
                            </div>
                        </div>
                        """,
            unsafe_allow_html=True,
        )


def _page_about() -> None:
    st.markdown(
        """
                <div class="civicsense-section-kicker">Behind the scenes</div>
                <div class="civicsense-section-title">How CivicSense.AI works under the hood</div>
                <p style="font-size:0.86rem;color:#9ca3af;max-width:780px;">
                    CivicSense.AI is built as a Retrieval‑Augmented Generation (RAG) pipeline. The deployed
                    application uses a preloaded civic document, extracts its text into searchable chunks, and then—at question time—
                    retrieves only the most relevant passages to ground the answer.
                </p>
                """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown(
            """
                        <div class="civicsense-section-kicker">RAG pipeline</div>
                        <div class="civicsense-timeline">
                            <div class="civicsense-timeline-step">
                                <div class="civicsense-timeline-step-title">1 · Document ingestion</div>
                                <div class="civicsense-timeline-step-body">
                                    The configured civic document is processed into clean text while preserving
                                    important sections and structure.
                                </div>
                            </div>
                            <div class="civicsense-timeline-step">
                                <div class="civicsense-timeline-step-title">2 · Vectorization & indexing</div>
                                <div class="civicsense-timeline-step-body">
                                    Text chunks are encoded into dense vectors and stored in a vector index.
                                    This allows rapid similarity search across long documents.
                                </div>
                            </div>
                            <div class="civicsense-timeline-step">
                                <div class="civicsense-timeline-step-title">3 · Intelligent retrieval</div>
                                <div class="civicsense-timeline-step-body">
                                    When a user asks a question, the system pulls only the most relevant
                                    passages from the index—these snippets become the context for the model.
                                </div>
                            </div>
                            <div class="civicsense-timeline-step">
                                <div class="civicsense-timeline-step-title">4 · Grounded generation</div>
                                <div class="civicsense-timeline-step-body">
                                    A language model is prompted with the retrieved context and instructed to
                                    answer strictly from it, reducing hallucinations and improving traceability.
                                </div>
                            </div>
                        </div>
                        """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            """
                        <div class="civicsense-section-kicker">Impact for stakeholders</div>
                        <div class="civicsense-card-grid">
                            <div class="civicsense-card">
                                <h4>Civic transparency</h4>
                                <p>
                                    Makes it easier for residents to trace decisions back to the exact
                                    clauses and pages where they were defined, building trust in institutions.
                                </p>
                            </div>
                            <div class="civicsense-card">
                                <h4>Operational efficiency</h4>
                                <p>
                                    Reduces time officials spend repeatedly answering common queries from
                                    citizens, freeing capacity for deeper planning and execution work.
                                </p>
                            </div>
                            <div class="civicsense-card">
                                <h4>Inclusive governance</h4>
                                <p>
                                    Lowers the barrier for people who may not be fluent in bureaucratic
                                    or legal language, enabling more voices to participate meaningfully.
                                </p>
                            </div>
                            <div class="civicsense-card">
                                <h4>Reusable civic knowledge</h4>
                                <p>
                                    Every processed document becomes a reusable, queryable knowledge asset
                                    that can power future analysis, dashboards, and community storytelling.
                                </p>
                            </div>
                        </div>
                        """,
            unsafe_allow_html=True,
        )

    st.info(
        "Open the Data page to inspect the configured document, then use Ask C.AI for the live chat workspace.",
        icon="➡️",
    )


def main() -> None:
    _load_global_styles()
    _navbar()

    page = st.session_state.get("civicsense_page", "Home")

    if page == "Home":
        _page_home()
    elif page == "Ask C.AI":
        _page_ask()
    elif page == "Data":
        _page_data()
    else:
        _page_about()


if __name__ == "__main__":
    main()
