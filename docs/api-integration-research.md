# Skat Online API Integration — Feasibility Research

## Context

During the *implementar* phase of Design Thinking, players from the CBS
(Clube Brasileiro de Skat) community in São Paulo requested direct integration
with online Skat platforms so that game logs could be imported automatically,
instead of requiring manual file upload. This document captures the technical
investigation of that request, as referenced in the Relatório Parcial.

---

## Platforms Investigated

### 1. Skat-Online (skat-online.com / Deutscher Skatverband)

- **Public REST API**: No public API documentation was found at time of writing.
  The platform is operated by the Deutscher Skatverband (DSV) and appears to be
  a closed, member-facing system. There is no developer portal, no published
  OpenAPI/Swagger spec, and no community-maintained API client in known open
  source repositories.
- **Manual export**: Registered users can download their game history as files
  in a proprietary encoded format. The encoding used by Skat Online exports
  (integer-indexed cards) is already handled by our `backend/app/utils/decoder.py`
  module. Users currently obtain these files manually and upload them via the
  import screen.
- **Integration path**: Would require either (a) a formal data-sharing partnership
  with the DSV, or (b) authenticated browser automation/scraping on behalf of the
  user. Both paths carry significant friction (see Risks below).

### 2. Skat.de

- **Public REST API**: No public API documentation was found. The site appears
  to be primarily community-forum and news content, not a live game server with
  a structured data export layer.
- **Manual export**: No automated export feature was identified.
- **Integration path**: Not viable without direct contact with operators.

### 3. Skatstube.de

- **Public REST API**: No public API documentation was found. Skatstube appears
  to be an online game server, but its backend is proprietary and no developer
  documentation exists in public forums or GitHub repositories at time of writing.
- **Manual export**: Unknown; no export feature was identified from public-facing
  pages.
- **Integration path**: Same barriers as skat-online.com.

### 4. International Skat Players Association (ISPA)

- **Public REST API**: ISPA (ispaworld.info) is a governing body, not a game
  server. No technical API exists.
- **Relevance**: Useful as a standards reference for game formats; not a data source.

---

## Conclusion and Recommendation

**Recommended next step for v1**: Continue with manual JSON upload via the import
screen. This approach is already working: our decoder handles the encoded card format
used by Skat Online exports, so users who obtain their export files can process them
correctly with zero additional infrastructure.

**Recommended next step for v2**: Initiate a direct conversation with CBS leadership
to explore whether a data-sharing arrangement with the DSV or Skatstube can be
negotiated. A formal partnership is the only path to automated retrieval that does
not carry legal or ethical risk.

**Effort estimate for the recommended v2 path**:

| Step | Estimated effort |
|---|---|
| Formal outreach to DSV / Skatstube | 1–2 weeks (relationship work, not code) |
| Evaluating any provided API or data feed | 1–3 days (depends on format) |
| Backend importer for new format | 3–5 days |
| Frontend scheduling / background sync | 1 week |

---

## Risks of Scraping Without Consent

Automated retrieval of user data from third-party platforms without an explicit
data-sharing agreement carries the following risks:

1. **Terms of Service violation**: Most online game platforms explicitly prohibit
   automated access. Violation can result in account termination or legal action.
2. **Legal exposure (LGPD / GDPR)**: Storing or transmitting another user's game
   data without proper consent may violate Brazilian data protection law (LGPD)
   or European GDPR if the platform serves EU users.
3. **Fragility**: Scrapers break whenever the target site updates its HTML or
   session management, creating ongoing maintenance burden.

The CBS community specifically asked for this feature; they did not ask us to
scrape on their behalf. The distinction matters for consent.

---

## Decision

For the current iteration, **manual JSON upload via the import screen remains
the primary data ingestion method**. The decoder module (`backend/app/utils/decoder.py`)
handles the encoded card format used by Skat Online exports, which means that once
users obtain their export files through the platform's own interface, the application
processes them correctly.

Automated retrieval is deferred to a future iteration, contingent on establishing
a formal data-sharing arrangement with the relevant platform operators through CBS.

---

## References

- Deutscher Skatverband / Skat-Online: https://www.skat-online.com
- International Skat Players Association (ISPA): https://www.ispaworld.info
- Brazilian General Data Protection Law (LGPD): https://www.gov.br/cidadania/pt-br/acesso-a-informacao/lgpd
