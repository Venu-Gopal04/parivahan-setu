# Parivahan Setu - Transport & RTO Services AI

**Problem Statement 5 - Transport and RTO Services AI**
**Team:** [Your Team Name]

## 1. Problem

Citizens frequently need guidance for transport and RTO services (learner's license, driving license renewal, vehicle registration, ownership transfer, e-challan understanding, etc.). Process details, required documents, and service channels differ by state and service type, leading to incomplete applications, repeated visits, and dependency on intermediaries.

## 2. Objective

Build a working, data-backed AI/GenAI prototype that helps citizens ask questions about selected transport/RTO services in Odisha and receive clear, grounded guidance on process steps, required documents, and next actions — without acting as an official approval, legal, or payment system.

## 3. Scope

**In scope — 4 services, Odisha:**
- Driving License Renewal
- New Vehicle Registration
- e-Challan Understanding
- Learner's License

**Out of scope:**
- Real government system integration (shown only as future-integration placeholders)
- States beyond Odisha
- Legal/approval authority of any kind

## 4. Architecture (Five-Layer Build)

| Layer | What it does | Where in this repo |
|---|---|---|
| **Data Layer** | Curated Odisha RTO service records with metadata (source, confidence, status, jurisdiction) | `data/raw/*.json` |
| **RAG Layer** | Chunking, embedding (sentence-transformers), vector storage and retrieval (ChromaDB) | `rag/build_index.py`, `rag/retrieve.py` |
| **Intelligence Layer** | Service matching via semantic retrieval, relevance-threshold filtering, grounded prompt construction | `backend/main.py` |
| **Application Layer** | Streamlit chat interface with voice input/output (Sarvam Saaras/Bulbul), document checklist rendering, feedback capture | `frontend/app.py` |
| **Responsible AI Layer** | Confidence labeling, source citations, safe fallback for unmatched queries, guidance-only disclaimers, user feedback capture | Embedded across `backend/main.py` and `frontend/app.py` |

## 5. Data Preparation Explanation

Each service record (`data/raw/*.json`) was manually curated using a combination of:
- Cross-referenced public informational sources (insurance/informational sites, government portal URLs)
- Manually structured mock data for fields not independently verified (fees, exact timelines)

Every record is tagged with `source`, `source_date`, `confidence` (HIGH/MEDIUM/LOW), and `status` (REAL_PUBLIC_SOURCE / SECONDARY_SOURCE / MOCK), per the schema in `docs/metadata_schema.md`. Full source attribution is in `docs/data_sources.md`.

**We do not invent facts.** Any field not confidently sourced is explicitly marked as mock/illustrative rather than presented as verified.

## 6. RAG & Retrieval Approach

1. Each service record is converted into a text chunk combining eligibility, documents, and steps.
2. Chunks are embedded using `all-MiniLM-L6-v2` (sentence-transformers) and stored in ChromaDB.
3. On a user query, the closest matching chunk is retrieved.
4. A **relevance threshold** (based on embedding distance) filters out irrelevant queries — if no service is a close enough match, the system returns a safe fallback rather than guessing.
5. The matched chunk is passed as grounding context to the Sarvam LLM, which is instructed to answer only from the provided context.

## 7. Responsible AI Measures

- **Grounded generation only** — the LLM is instructed to answer strictly from retrieved context, never general knowledge.
- **Relevance/fallback check** — unmatched or off-topic queries (tested with adversarial input like unrelated questions) trigger a safe fallback message directing users to official channels, instead of hallucinating an answer.
- **Confidence labeling** — every response is labeled HIGH/MEDIUM/LOW based on the underlying data's verification status.
- **Source citations** — every answer names the knowledge base record it drew from.
- **Guidance-only disclaimer** — every response includes a caveat that this is not an official approval, legal, or payment system.
- **Feedback capture** — thumbs up/down on every response, logged via `/feedback` endpoint.

## 8. Technology Stack

- **Backend:** FastAPI
- **RAG:** ChromaDB + sentence-transformers
- **LLM:** Sarvam GenAI API
- **Frontend:** Streamlit
- **Voice (Sarvam Indic AI):** Saaras (speech-to-text), Mayura (translation), Bulbul (text-to-speech) — supports Hindi, Odia, and English voice interaction

## 9. Integration / Middleware Placeholder

Actual integration with RTO/transport systems is not implemented. The architecture is designed with future touchpoints in mind:
- Parivahan-style government portals (for live data instead of prepared records)
- Appointment booking systems
- Payment gateways (not currently accessed or simulated)
- Notification services (SMS/email for application status)
- e-Challan payment systems (currently informational only)

These are represented as architectural extension points, not implemented in this prototype.

## 10. Setup & Running Locally

```bash
python -m venv venv
venv\Scripts\Activate.ps1
pip install fastapi uvicorn python-dotenv requests pydantic sentence-transformers chromadb pypdf streamlit pandas

# Build the RAG index
python rag/build_index.py

# Run backend (terminal 1)
python -m uvicorn backend.main:app --reload

# Run frontend (terminal 2)
python -m streamlit run frontend/app.py
```

Requires a `.env` file with:

SARVAM_API_KEY=your_key_here

## 11. Demo Scenarios

1. **Simple service question:** "What documents do I need to renew my license?"
2. **Checklist generation:** ""What documents do I need for e-Challan payment?"
3. **Off-topic / insufficient evidence:** "How to prepare biryani?" → triggers safe fallback, demonstrating no hallucination
4. **Voice interaction:** Ask a question via microphone in Hindi → receive transcribed text, grounded answer, and spoken reply

## 12. Limitations

- Single-state (Odisha) scope for data accuracy within hackathon time constraints
- 4 services covered; not all RTO services are represented
- Data confidence varies by service (see `docs/data_sources.md`) — some fields are illustrative/mock, clearly labeled
- No real-time integration with government systems
- Fee and timeline figures should be independently verified before real-world use

## 13. Future Work

- Expand to additional Odisha services (NOC, permits, fitness certificates)
- Multi-state jurisdiction support (architecture already supports this via the `state` metadata field)
- Real government portal integration
- Expanded evaluation suite with more adversarial test cases