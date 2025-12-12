from dataclasses import dataclass
from typing import List, Dict, Tuple

import streamlit as st


# =========================
# Page / Theme
# =========================
st.set_page_config(page_title="AI Tool & Model Selector", page_icon="🧮", layout="wide")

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
    cost_type: str
    strengths: List[str]
    best_for: List[str]
    constraints: List[str]


MODEL_CATALOG: List[ModelOption] =[
    # OpenAI
    ModelOption(
        name="GPT-4o",
        provider="OpenAI",
        cost_type="Paid API",
        strengths=["fast", "multimodal", "strong general reasoning"],
        best_for=["copilot", "customer_support", "document_qa", "agents", "multimodal"],
        constraints=["cloud_api"],
    ),
    ModelOption(
        name="GPT-4.1",
        provider="OpenAI",
        cost_type="Paid API",
        strengths=["strong coding", "strong reasoning", "good reliability"],
        best_for=["agents", "copilot", "workflow_automation", "document_qa"],
        constraints=["cloud_api"],
    ),
    ModelOption(
        name="o1",
        provider="OpenAI",
        cost_type="Paid API",
        strengths=["deep reasoning", "hard problems", "planning"],
        best_for=["agents", "complex_reasoning", "analysis_heavy", "design_docs"],
        constraints=["cloud_api", "higher_latency"],
    ),
    # Anthropic
    ModelOption(
        name="Claude 3.5 Sonnet",
        provider="Anthropic",
        cost_type="Paid API",
        strengths=["writing", "reasoning", "doc understanding"],
        best_for=["document_qa", "copilot", "customer_support", "policy_summaries"],
        constraints=["cloud_api"],
    ),
    ModelOption(
        name="Claude 3.5 Haiku",
        provider="Anthropic",
        cost_type="Paid API",
        strengths=["very fast", "cost-effective"],
        best_for=["customer_support", "triage", "light_agents"],
        constraints=["cloud_api"],
    ),
    # Google
    ModelOption(
        name="Gemini 1.5 Pro",
        provider="Google",
        cost_type="Paid API",
        strengths=["long context", "multimodal", "doc understanding"],
        best_for=["document_qa", "copilot", "long_context", "multimodal"],
        constraints=["cloud_api"],
    ),
    ModelOption(
        name="Gemini 1.5 Flash",
        provider="Google",
        cost_type="Paid API",
        strengths=["fast", "cost-effective"],
        best_for=["customer_support", "triage", "summaries"],
        constraints=["cloud_api"],
    ),
    # Meta OSS
    ModelOption(
        name="Llama 3.1 8B",
        provider="Meta (OSS)",
        cost_type="Free (Open-source)",
        strengths=["on-prem friendly", "low GPU footprint", "fine-tune friendly"],
        best_for=["onprem_copilot", "internal_tools", "light_rag", "summaries"],
        constraints=["self_host"],
    ),
    ModelOption(
        name="Llama 3.1 70B",
        provider="Meta (OSS)",
        cost_type="Free (Open-source)",
        strengths=["stronger reasoning", "enterprise self-host"],
        best_for=["onprem_copilot", "document_qa", "agents", "analysis_heavy"],
        constraints=["self_host", "gpu_required"],
    ),
    # Mistral
    ModelOption(
        name="Mistral Large",
        provider="Mistral",
        cost_type="Paid API or Self-host",
        strengths=["strong reasoning", "enterprise options"],
        best_for=["copilot", "document_qa", "agents", "analysis_heavy"],
        constraints=["cloud_api_or_self_host"],
    ),
    ModelOption(
        name="Mixtral 8x7B",
        provider="Mistral (OSS)",
        cost_type="Free (Open-source)",
        strengths=["good quality", "efficient MoE", "self-hostable"],
        best_for=["onprem_copilot", "document_qa", "summaries"],
        constraints=["self_host", "gpu_recommended"],
    ),
    # Legacy (kept as an option list item, but will never be recommended)
    ModelOption(
        name="GPT-2 (legacy)",
        provider="OpenAI (legacy)",
        cost_type="Free (Open-source)",
        strengths=["historical baseline"],
        best_for=["none_modern"],
        constraints=["not_recommended"],
    ),
]

HARDWARE_PRESETS: Dict[str, Dict] = {
    "No GPU (CPU-only)": {
        "when": "Cloud-API apps, light/medium traffic, RAG retrieval + API calls, or classic automation without local inference.",
        "examples": [
            "VM: 2–4 vCPU, 8–16GB RAM",
            "Server: 4–8 cores, 32GB RAM (on-prem)",
            "Docker + standard instance (no GPU)",
        ],
    },
    "Single GPU (Entry)": {
        "when": "Light local inference, small OSS models, light CV, or strict on-prem constraints with modest throughput.",
        "examples": ["1× NVIDIA L4", "1× NVIDIA T4", "1× RTX 4090 (lab/proto)"],
    },
    "Single GPU (Production)": {
        "when": "Higher throughput local inference, medium CV pipelines, or self-hosting mid/large models for a team.",
        "examples": ["1× NVIDIA A10", "1× NVIDIA A40", "1× NVIDIA A100 40GB"],
    },
    "Multi-GPU (Scale)": {
        "when": "Large OSS models (70B+), high concurrency, heavy CV analytics, or multiple apps sharing the same cluster.",
        "examples": ["2–4× A100/H100", "2–4× L40S", "K8s GPU node pool"],
    },
}

VECTOR_DB_OPTIONS = [
    ("Postgres + pgvector", "Best default for most teams; simple ops and cost-effective."),
    ("Pinecone", "Managed vector DB; scales easily with less ops."),
    ("Weaviate", "Flexible managed/self-host; good for hybrid search."),
    ("Milvus", "Popular OSS for high scale; more ops overhead."),
    ("Azure AI Search / Elastic", "If you already use enterprise search; hybrid search + enterprise integrations."),
]

RPA_OPTIONS = [
    ("UiPath", "Strong enterprise RPA + orchestrator."),
    ("Power Automate", "Great if you are Microsoft-first (M365)."),
    ("Automation Anywhere", "Enterprise RPA option."),
]


# =========================
# Helpers
# =========================
def budget_band_text(b: str) -> str:
    return {
        "Free": "Prototype using minimal traffic, free tiers, internal sandbox/testing only.",
        "$100–$1,000": "Very small pilot: single workflow, limited users, light usage.",
        "$1,100–$5,000": "Pilot/MVP: 1 use case, basic UI + integration.",
        "$5,100–$20,000": "Production v1: one department, steady usage.",
        "$20,100–$50,000": "Scaled v1: multiple teams, stronger security integration.",
        "$50,100–$200,000": "Enterprise rollout: multiple apps/use cases and robust platform components.",
        "$200,000+": "Enterprise platform: multi-use-case, HA, dedicated ops.",
    }[b]


def compute_recommended_architecture(
    app_type: str,
    integrations: List[str],
    primary_goal: str,
    output_mode: str,
    auth_mode: str,
    action_level: str,
    data_sources: List[str],
) -> List[str]:
    arch: List[str] = []

    # Common blocks
    if auth_mode != "None":
        arch.append(f"Authentication: {auth_mode}")

    if app_type in ["Document Q&A (RAG)", "Internal Search"]:
        arch.append("RAG (Retrieval-Augmented Generation) + LLM")
        arch.append("Ingestion + chunking + embeddings + vector retrieval")
        arch.append("Citations and source linking")
        if "PDF" in data_sources or "Scanned PDFs" in data_sources:
            arch.append("Document parsing pipeline (PDF/OCR as needed)")
        if "SharePoint" in integrations:
            arch.append("SharePoint connector ingestion")
        if "MS 365" in integrations or "Teams" in integrations:
            arch.append("M365/Teams sources (as permitted)")
        if primary_goal == "Reduce operational cost":
            arch.append("Deflection flows + curated KB answers")

    elif app_type in ["Customer Support Copilot", "Sales Copilot"]:
        arch.append("Copilot + tool calling")
        arch.append("Prompt templates + domain instructions")
        if "CRM" in integrations:
            arch.append("CRM actions (create/update tickets/leads)")
        if "ServiceNow" in integrations:
            arch.append("ITSM actions (create/update incidents/requests)")
        if output_mode == "Chat + Actions":
            arch.append("Action approvals for critical operations")
        if action_level in ["Write (create/update records)", "Execute (approve & run automations)"]:
            arch.append("Role-based permissions for actions")

    elif app_type == "Workflow Automation":
        arch.append("RPA + LLM (classification/extraction) + approvals")
        arch.append("Exception queue + replay for failed runs")
        if "SAP" in integrations:
            arch.append("SAP integration (API preferred; UI automation fallback)")
        if output_mode == "Chat":
            arch.append("Chat intake + automation status tracking")

    elif app_type == "Vision Inspection":
        arch.append("Computer Vision pipeline + alerting")
        arch.append("Optional LLM for summarization/reporting")
        if "Cameras" in integrations:
            arch.append("RTSP/ONVIF ingestion + retention policy")
        if output_mode == "Dashboard":
            arch.append("Quality dashboard + incident workflow")

    elif app_type == "Predictive Analytics":
        arch.append("Data pipeline + forecasting model")
        arch.append("Feature engineering + retraining cadence")
        if output_mode == "Dashboard":
            arch.append("KPI dashboard + alerts (threshold-based)")

    else:
        arch.append("LLM assistant + minimal integrations")
        arch.append("Start with a narrow measurable workflow")

    # Output mode notes
    if output_mode == "API Only":
        arch.append("Expose endpoints: /ask, /search, /action")
    elif output_mode == "Reports (PDF/Email)":
        arch.append("Report generation pipeline (PDF/Email templates)")

    # Data source / storage notes
    if "SQL DB" in data_sources or "Data Warehouse" in data_sources:
        arch.append("Structured data connector + query layer (guarded)")

    return arch


def select_models(
    app_type: str,
    deployment: str,
    usage: str,
    budget: str,
    latency_need: str,
    accuracy_need: str,
    vendor_pref: str,
    context_need: str,
) -> List[ModelOption]:
    tags = set()
    if app_type in ["Document Q&A (RAG)", "Internal Search"]:
        tags.add("document_qa")
    if app_type == "Customer Support Copilot":
        tags.add("customer_support")
    if app_type == "Sales Copilot":
        tags.add("copilot")
    if app_type == "Workflow Automation":
        tags.update(["workflow_automation", "agents"])
    if app_type == "Vision Inspection":
        tags.add("multimodal")
    if app_type == "Predictive Analytics":
        tags.add("analysis_heavy")

    want_self_host = deployment in ["On-prem", "Hybrid"]

    def vendor_allowed(m: ModelOption) -> bool:
        if vendor_pref == "No preference":
            return True
        if vendor_pref == "OpenAI":
            return m.provider.startswith("OpenAI")
        if vendor_pref == "Anthropic":
            return m.provider.startswith("Anthropic")
        if vendor_pref == "Google":
            return m.provider.startswith("Google")
        if vendor_pref == "Open-source only":
            return "OSS" in m.provider
        return True

    candidates: List[ModelOption] = []
    for m in MODEL_CATALOG:
        if "not_recommended" in m.constraints:
            continue
        if not vendor_allowed(m):
            continue
        if want_self_host:
            if "self_host" in m.constraints or "cloud_api_or_self_host" in m.constraints:
                candidates.append(m)
        else:
            candidates.append(m)

    def score(m: ModelOption) -> int:
        s = 0

        for t in tags:
            if t in m.best_for:
                s += 6

        # Context length preference (rough proxy)
        if context_need in ["Long", "Very long"]:
            if "long context" in m.strengths:
                s += 3

        # Latency
        if latency_need == "Ultra-low latency":
            if "very fast" in m.strengths or "fast" in m.strengths:
                s += 3
            if "higher_latency" in m.constraints:
                s -= 3
        elif latency_need == "Low latency":
            if "fast" in m.strengths or "cost-effective" in m.strengths:
                s += 2

        # Accuracy
        if accuracy_need == "High accuracy":
            if "strong reasoning" in m.strengths or "deep reasoning" in m.strengths:
                s += 3
        elif accuracy_need == "Balanced":
            if "good reliability" in m.strengths or "strong general reasoning" in m.strengths:
                s += 2

        # Usage & budget
        if usage == "High":
            if "very fast" in m.strengths or "fast" in m.strengths or "cost-effective" in m.strengths:
                s += 2

        if budget in ["Free", "$100–$1,000", "$1,100–$5,000"]:
            if "cost-effective" in m.strengths or "very fast" in m.strengths:
                s += 2
            if "deep reasoning" in m.strengths:
                s -= 1
            # Cost type preference for low budgets
            if m.cost_type.startswith("Free"):
                s += 3
            elif m.cost_type == "Paid API":
                s -= 2

        # On-prem preference
        if want_self_host and "cloud_api" in m.constraints:
            s -= 3
        if want_self_host and "self_host" in m.constraints:
            s += 3

        return s

    ranked = sorted(candidates, key=score, reverse=True)

    # Top 3, diversify by provider
    top: List[ModelOption] = []
    seen_provider = set()
    for m in ranked:
        if len(top) >= 3:
            break
        if m.provider in seen_provider and len(top) < 2:
            continue
        top.append(m)
        seen_provider.add(m.provider)

    return top


def recommend_hardware(
    app_type: str,
    deployment: str,
    usage: str,
    data_volume: str,
    concurrency: str,
    realtime: str,
) -> Tuple[str, List[str], str]:
    heavy_volume = data_volume in ["Large", "Very large"]
    heavy_conc = concurrency in ["50–200 concurrent", "200+ concurrent"]
    realtime_need = realtime in ["Real-time", "Near real-time"]

    if app_type == "Vision Inspection":
        if usage == "High" or heavy_volume or heavy_conc or realtime_need:
            tier = "Multi-GPU (Scale)"
        else:
            tier = "Single GPU (Production)"

    elif deployment in ["On-prem", "Hybrid"]:
        if app_type in ["Document Q&A (RAG)", "Internal Search", "Customer Support Copilot", "Sales Copilot", "Workflow Automation"]:
            if usage == "High" or heavy_volume or heavy_conc:
                tier = "Single GPU (Production)"
            else:
                tier = "Single GPU (Entry)"
        else:
            tier = "No GPU (CPU-only)"

    else:
        # Cloud API: typically no GPU needed unless doing CV locally
        tier = "No GPU (CPU-only)"

    preset = HARDWARE_PRESETS[tier]
    return tier, preset["examples"], preset["when"]


def pick_vector_db(deployment: str, integrations: List[str], data_volume: str) -> Tuple[str, str]:
    if deployment in ["On-prem", "Hybrid"]:
        return "Postgres + pgvector", "Simple, on-prem friendly, and cost-effective for most RAG implementations."
    if data_volume in ["Large", "Very large"]:
        return "Pinecone", "Managed scaling with less ops overhead for high-volume retrieval."
    if "SharePoint" in integrations or "MS 365" in integrations:
        return "Azure AI Search / Elastic", "If you already use enterprise search, it simplifies adoption and enterprise integration."
    return "Postgres + pgvector", "Best default: low ops complexity and solid performance for most teams."


def pick_rpa(preferred_stack: str) -> Tuple[str, str]:
    if preferred_stack == "Microsoft-first (M365/Azure)":
        return "Power Automate", "Best fit for Microsoft-first environments and fast integration with M365."
    return "UiPath", "Best general enterprise choice for orchestration and scaling."


def format_summary_text(payload: Dict) -> str:
    lines: List[str] = []
    lines.append("AI Tool Selector Summary")
    lines.append("")
    lines.append(f"Application: {payload['app_type']}")
    lines.append(f"Industry: {payload['industry']}")
    lines.append(f"Primary goal: {payload['primary_goal']}")
    lines.append(f"Output mode: {payload['output_mode']}")
    lines.append(f"Action level: {payload['action_level']}")
    lines.append("")
    lines.append(f"Deployment: {payload['deployment']}")
    lines.append(f"Data sensitivity: {payload['sensitivity']}")
    lines.append(f"Users: {payload['users']} | Usage: {payload['usage']} | Concurrency: {payload['concurrency']}")
    lines.append(f"Data volume: {payload['data_volume']} | Real-time: {payload['realtime']}")
    lines.append(f"Latency: {payload['latency_need']} | Accuracy: {payload['accuracy_need']} | Context: {payload['context_need']}")
    lines.append(f"Budget: {payload['budget']} | Timeline: {payload['timeline']} | Language: {payload['language']}")
    lines.append(f"Preferred stack: {payload['preferred_stack']} | Vendor preference: {payload['vendor_pref']}")
    lines.append(f"Authentication: {payload['auth_mode']}")
    if payload["data_sources"]:
        lines.append(f"Data sources: {', '.join(payload['data_sources'])}")
    if payload["integrations"]:
        lines.append(f"Integrations: {', '.join(payload['integrations'])}")

    lines.append("")
    lines.append("Recommended Architecture:")
    for a in payload["architecture"]:
        lines.append(f"- {a}")

    lines.append("")
    lines.append("Recommended Models:")
    for m in payload["models"]:
        lines.append(f"- {m['name']} ({m['provider']}) | Cost: {m['cost_type']}: " + ", ".join(m["strengths"]))

    lines.append("")
    lines.append("Hardware:")
    lines.append(f"- Tier: {payload['hardware_tier']}")
    lines.append(f"- Guidance: {payload['hardware_when']}")
    for ex in payload["hardware_examples"]:
        lines.append(f"- Example: {ex}")

    lines.append("")
    lines.append("Core Components:")
    if payload.get("vector_db_name"):
        lines.append(f"- Vector DB: {payload['vector_db_name']} — {payload['vector_db_why']}")
    if payload.get("rpa_name"):
        lines.append(f"- RPA: {payload['rpa_name']} — {payload['rpa_why']}")

    lines.append("")
    lines.append("Next Steps:")
    for n in payload["next_steps"]:
        lines.append(f"- {n}")

    return "\n".join(lines)


def badges(items: List[str]) -> None:
    if not items:
        st.write("None selected")
        return
    for x in items:
        st.markdown(f"<span class='badge'>{x}</span>", unsafe_allow_html=True)


# =========================
# Header
# =========================
left, right = st.columns([0.72, 0.28], vertical_alignment="top")
with left:
    st.image("Amer Logo.png", width=70)
    hl, ht = st.columns([0.12, 0.88], vertical_alignment="center")
    with hl:
        st.image("Amer Logo.png", width=60)
    with ht:
        st.title("🧮 AI Tool & Model Selector")
        st.caption("Professional questionnaire output: architecture, model options, and hardware guidance.")

with right:
    st.markdown(
        """
<div class="kpi">
  <h3>Output</h3>
  <p>Architecture + Models + Hardware</p>
  <div class="mini">Downloadable summary</div>
</div>
""",
        unsafe_allow_html=True,
    )


# =========================
# Sidebar (expanded questionnaire)
# =========================
with st.sidebar:
    st.header("Questionnaire")

    app_type = st.selectbox(
        "Application type",
        [
            "Document Q&A (RAG)",
            "Internal Search",
            "Customer Support Copilot",
            "Sales Copilot",
            "Workflow Automation",
            "Vision Inspection",
            "Predictive Analytics",
            "Meeting Notes / Minutes Assistant",
            "Contract Review Assistant",
            "Other",
        ],
    )

    industry = st.selectbox(
        "Industry",
        [
            "Government",
            "Oil & Gas",
            "Manufacturing",
            "Utilities",
            "Construction",
            "Retail",
            "Healthcare",
            "Education",
            "Financial Services",
            "Technology",
            "Logistics",
            "Telecom",
            "Other",
        ],
    )

    company_size = st.selectbox("Company size", ["Startup", "SME", "Mid-market", "Enterprise"])
    region = st.selectbox("Primary region", ["KSA/GCC", "MENA", "Europe", "North America", "Global"])

    primary_goal = st.selectbox(
        "Primary goal",
        [
            "Increase productivity",
            "Reduce operational cost",
            "Improve quality/compliance",
            "Increase revenue / conversion",
            "Improve customer experience",
            "Risk reduction",
        ],
    )

    output_mode = st.selectbox(
        "Output mode",
        [
            "Chat",
            "Chat + Actions",
            "Dashboard",
            "API Only",
            "Reports (PDF/Email)",
            "Embedded (inside existing app)",
        ],
    )

    action_level = st.selectbox(
        "Action level (what the assistant is allowed to do)",
        [
            "Read-only (answer/summarize)",
            "Suggest (draft outputs for approval)",
            "Write (create/update records)",
            "Execute (approve & run automations)",
        ],
    )

    st.divider()

    deployment = st.selectbox("Deployment", ["Cloud", "On-prem", "Hybrid"])
    sensitivity = st.selectbox("Data sensitivity", ["Public", "Internal", "Confidential", "Regulated"])
    language = st.selectbox("Language", ["English", "Arabic", "Both"])

    auth_mode = st.selectbox(
        "Authentication",
        [
            "None",
            "Email/password",
            "SSO (SAML/OIDC)",
            "Azure AD / Entra ID",
            "Okta",
        ],
    )

    st.divider()

    users = st.selectbox("Users", ["1–10", "11–50", "51–200", "200+"])
    usage = st.selectbox("Usage level", ["Low", "Medium", "High"])
    concurrency = st.selectbox("Expected concurrency", ["< 10 concurrent", "10–50 concurrent", "50–200 concurrent", "200+ concurrent"])

    data_volume = st.selectbox("Data volume", ["Small", "Medium", "Large", "Very large"])
    realtime = st.selectbox("Real-time requirement", ["Not needed", "Batch", "Near real-time", "Real-time"])
    context_need = st.selectbox("Context size need", ["Standard", "Long", "Very long"])

    latency_need = st.selectbox("Latency requirement", ["Ultra-low latency", "Low latency", "Balanced", "Not important"])
    accuracy_need = st.selectbox("Accuracy requirement", ["High accuracy", "Balanced", "Good enough"])

    st.divider()

    budget = st.selectbox(
        "Yearly AI budget",
        [
            "Free",
            "$100–$1,000",
            "$1,100–$5,000",
            "$5,100–$20,000",
            "$20,100–$50,000",
            "$50,100–$200,000",
            "$200,000+",
        ],
    )
    timeline = st.selectbox("Timeline", ["1–2 weeks", "1–2 months", "3–6 months", "6–12 months"])

    preferred_stack = st.selectbox(
        "Preferred stack",
        [
            "No preference",
            "Microsoft-first (M365/Azure)",
            "AWS-first",
            "GCP-first",
            "On-prem only",
        ],
    )

    vendor_pref = st.selectbox(
        "Model vendor preference",
        [
            "No preference",
            "OpenAI",
            "Anthropic",
            "Google",
            "Open-source only",
        ],
    )

    st.divider()

    data_sources = st.multiselect(
        "Data sources",
        [
            "PDF",
            "Scanned PDFs",
            "Word/Excel/PowerPoint",
            "Email",
            "Chat/Teams",
            "SharePoint/OneDrive",
            "SQL DB",
            "Data Warehouse",
            "Data Lake",
            "Images",
            "Video",
            "Tickets/CRM data",
            "Other",
        ],
    )

    integrations = st.multiselect(
        "Integrations",
        [
            "MS 365",
            "SharePoint",
            "Teams",
            "SAP",
            "CRM",
            "ServiceNow",
            "Email (Exchange/IMAP)",
            "Cameras",
            "IoT",
            "SQL Database",
            "Data Lake / DWH",
            "Custom API",
            "S3 / Blob Storage",
            "Kafka / MQ",
        ],
    )

    st.divider()
    run = st.button("Generate Recommendation", type="primary", use_container_width=True)


# =========================
# Main content
# =========================
if not run:
    st.subheader("How it works")
    st.write(
        "Complete the questionnaire in the sidebar. The app recommends a practical approach."
    )
else:
    architecture = compute_recommended_architecture(
        app_type=app_type,
        integrations=integrations,
        primary_goal=primary_goal,
        output_mode=output_mode,
        auth_mode=auth_mode,
        action_level=action_level,
        data_sources=data_sources,
    )

    models = select_models(
        app_type=app_type,
        deployment=deployment,
        usage=usage,
        budget=budget,
        latency_need=latency_need,
        accuracy_need=accuracy_need,
        vendor_pref=vendor_pref,
        context_need=context_need,
    )

    hardware_tier, hardware_examples, hardware_when = recommend_hardware(
        app_type=app_type,
        deployment=deployment,
        usage=usage,
        data_volume=data_volume,
        concurrency=concurrency,
        realtime=realtime,
    )

    vector_db_name, vector_db_why = (None, None)
    if app_type in ["Document Q&A (RAG)", "Internal Search", "Customer Support Copilot", "Sales Copilot", "Contract Review Assistant"]:
        vector_db_name, vector_db_why = pick_vector_db(deployment, integrations, data_volume)

    rpa_name, rpa_why = (None, None)
    if app_type == "Workflow Automation" or any(
        x in integrations for x in ["SAP", "MS 365", "CRM", "SharePoint", "ServiceNow", "Email (Exchange/IMAP)"]
    ):
        rpa_name, rpa_why = pick_rpa(preferred_stack)

    next_steps = [
        "Confirm success KPIs (time saved, cost reduced, error rate, SLA impact).",
        "Validate data sources and permissions; define exactly what the assistant can access and do.",
        "Build a pilot with measurable baseline (before/after) and clear acceptance criteria.",
        "Finalize deployment approach (cloud/on-prem/hybrid) and integration plan.",
        "Scale to additional workflows/use cases after ROI is proven.",
    ]

    payload = {
        "app_type": app_type,
        "industry": industry,
        "primary_goal": primary_goal,
        "output_mode": output_mode,
        "action_level": action_level,
        "deployment": deployment,
        "sensitivity": sensitivity,
        "usage": usage,
        "users": users,
        "concurrency": concurrency,
        "data_volume": data_volume,
        "realtime": realtime,
        "latency_need": latency_need,
        "accuracy_need": accuracy_need,
        "context_need": context_need,
        "budget": budget,
        "timeline": timeline,
        "language": language,
        "preferred_stack": preferred_stack,
        "vendor_pref": vendor_pref,
        "auth_mode": auth_mode,
        "data_sources": data_sources,
        "integrations": integrations,
        "architecture": architecture,
        "models": [{"name": m.name, "provider": m.provider, "cost_type": (m.cost_type or "Paid API"), "strengths": m.strengths, "constraints": m.constraints} for m in models],
        "hardware_tier": hardware_tier,
        "hardware_examples": hardware_examples,
        "hardware_when": hardware_when,
        "vector_db_name": vector_db_name,
        "vector_db_why": vector_db_why,
        "rpa_name": rpa_name,
        "rpa_why": rpa_why,
        "next_steps": next_steps,
    }

    # KPI Row
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        approach_label = "RAG" if any("RAG" in a for a in architecture) else ("CV" if app_type == "Vision Inspection" else "Copilot/Automation")
        st.markdown(f"""<div class="kpi"><h3>Approach</h3><p>{approach_label}</p></div>""", unsafe_allow_html=True)
    with k2:
        st.markdown(f"""<div class="kpi"><h3>Hardware</h3><p>{hardware_tier}</p></div>""", unsafe_allow_html=True)
    with k3:
        st.markdown(
            f"""<div class="kpi"><h3>Budget</h3><p>{budget}</p><div class="mini">{budget_band_text(budget)}</div></div>""",
            unsafe_allow_html=True,
        )
    with k4:
        st.markdown(f"""<div class="kpi"><h3>Timeline</h3><p>{timeline}</p></div>""", unsafe_allow_html=True)

    st.divider()

    c_left, c_right = st.columns([0.62, 0.38], vertical_alignment="top")

    with c_left:
        st.subheader("✅ Recommended Architecture")
        for a in architecture:
            st.markdown(f"- {a}")

        st.markdown("**Core components**")
        if vector_db_name:
            st.markdown(f"- **Vector DB:** {vector_db_name} — {vector_db_why}")
        if rpa_name:
            st.markdown(f"- **RPA:** {rpa_name} — {rpa_why}")

        st.markdown("**Data sources selected**")
        badges(data_sources)

        st.markdown("**Integrations selected**")
        badges(integrations)

        st.subheader("📌 Next Steps")
        for n in next_steps:
            st.markdown(f"- {n}")

    with c_right:
        st.subheader("🤖 Model Options")
        for m in models:
            with st.container(border=True):
                st.markdown(f"**{m.name}**  \n<span class='mini'>{m.provider}</span>", unsafe_allow_html=True)
                st.write("**Cost type:** " + (m.cost_type or "Paid API"))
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

    st.divider()

    # Export (download only)
    st.subheader("Export")
    summary_text = format_summary_text(payload)

    st.download_button(
        "Download summary (TXT)",
        data=summary_text.encode("utf-8"),
        file_name="ai_tool_selector_summary.txt",
        mime="text/plain",
        use_container_width=True,
    )
