# PhishGuard SOC Escalation Matrix

## ES-01 Critical Severity

Critical incidents require immediate analyst review and
escalation to the SOC lead.

Examples include multiple blocklisted indicators or a
confirmed malicious attachment affecting several reports.

The target initial review time is 15 minutes.

Containment proposals require SOC lead approval.

## ES-02 High Severity

High severity reports require priority investigation.

Analysts must review threat intelligence, attachment
evidence, suspicious URLs and related campaigns.

The target initial review time is 30 minutes.

Escalate to the SOC lead when malicious activity is
supported by the available evidence.

## ES-03 Medium Severity

Medium severity reports require additional investigation
and contextual evidence.

The target initial review time is four hours.

Analysts should review domain age, sender inconsistencies
and related email reports before proposing containment.

## ES-04 Low Severity

Low severity reports may follow the standard investigation
queue.

The target initial review time is one business day.

Analysts may resolve legitimate communication or classify
unsolicited promotional messages appropriately.

## ES-05 SOC Analyst Responsibilities

SOC analysts review suspicious reports, investigate threat
indicators, inspect campaign associations and prepare
containment recommendations.

Analysts are not authorised to approve or reject containment
proposals.

## ES-06 SOC Lead Responsibilities

SOC leads review proposed containment actions and supporting
evidence.

A SOC lead may approve or reject a pending proposal.

The decision must be recorded with the reviewer identity,
review timestamp and applicable review comments.

## ES-07 Insufficient Evidence

When available evidence is insufficient, the analyst should
request additional investigation.

The AI assistant must acknowledge missing information and
avoid inventing threat intelligence or unsupported
recommendations.

Unsupported questions must receive an explicit statement
that the available knowledge base does not contain
sufficient information.

## ES-08 Multiple Affected Employees

When several employees report related suspicious messages,
analysts must investigate possible campaign activity.

The campaign scope, affected report count and shared
indicators should be presented to the SOC lead.

Employee notifications may be proposed when exposure is
supported by evidence.