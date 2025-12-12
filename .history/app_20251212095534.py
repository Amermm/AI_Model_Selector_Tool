import streamlit as st

st.set_page_config(page_title="AI Tool Selector", page_icon="🧭", layout="wide")

st.title("🧭 AI Tool Selector")
st.caption("Answer a few questions to get a recommended AI approach, stack, and budget band.")

with st.form("questionnaire"):
    c1, c2, c3 = st.columns(3)

    with c1:
        app_type = st.selectbox(
            "Application type",
            [
                "Document Q&A (RAG)",
                "Customer Support Copilot",
                "Sales Copilot",
                "Workflow Automation",
                "Vision Inspection",
                "Predictive Analytics",
                "Internal Search",
                "Other",
            ],
        )
        deployment = st.selectbox("Deployment", ["Cloud", "On-prem", "Hybrid"])
        languages = st.selectbox("Language", ["English", "Arabic", "Both"])

    with c2:
        sensitivity = st.selectbox("Data sensitivity", ["Public", "Internal", "Confidential", "Regulated"])
        users = st.selectbox("Users", ["1–10", "11–50", "51–200", "200+"])
        usage = st.selectbox("Usage level", ["Low", "Medium", "High"])

    with c3:
        budget = st.selectbox("Yearly AI budget", ["< $10k", "$10–50k", "$50–200k", "$200k+"])
        timeline = st.selectbox("Timeline", ["1–2 weeks", "1–2 months", "3–6 months"])
        integrations = st.multiselect(
            "Integrations",
            ["MS 365", "SharePoint", "SAP", "CRM", "Cameras", "IoT", "Custom API"],
        )

    submitted = st.form_submit_button("Generate recommendation")


# ---------- Logic: Simple recommender ----------
def budget_band_text(b: str) -> str:
    return {
        "< $10k": "PoC / pilot scope (single use case, limited users).",
        "$10–50k": "Production v1 for one department + basic governance/monitoring.",
        "$50–200k": "Multi-team rollout + stronger security + evaluation/monitoring.",
        "$200k+": "Enterprise platform approach + multiple use cases + dedicated ops.",
    }[b]


def recommend(app_type: str, deployment: str, sensitivity: str, integrations: list[str]) -> tuple[list[dict], str | None]:
    recs: list[dict] = []

    # RAG / Search
    if app_type in ["Document Q&A (RAG)", "Internal Search"]:
        recs.append(
            {
                "title": "RAG + LLM (Enterprise Knowledge Assistant)",
                "why": "Best fit for answering from internal documents with controlled context and citations.",
                "stack": [
                    "LLM API (OpenAI/Azure/Open-source)",
                    "Embeddings + Vector DB (pgvector/Pinecone)",
                    "Ingestion (LlamaIndex/LangChain)",
                    "SSO + RBAC",
                    "Logging + evaluation",
                ],
                "cost_drivers": ["Document volume", "Query traffic", "Embedding refresh cadence", "Security needs"],
            }
        )

    # Automation
    if app_type == "Workflow Automation" or any(x in integrations for x in ["SAP", "MS 365", "CRM", "SharePoint"]):
        recs.append(
            {
                "title": "RPA + LLM (Automation Copilot)",
                "why": "Best when the work is repetitive and system-driven (emails, forms, SAP/CRM updates).",
                "stack": ["RPA (UiPath/Power Automate)", "LLM API", "Approvals (human-in-loop)", "Audit logs"],
                "cost_drivers": ["RPA licenses", "Bot count", "Transaction volume", "Exception rate"],
            }
        )

    # Vision
    if app_type == "Vision Inspection" or "Cameras" in integrations:
        recs.append(
            {
                "title": "Computer Vision (Edge/Cloud) + Optional LLM Reporting",
                "why": "Best for detection/inspection from images/video; LLM can generate summaries and reports.",
                "stack": ["CV model (YOLO/Detectron)", "Video pipeline", "Edge GPU (if needed)", "Alerting + dashboard"],
                "cost_drivers": ["Camera count", "FPS/retention", "GPU needs", "Training data volume"],
            }
        )

    # Predictive
    if app_type == "Predictive Analytics":
        recs.append(
            {
                "title": "Analytics / ML Forecasting",
                "why": "Best for predicting KPIs using structured historical data (demand, failures, churn).",
                "stack": ["Data warehouse/lake", "ML pipeline", "BI dashboard", "Retraining schedule"],
                "cost_drivers": ["Data readiness", "Pipeline ops", "Model monitoring", "Retraining cadence"],
            }
        )

    governance_note = None
    if sensitivity in ["Confidential", "Regulated"] or deployment in ["On-prem", "Hybrid"]:
        governance_note = "Add governance: access control (RBAC), audit logging, PII handling, and strong data boundaries."

    return recs[:3], governance_note


# ---------- Output ----------
if submitted:
    st.divider()
    st.subheader("✅ Recommendation")

    st.info(budget_band_text(budget))

    recs, governance_note = recommend(app_type, deployment, sensitivity, integrations)
    if governance_note:
        st.warning(governance_note)

    if not recs:
        st.write("No strong match found. Try changing the application type or adding integrations.")
    else:
        for r in recs:
            with st.container(border=True):
                st.markdown(f"### {r['title']}")
                st.write(r["why"])
                st.markdown("**Suggested stack**")
                st.write(" • " + "\n • ".join(r["stack"]))
                st.markdown("**Main cost drivers**")
                st.write(" • " + "\n • ".join(r["cost_drivers"]))

    st.subheader("Next steps")
    st.write(
        "1) Confirm target users and success KPIs\n"
        "2) Validate data availability and access\n"
        "3) Choose deployment & security model\n"
        "4) Run a 2–4 week pilot with feedback loop\n"
        "5) Productionize with monitoring and governance"
    )