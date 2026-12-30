"""Build simulated proposals from verified evidence."""


def recommend(evidence: dict) -> list[dict]:
    """Generate evidence-supported containment proposals."""

    report = evidence["get_report"]

    indicator = report["indicator"]

    intel = evidence.get("lookup_indicator") or {}

    if (
        report["verdict"] != "phishing"
        or not indicator
        or not indicator["is_blocklisted"]
        or not intel.get("is_blocklisted")
        or intel.get("value") != indicator["value"]
        or intel.get("type") != indicator["type"]
    ):
        return []

    citations = {item["chunk_id"]: item for item in evidence["search_playbook"]}

    if not {"PB-07", "PB-08"}.issubset(citations):
        raise ValueError("Missing containment or approval policy")

    kind = indicator["type"]

    if kind == "sha256":
        action = "purge"
        target = report["message_id"]

    elif kind in {"domain", "url"}:
        action = "block"
        target = indicator["value"]

    else:
        raise ValueError("Unknown indicator type")

    sources = [
        citations["PB-07"],
        citations["PB-08"],
    ]

    proposals = [
        {
            "action_type": action,
            "target": target,
            "rationale": (
                f"Phishing verdict and confirmed blocklisted "
                f"{kind}. SOC lead review required."
            ),
            "citations": sources,
        }
    ]

    active_campaign = any(
        campaign["report_count"] > 1
        and campaign["status"]
        in {
            "open",
            "investigating",
        }
        for campaign in evidence["find_campaign"]
    )

    if report["reported_by"] and active_campaign and "CT-06" in citations:
        proposals.append(
            {
                "action_type": "notify",
                "target": report["reported_by"],
                "rationale": (
                    "Confirmed indicator in an active "
                    "multi-report campaign. Review a "
                    "simulated warning to the reporter."
                ),
                "citations": [
                    *sources,
                    citations["CT-06"],
                ],
            }
        )

    return proposals
