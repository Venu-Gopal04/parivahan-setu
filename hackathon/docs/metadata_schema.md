# Metadata Schema

| Field | Type | Example | Notes |
|---|---|---|---|
| service_id | string | LL_ODISHA_01 | Unique key |
| service_name | string | Learner's License | |
| state | string | Odisha | Fixed for MVP |
| applicant_type | string | Individual | Individual / Transport operator |
| vehicle_type | string or null | null | Not applicable to LL; relevant for Registration |
| service_description | text | short paragraph | |
| eligibility | text or null | age/criteria if any | e-Challan won't have this |
| documents_required | list[string] | ["Age proof", "Address proof"] | |
| application_steps | list[string] | 7-stage flow | |
| appointment_required | boolean | true | LL/DL need RTO visit |
| appointment_preparation | text or null | Road Safety tutorial note | |
| estimated_time | text or null | only if source states it | Never invent |
| fee | text or null | only if source states it | Never invent |
| faq | list[object] or null | Q&A pairs | Main content for e-Challan |
| grievance_pointer | text or null | | |
| source | string | Sarathi Parivahan (Odisha) | |
| source_url | string | from data_sources.md | |
| source_date | date | 2026-08-08 | |
| confidence | enum | HIGH / MEDIUM / LOW | |
| status | enum | REAL_PUBLIC_SOURCE | Matches data_sources.md |
| data_type | enum | PROCEDURAL / FAQ | Distinguishes LL/DL/Registration from e-Challan |