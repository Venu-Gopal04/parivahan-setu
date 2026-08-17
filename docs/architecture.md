# Architecture Details — Parivahan Setu

## Overview

Parivahan Setu follows the mandatory five-layer AI architecture specified in Problem Statement 5. Each layer is independently reviewable and builds on the layer before it.

## Data Flow Diagram (textual)

USER (typed or voice question)
↓
[Application Layer — Streamlit UI]
↓
[Backend API — FastAPI /chat endpoint]
↓
[RAG Layer — Query embedding → ChromaDB similarity search]
↓
Relevance check (distance threshold)
↓
┌─────────────┴─────────────┐
│ │
Match found No match
│ │
↓ ↓
[Intelligence Layer — [Responsible AI Layer —
grounded prompt built safe fallback message,
from matched record] no hallucination]
↓
[Sarvam LLM — generates
answer using ONLY the
provided context]
↓
[Responsible AI Layer —
confidence label, source
citation, guidance-only
caveat attached]
↓
[Application Layer — answer,
document checklist, steps,
spoken reply (if voice) shown
to user; feedback captured]

## Layer-by-Layer Detail

### 1. Data Layer
- **Location:** `data/raw/*.json`
- **Content:** 4 curated Odisha RTO service records (Driving License Renewal, New Vehicle Registration, e-Challan Understanding, Learner's License)
- **Schema:** Each record includes `service_id`, `service_name`, `state`, `applicant_type`, `vehicle_type`, `eligibility`, `documents_required`, `application_steps`, `appointment_preparation`, `estimated_time`, `fee`, `faq`, `source`, `source_url`, `source_date`, `confidence`, `status`, `data_type` — full schema documented in `docs/metadata_schema.md`
- **Governance:** No real license numbers, registration numbers, or personal identity data used. Every fee/timeline is labeled by source status (`REAL_PUBLIC_SOURCE` / `SECONDARY_SOURCE` / `MOCK`) — see `docs/data_sources.md`

### 2. RAG Layer
- **Location:** `rag/build_index.py`, `rag/retrieve.py`
- **Pipeline:** Each JSON record → converted to a descriptive text chunk → embedded via `sentence-transformers` (`all-MiniLM-L6-v2`) → stored in a persistent ChromaDB collection
- **Retrieval:** On query, the question is embedded and compared against stored chunks via semantic similarity; the closest match (with its metadata) is returned along with a distance score

### 3. Intelligence Layer
- **Location:** `backend/main.py`
- **Service matching:** Nearest-neighbor retrieval against the vector store
- **Relevance filtering:** A distance threshold (tuned empirically — see below) determines whether a match is close enough to answer from, or whether the query is out-of-scope
- **Grounded prompt construction:** The matched record's content is inserted into a system-constrained prompt sent to the Sarvam LLM, explicitly instructing it to answer only from the provided context

### 4. Application Layer
- **Location:** `frontend/app.py`
- **Interface:** Streamlit-based chat UI
- **Features:** Text input, voice input (via Sarvam Saaras STT), multilingual support (Hindi/Odia/English), document checklist rendering with checkboxes, step-by-step guidance display, spoken response playback (via Sarvam Bulbul TTS), thumbs up/down feedback buttons

### 5. Responsible AI Layer
- **Fallback behavior:** When no service record is relevant (distance exceeds threshold), the system returns a fixed, honest fallback message directing the user to official channels — never a guessed or hallucinated answer
- **Confidence labeling:** Every answer is labeled HIGH / MEDIUM / LOW based on the underlying record's verification status
- **Source citation:** Every answer names which knowledge base record it was grounded in
- **Guidance-only disclaimer:** Every response includes an explicit caveat that this is not an official approval, legal, or payment system
- **Feedback loop:** User feedback (helpful/not helpful) is captured via a dedicated `/feedback` endpoint for future evaluation

## Tuning Note: Relevance Threshold

The RAG relevance threshold was empirically tuned during testing:
- A genuinely relevant query ("what documents do I need to renew my license") returned a distance of ~1.13
- The threshold was set to 1.5 to reliably accept relevant matches while still rejecting clearly off-topic queries (tested with an out-of-domain question, which correctly triggered the fallback)

## Future Integration Points (Not Implemented)

The architecture is designed to accommodate future connections to:
- Parivahan-style government portals (replacing prepared/mock data with live data)
- Appointment booking systems
- Payment gateways
- SMS/notification services
- e-Challan payment processing

These are represented as extension points only; no live integration exists in this prototype.