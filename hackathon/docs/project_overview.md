# Project Overview — Parivahan Setu

**Problem Statement 5 — Transport and RTO Services AI**
**Team:** [Your Team Name]
**Hackathon:** GenAI Hackathon (Litmus Internship)
**Date:** 8 August 2026

---

## What We Built

Parivahan Setu is a guidance-only AI assistant that helps citizens in Odisha understand transport and RTO service requirements — what documents they need, what steps to follow, and what to expect — without pretending to be an official government system.

## The Problem

Citizens seeking guidance on services like driving license renewal, vehicle registration, and e-challan understanding face fragmented, hard-to-navigate information scattered across portals, forums, and word-of-mouth. This leads to incomplete applications, repeated RTO visits, and unnecessary dependency on intermediaries.

## Our Solution

A five-layer AI system that:
1. Takes a citizen's question (typed or spoken, in English, Hindi, or Odia)
2. Retrieves the most relevant service information from a curated, sourced knowledge base
3. Generates a grounded, LLM-powered answer using only verified/labeled data — never inventing facts
4. Presents a clear document checklist and next steps
5. Safely declines to answer when no relevant information exists, rather than guessing

## Scope

**4 services covered (Odisha):**
- Driving License Renewal
- New Vehicle Registration
- e-Challan Understanding
- Learner's License

## What Makes This Responsible AI

- Every answer is grounded in retrieved, labeled data — not the model's general knowledge
- Confidence levels (HIGH/MEDIUM/LOW) shown transparently based on data verification status
- Off-topic or unsupported questions trigger a safe fallback, not a hallucinated guess (demonstrated and tested)
- Every response carries a clear "guidance-only, not an official system" disclaimer
- User feedback captured for continuous improvement

## Key Technical Highlights

- **RAG pipeline:** ChromaDB + sentence-transformers for semantic retrieval
- **Grounded generation:** Sarvam LLM constrained to answer only from retrieved context
- **Multilingual/voice:** Sarvam Saaras (speech-to-text) and Bulbul (text-to-speech) enable Hindi/Odia voice interaction — demonstrated working end-to-end
- **Tuned relevance filtering:** Empirically validated threshold correctly distinguishes relevant RTO queries from off-topic questions

## Demonstrated Capabilities

| Capability | Status |
|---|---|
| Service Q&A | ✅ Working |
| Document checklist generation | ✅ Working |
| Voice input/output (Hindi/Odia) | ✅ Working |
| Safe fallback (no hallucination) | ✅ Tested & confirmed |
| Source citation | ✅ Working |
| Confidence labeling | ✅ Working |
| User feedback capture | ✅ Working |

## Limitations (Stated Honestly)

- Single-state (Odisha) scope, by design, for data accuracy within time constraints
- 4 of many possible RTO services covered
- Some data fields are mock/illustrative and clearly labeled as such (not verified against live government sources)
- No real integration with government payment/appointment systems

## What's Next

- Expand to more Odisha RTO services
- Extend to additional states (architecture already supports this via jurisdiction metadata)
- Real-time government portal integration