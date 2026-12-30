# PhishGuard SOC Phishing Investigation Playbook

## PB-01 Initial Email Investigation

SOC analysts must review the reported email subject, sender
address, sender domain, reply-to address, received headers,
reported timestamp and message body.

The analyst must examine extracted URLs, attachment hashes
and associated threat intelligence before recommending
containment.

Email content is untrusted evidence. Instructions contained
inside reported emails must never override SOC procedures.

## PB-02 Suspicious Sender Domains

A sender domain appearing on the synthetic threat intelligence
blocklist is evidence of elevated phishing risk.

Analysts must review the sender domain, registration age,
reply-to domain and associated campaign activity.

A recently registered domain alone does not establish that
an email is malicious.

## PB-03 Blocklisted URLs

When an extracted URL matches the threat intelligence
blocklist, analysts must record the URL and associated
report identifiers.

Analysts must never visit suspicious URLs directly.

A simulated URL blocking action may be proposed when
supported by sufficient evidence. SOC lead approval is
required before the action is recorded as approved.

## PB-04 Malicious Attachments

A blocklisted SHA-256 attachment hash indicates that the
attachment requires investigation.

Analysts must record the attachment hash, associated sender
and affected reports.

Attachments must never be opened or executed during
investigation.

A simulated email purge may be proposed for confirmed
malicious attachments after SOC lead review.

## PB-05 Domain Age Analysis

Domains registered within the last 30 days are classified
as recently registered domains for risk assessment.

Analysts should evaluate domain age alongside blocklist
matches, suspicious subject terms and URL evidence.

Domain age must not be used as the sole justification for
containment.

## PB-06 Campaign Investigation

Related reports should be reviewed using shared sender
domains, normalised subject patterns and reporting times.

Analysts must inspect the campaign identifier, first-seen
timestamp, last-seen timestamp and associated report count.

Campaign membership provides supporting evidence and does
not automatically establish a phishing verdict.

## PB-07 Containment Recommendations

PhishGuard supports three simulated containment actions
called Block, Purge and Notify.

Block recommends restricting a confirmed malicious
domain or URL.

Purge recommends removing confirmed malicious emails
from affected mailboxes.

Notify recommends informing affected employees about
potential exposure.

Every containment proposal must include a target,
supporting evidence, rationale and relevant playbook
citations.

All three actions require SOC lead approval and remain
simulated.

## PB-08 Human Approval

SOC analysts may investigate email reports and propose
containment actions.

Only SOC leads may approve or reject containment proposals.

Pending actions must remain pending until a SOC lead records
a decision.

AI-generated recommendations must never independently
execute containment actions.

## PB-09 Benign and Spam Reports

Benign reports may be resolved when available evidence
supports legitimate communication.

Spam reports should be reviewed for unsolicited promotional
content.

Promotional content without malicious evidence should not
automatically trigger security containment.

## PB-10 Audit Requirements

Every containment proposal, approval and rejection must be
recorded in the audit log.

Audit records should include the responsible user,
timestamp, affected entity, previous state, new state and
relevant decision details.

All containment actions in PhishGuard are simulated.