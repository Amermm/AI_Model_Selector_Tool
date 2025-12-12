import textwrap
from dataclasses import dataclass
from typing import List, Dict, Tuple

import streamlit as st


# =========================
# Page / Theme
# =========================
st.set_page_config(page_title="AI Tool & Model Selector", page_icon="🧭", layout="wide")

st.markdown(
    """
<style>
.block-container { padding-top: 1.2rem; }
.kpi {
  border: 1px solid rgba(49, 51, 63, 0.2);
  border-radius: 14px;
  padding: 14px 16px;
  background: rgba(255,255,255,0.02);
}
.kpi h3 { margin: 0; font-size: 0.95rem; opacity: .9; }
.kpi p  { margin: 6px 0 0 0; font-size: 1.15rem; font-weight: 700; }
.mini { opacity: .8; font-size: .9rem; }
.badge {
  display:inline-block; padding:4px 10px; border-radius:999px;
  border:1px solid rgba(49, 51, 63, 0.25); margin-right:6px; margin-bottom:6px;
  font-size:.85rem; opacity:.95;
}
hr { margin: 0.75rem 0 0.75rem 0; }
</style>
""",
    unsafe_allow_html=True,
)


# =========================
# Data catalogs
# =========================
@dataclass
class ModelOption:
    name: str
    provider: str
    strengths: List[str]
    best_for: List[str]
    constraints: List[str]


MODEL_CATALOG: List[ModelOption] = [
    # OpenAI
    ModelOption(
        name="GPT-4o",
        provider="OpenAI",
        strengths=["fast", "multimodal", "strong general reasoning"],
        best_for=["copilot", "customer_support", "document_qa", "agents"],
        constraints=["cloud_api"],
    ),
    ModelOption(
        name="GPT-4.1",
        provider="OpenAI",
        strengths=["strong coding", "strong reasoning", "good reliability"],
        best_for=["agents", "copilot", "workflow_automation", "document_qa"],
        constraints=["cloud_api"],
    ),
    ModelOption(
        name="o1",
        provider="OpenAI",
        strengths=["deep reasoning", "hard problems", "planning"],
        best_for=["agents", "complex_reasoning", "design_docs", "analysis_heavy"],
        constraints=["cloud_api", "higher_latency"],
    ),
    # Anthropic
    ModelOption(
        name="Claude 3.5 Sonnet",
        provider="Anthropic",
        strengths=["writing", "reasoning", "doc understanding"],
        best_for=["document_qa", "copilot", "customer_support", "policy_summaries"],
        constraints=["cloud_api"],
    ),
    ModelOption(
        name="Claude 3.5 Haiku",
        provider="Anthropic",
        strengths=["very fast", "cost-effective"],
        best_for=["customer_support", "triage", "light_agents"],
        constraints=["cloud_api"],
    ),
    # Google
    ModelOption(
        name="Gemini 1.5 Pro",
        provider="Google",
        strengths=["long context", "multimodal", "doc/video understanding"],
        best_for=["document_qa", "copilot", "long_context"],
        constraints=["cloud_api"],
    ),
    ModelOption(
        name="Gemini 1.5 Flash",
        provider="Google",
        strengths=["fast", "cost-effective"],
        best_for=["customer_support", "triage", "summaries"],
        constraints=["cloud_api"],
    ),
    # Meta OSS
    ModelOption(
        name="Llama 3.1 8B",
        provider="Meta (OSS)",
        strengths=["on-prem friendly", "low GPU footprint", "fine-tune friendly"],
        best_for=["onprem_copilot", "internal_tools", "light_rag"],
        constraints=["self_host"],
    ),
    ModelOption(
        name="Llama 3.1 70B",
        provider="Meta (OSS)",
        strengths=["stronger reasoning", "enterprise self-host"],
        best_for=["onprem_copilot", "document_qa", "agents"],
        constraints=["self_host", "gpu_required"],
    ),
    # Mistral
    ModelOption(
        name="Mistral Large",
        provider="Mistral",
        strengths=["strong reasoning", "enterprise options"],
        best_for=["copilot", "document_qa", "agents"],
        constraints=["cloud_api_or_self_host"],
    ),
    ModelOption(
        name="Mixtral 8x7B",
        provider="Mistral (OSS)",
        strengths=["good quality", "efficient MoE", "self-hostable"],
        best_for=["onprem_copilot", "document_qa", "summaries"],
        constraints=["self_host", "gpu_recommended"],
    ),
    # Legacy (for reference)
    ModelOption(
        name="GPT-2 (legacy)",
        provider="OpenAI (legacy)",
        strengths=["historical baseline"],
        best_for=["none_modern"],
        constraints=["not_recommended"],
    ),
]

HARDWARE_PRESETS: Dict[str, Dict] = {
    "No GPU (CPU-only)": {
        "when": "Light workloads: RAG retrieval + small LLM API calls, low volume.",
        "examples": ["2–4 vCPU, 8–16GB RAM", "Standard VM", "Docker on small server"],
    },
    "Single GPU (Entry)": {
        "when": "Moderate local inference, light CV, small/medium OSS models.",
        "examples": ["1× NVIDIA L4", "1× NVIDIA T4", "1× RTX 4090 (lab/proto)"],
    },
    "Single GPU (Production)": {
        "when": "Higher throughput local inference, medium CV pipelines.",
        "examples": ["1× NVIDIA A10", "1× NVIDIA A40", "1× NVIDIA A100 40GB"],
    },
    "Multi-GPU (Scale)": {
        "when": "Large OSS models (70B+), high concurrency, heavy CV analytics.",
        "examples": ["2–4× A100/H100", "2–4× L40S", "K8s GPU node pool"],
    },
}

VECTOR_DB_OPTIONS = [
    ("Postgres + pgvector", "Best default for most teams; simple ops and cost-effective."),
    ("Pinecone", "Managed vector DB; scales easily with less ops."),
    ("Weaviate", "Flexible managed/self-host; good for hybrid search."),
    ("Milvus", "Popular OSS for high scale; more ops overhead."),
    ("Azure AI Search / Elastic", "If you already use enterprise search; hybrid search + governance."),
]

RPA_OPTIONS = [
    ("UiPath", "Strong enterprise RPA + governance + orchestrator."),
    ("Power Automate", "Great if you are Microsoft-first (M365)."),
    ("Automation Anywhere", "Enterprise RPA option with solid governance."),
]

OBSERVABILITY_OPTIONS = [
    "Prompt & response logging (redacted)",
    "Cost tracking per app/team",
    "Latency + error monitoring",
    "Offline evaluation suite (golden set)",
    "Human feedback loop + escalation",
]


# =========================
# Helpers
# =========================
def budget_band_text(b: str) -> str:
    return {
        "< $10k": "PoC scope: 1 use case, limited users, fastest time-to-value.",
        "$10–50k": "Production v1: one department, basic governance + monitoring.",
        "$50–200k": "Scaled rollout: multi-team, stronger security + evaluation pipeline.",
        "$200k+": "Enterprise platform: multiple copilots/use cases, dedicated ops and SSO/controls.",
    }[b]


def deployment_note(deployment: str, sensitivity: str) -> str | None:
    if sensitivity in ["Confidential", "Regulated"] or deployment in ["On-prem", "Hybrid"]:
        return "Governance required: RBAC/SSO, audit logging, PII redaction, data boundaries, and approved model/vendor list."
    return None


def compute_recommended_architecture(app_type: str, integrations: List[str]) -> List[str]:
    arch = []

    if app_type in ["Document Q&A (RAG)", "Internal Search"]:
        arch.append("RAG (Retrieval-Augmented Generation) + LLM")
        arch.append("Document ingestion + chunking + embeddings")
        arch.append("Citations + access control (RBAC)")
        if "SharePoint" in integrations:
            arch.append("SharePoint connector ingestion")
        if "MS 365" in integrations:
            arch.append("M365 / Exchange / Teams data sources (as allowed)")
    elif app_type in ["Customer Support Copilot", "Sales Copilot"]:
        arch.append("LLM Copilot + tool calling (CRM/KB)")
        arch.append("Guardrails + templates + human handoff")
        if "CRM" in integrations:
            arch.append("CRM actions (create ticket/lead, update status)")
    elif app_type == "Workflow Automation":
        arch.append("RPA + LLM (for classification/extraction) + approvals")
        arch.append("Audit logs + exception queue")
    elif app_type == "Vision Inspection":
        arch.append("Computer Vision pipeline + alerting")
        arch.append("Optional LLM for report generation")
        if "Cameras" in integrations:
            arch.append("RTSP/ONVIF ingestion + retention policy")
    elif app_type == "Predictive Analytics":
        arch.append("Data pipeline + feature engineering + forecasting model")
        arch.append("Monitoring + retraining schedule + BI dashboard")
    else:
        arch.append("LLM-based assistant + minimal integrations")
        arch.append("Start with a narrow, measurable workflow")

    return arch


def select_models(
    app_type: str,
    deployment: str,
    sensitivity: str,
    usage: str,
    budget: str,
) -> List[ModelOption]:
    # Map app types to internal tags
    tags = set()
    if app_type in ["Document Q&A (RAG)", "Internal Search"]:
        tags.update(["document_qa"])
    if app_type in ["Customer Support Copilot"]:
        tags.update(["customer_support"])
    if app_type in ["Sales Copilot"]:
        tags.update(["copilot"])
    if app_type == "Workflow Automation":
        tags.update(["workflow_automation", "agents"])
    if app_type == "Vision Inspection":
        tags.update(["multimodal"])
    if app_type == "Predictive Analytics":
        tags.update(["analysis_heavy"])

    want_self_host = deployment in ["On-prem", "Hybrid"] or sensitivity in ["Confidential", "Regulated"]

    # Start with candidates
    candidates = []
    for m in MODEL_CATALOG:
        if "not_recommended" in m.constraints:
            continue
        if want_self_host:
            # Prefer self-hostable or enterprise self-host options
            if "self_host" in m.constraints or "cloud_api_or_self_host" in m.constraints:
                candidates.append(m)
        else:
            candidates.append(m)

    # Score models
    def score(m: ModelOption) -> int:
        s = 0
        for t in tags:
            if t in m.best_for:
                s += 4
        if usage == "High" and ("fast" in m.strengths or "cost-effective" in m.strengths):
            s += 2
        if budget in ["< $10k", "$10–50k"] and ("cost-effective" in m.strengths or "very fast" in m.strengths):
            s += 2
        if want_self_host and ("self_host" in m.constraints):
            s += 3
        if want_self_host and ("cloud_api" in m.constraints):
            s -= 3
        if "higher_latency" in m.constraints and usage == "High":
            s -= 1
        return s

    ranked = sorted(candidates, key=score, reverse=True)

    # Return top 3 (diversify a bit)
    top = []
    seen_provider = set()
    for m in ranked:
        if len(top) >= 3:
            break
        if m.provider in seen_provider and len(top) < 2:
            continue
        top.append(m)
        seen_provider.add(m.provider)
    return top


def recommend_hardware(app_type: str, deployment: str, usage: str) -> Tuple[str, List[str], str]:
    # Simple heuristics
    if app_type == "Vision Inspection":
        if usage == "High":
            tier = "Multi-GPU (Scale)"
        else:
            tier = "Single GPU (Production)"
    elif deployment in ["On-prem", "Hybrid"]:
        if app_type in ["Document Q&A (RAG)", "Internal Search", "Customer Support Copilot", "Sales Copilot", "Workflow Automation"]:
            tier = "Single GPU (Entry)" if usage != "High" else "Single GPU (Production)"
        else:
            tier = "No GPU (CPU-only)"
    else:
        # Cloud API: GPU not required unless doing CV locally
        tier = "No GPU (CPU-only)"

    preset = HARDWARE_PRESETS[tier]
    return tier, preset["examples"], preset["when"]


def pick_vector_db(deployment: str, integrations: List[str]) -> Tuple[str, str]:
    if deployment in ["On-prem", "Hybrid"]:
        return "Postgres + pgvector", "Simple, on-prem friendly, and cost-effective for most RAG implementations."
    if "SharePoint" in integrations or "MS 365" in integrations:
        return "Azure AI Search / Elastic", "If you already use enterprise search, it simplifies governance and hybrid retrieval."
    return "Postgres + pgvector", "Best default: low ops complexity and solid performance for most teams."


def pick_rpa() -> Tuple[str, str]:
    return "Power Automate", "Best default if you already rely on Microsoft 365; otherwise consider UiPath for larger enterprise orchestration."


def format_summary_text(payload: Dict) -> str:
    lines = []
    lines.append(f"AI Tool Selector Summary")
    lines.append(f"Application: {payload['app_type']}")
    lines.append(f"Deployment: {payload['deployment']} | Data: {payload['sensitivity']} | Usage: {payload['usage']} | Users: {payload['users']}")
    lines.append(f"Budget: {payload['budget']} | Timeline: {payload['timeline']} | Language: {payload['language']}")
    if payload["integrations"]:
        lines.append(f"Integrations: {', '.join(payload['integrations'])}")
    lines.append("")
    lines.append("Recommended Approach:")
    for a in payload["architecture"]:
        lines.append(f"- {a}")
    lines.append("")
    lines.append("Recommended Models:")
    for m in payload["models"]:
        lines.append(f"- {m['name']} ({m['provider']}): " + ", ".join(m["strengths"]))
    lines.append("")
    lines.append("Hardware:")
    lines.append(f"- Tier: {payload['hardware_tier']}")
    lines.append(f"- Guidance: {payload['hardware_when']}")
    for ex in payload["hardware_examples"]:
        lines.append(f"- Example: {ex}")
    lines.append("")
    lines.append("Core Components:")
    lines.append(f"- Vector DB: {payload['vector_db_name']} — {payload['vector_db_why']}")
    if payload.get("rpa_name"):
        lines.append(f"- RPA: {payload['rpa_name']} — {payload['rpa_why']}")
    lines.append("")
    lines.append("Monitoring / Governance:")
    for o in payload["observability"]:
        lines.append(f"- {o}")
    if payload.get("governance_note"):
        lines.append("")
        lines.append("Governance Note:")
        lines.append(f"- {payload['governance_note']}")
    lines.append("")
    lines.append("Next Steps:")
    for n in payload["next_steps"]:
        lines.append(f"- {n}")
    return "\n".join(lines)


# =========================
# Header
# =========================
left, right = st.columns([0.72, 0.28], vertical_alignment="top")
with left:
    st.title("🧭 AI Tool & Model Selector")
    st.caption("A simple questionnaire that outputs a professional recommendation: approach, model options, and hardware guidance.")

with right:
    st.markdown(
        """
<div class="kpi">
  <h3>Output</h3>
  <p>Architecture + Models + Hardware</p>
  <div class="mini">with governance notes and next steps</div>
</div>
""",
        unsafe_allow_html=True,
    )


# =========================
# Sidebar (pro UI)
# =========================
with st.sidebar:
    st.header("Questionnaire")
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
    st.divider()
    deployment = st.selectbox("Deployment", ["Cloud", "On-prem", "Hybrid"])
    sensitivity = st.selectbox("Data sensitivity", ["Public", "Internal", "Confidential", "Regulated"])
    language = st.selectbox("Language", ["English", "Arabic", "Both"])
    st.divider()
    users = st.selectbox("Users", ["1–10", "11–50", "51–200", "200+"])
    usage = st.selectbox("Usage level", ["Low", "Medium", "High"])
    st.divider()
    budget = st.selectbox("Yearly AI budget", ["< $10k", "$10–50k", "$50–200k", "$200k+"])
    timeline = st.selectbox("Timeline", ["1–2 weeks", "1–2 months", "3–6 months"])
    integrations = st.multiselect(
        "Integrations",
        ["MS 365", "SharePoint", "SAP", "CRM", "Cameras", "IoT", "Custom API"],
    )

    st.divider()
    run = st.button("Generate Recommendation", type="primary", use_container_width=True)


# =========================
# Main content
# =========================
if not run:
    st.subheader("How it works")
    st.write(
        "Fill the questionnaire in the sidebar, then generate a recommendation. "
        "This is a fit/feasibility selector with practical implementation guidance."
    )

    st.markdown("**What you’ll get:**")
    st.write(
        "- Recommended architecture and components\n"
        "- Top model options by name (cloud or self-host)\n"
        "- Hardware tier guidance (including “No GPU needed” when applicable)\n"
        "- Governance notes and next steps"
    )

else:
    # Build recommendation payload
    architecture = compute_recommended_architecture(app_type, integrations)
    models = select_models(app_type, deployment, sensitivity, usage, budget)
    governance_note = deployment_note(deployment, sensitivity)

    hardware_tier, hardware_examples, hardware_when = recommend_hardware(app_type, deployment, usage)

    vector_db_name, vector_db_why = pick_vector_db(deployment, integrations)

    rpa_name, rpa_why = (None, None)
    if app_type == "Workflow Automation" or any(x in integrations for x in ["SAP", "MS 365", "CRM", "SharePoint"]):
        rpa_name, rpa_why = pick_rpa()

    next_steps = [
        "Confirm success KPIs (time saved, cost reduced, error rate, SLA impact).",
        "Validate data sources and access control (RBAC/SSO) early.",
        "Run a 2–4 week pilot with a feedback loop and measurable baseline.",
        "Productionize with monitoring, evaluations, and security approvals.",
        "Scale to additional workflows/use cases once ROI is proven.",
    ]

    payload = {
        "app_type": app_type,
        "deployment": deployment,
        "sensitivity": sensitivity,
        "usage": usage,
        "users": users,
        "budget": budget,
        "timeline": timeline,
        "language": language,
        "integrations": integrations,
        "architecture": architecture,
        "models": [
            {"name": m.name, "provider": m.provider, "strengths": m.strengths, "best_for": m.best_for, "constraints": m.constraints}
            for m in models
        ],
        "hardware_tier": hardware_tier,
        "hardware_examples": hardware_examples,
        "hardware_when": hardware_when,
        "vector_db_name": vector_db_name,
        "vector_db_why": vector_db_why,
        "rpa_name": rpa_name,
        "rpa_why": rpa_why,
        "observability": OBSERVABILITY_OPTIONS,
        "governance_note": governance_note,
        "next_steps": next_steps,
    }

    # KPI Row
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(
            f"""
<div class="kpi"><h3>Approach</h3><p>{("RAG" if "RAG" in " ".join(architecture) else "Copilot/Automation")}</p></div>
""",
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            f"""
<div class="kpi"><h3>Hardware</h3><p>{hardware_tier}</p></div>
""",
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f"""
<div class="kpi"><h3>Budget Band</h3><p>{budget}</p><div class="mini">{budget_band_text(budget)}</div></div>
""",
            unsafe_allow_html=True,
        )
    with k4:
        st.markdown(
            f"""
<div class="kpi"><h3>Timeline</h3><p>{timeline}</p></div>
""",
            unsafe_allow_html=True,
        )

    st.divider()

    # Layout: Recommendation + Details
    c_left, c_right = st.columns([0.62, 0.38], vertical_alignment="top")

    with c_left:
        st.subheader("✅ Recommended Architecture")
        for a in architecture:
            st.markdown(f"- {a}")

        st.markdown("**Core components**")
        st.markdown(f"- **Vector DB:** {vector_db_name} — {vector_db_why}")
        if rpa_name:
            st.markdown(f"- **RPA:** {rpa_name} — {rpa_why}")

        st.markdown("**Integrations selected**")
        if integrations:
            for x in integrations:
                st.markdown(f"<span class='badge'>{x}</span>", unsafe_allow_html=True)
        else:
            st.write("None selected")

        if governance_note:
            st.warning(governance_note)

        st.subheader("📌 Next Steps")
        for n in next_steps:
            st.markdown(f"- {n}")

    with c_right:
        st.subheader("🤖 Model Options (by name)")
        for m in models:
            with st.container(border=True):
                st.markdown(f"**{m.name}**  \n<span class='mini'>{m.provider}</span>", unsafe_allow_html=True)
                st.write("**Strengths:** " + ", ".join(m.strengths))
                if m.constraints:
                    st.write("**Constraints:** " + ", ".join(m.constraints))

        st.subheader("🖥️ Hardware Guidance")
        with st.container(border=True):
            st.markdown(f"**Tier:** {hardware_tier}")
            st.write(hardware_when)
            st.markdown("**Examples:**")
            for ex in hardware_examples:
                st.markdown(f"- {ex}")

        st.subheader("📈 Monitoring / Governance")
        with st.container(border=True):
            for o in OBSERVABILITY_OPTIONS:
                st.markdown(f"- {o}")

    st.divider()

    # Export / Copy
    st.subheader("Export / Share")
    summary_text = format_summary_text(payload)

    cA, cB, cC = st.columns([0.34, 0.33, 0.33])
    with cA:
        st.download_button(
            "Download summary (TXT)",
            data=summary_text.encode("utf-8"),
            file_name="ai_tool_selector_summary.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with cB:
        st.code(summary_text, language="text")
    with cC:
        st.write("Tip: You can paste the summary into an email/proposal, or turn it into a 1-page PDF later.")


