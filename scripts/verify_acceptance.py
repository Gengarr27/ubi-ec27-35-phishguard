"""Verify PhishGuard API acceptance criteria."""

import json
import math
import statistics
import time
from datetime import UTC, datetime
from getpass import getpass
from pathlib import Path

import httpx

BASE_DIR = Path(__file__).resolve().parents[1]

OUTPUT = BASE_DIR / "data" / "evaluation" / "acceptance_metrics.json"

API_URL = "http://127.0.0.1:8000"

FRONTEND_URL = "http://127.0.0.1:4200"


def authenticate(
    client: httpx.Client,
    username: str,
) -> dict[str, str]:
    """Authenticate without exposing credentials."""

    password = getpass(f"Enter password for {username}: ")

    response = client.post(
        "/auth/login",
        data={
            "username": username,
            "password": password,
        },
    )

    response.raise_for_status()

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}",
    }


def verify_performance(
    client: httpx.Client,
    headers: dict[str, str],
) -> dict:
    """Measure ten SOC triage queue requests."""

    measurements = []
    server_timings = []

    for index in range(1, 11):
        started = time.perf_counter()

        response = client.get(
            "/queue",
            params={
                "page": index,
                "page_size": 20,
                "verdict": "phishing",
            },
            headers=headers,
        )

        response.raise_for_status()

        elapsed = round(
            time.perf_counter() - started,
            4,
        )

        payload = response.json()

        if not payload.get("items"):
            raise ValueError("Expected populated queue results.")

        measurements.append(elapsed)

        server_time = response.headers.get("x-response-time-ms")

        if server_time is not None:
            server_timings.append(float(server_time))

        print(f"Request {index:02d}: {elapsed:.4f} seconds")

    ordered = sorted(measurements)

    return {
        "requests": len(measurements),
        "minimum_seconds": min(measurements),
        "maximum_seconds": max(measurements),
        "average_seconds": round(
            statistics.mean(measurements),
            4,
        ),
        "p95_seconds": ordered[math.ceil(len(ordered) * 0.95) - 1],
        "response_times_seconds": measurements,
        "server_response_times_ms": server_timings,
        "all_under_two_seconds": max(measurements) < 2,
        "timing_headers_present": (len(server_timings) == len(measurements)),
    }


def verify_openapi(client: httpx.Client) -> dict:
    """Inspect API documentation availability."""

    documentation = client.get("/docs")
    documentation.raise_for_status()

    response = client.get("/openapi.json")
    response.raise_for_status()

    specification = response.json()

    paths = specification["paths"]

    endpoints = []
    missing_response_schemas = []

    methods = {
        "get",
        "post",
        "put",
        "patch",
        "delete",
    }

    for path, operations in paths.items():
        for method, information in operations.items():
            if method not in methods:
                continue

            name = f"{method.upper()} {path}"

            endpoints.append(name)

            responses = information.get("responses", {})

            documented = any(
                "schema" in media
                for status, definition in responses.items()
                if status.startswith("2")
                for media in definition.get(
                    "content",
                    {},
                ).values()
            )

            if not documented:
                missing_response_schemas.append(name)

    return {
        "swagger_status": documentation.status_code,
        "openapi_status": response.status_code,
        "endpoint_count": len(endpoints),
        "endpoints": sorted(endpoints),
        "missing_response_schemas": (missing_response_schemas),
    }


def verify_permissions(
    client: httpx.Client,
    analyst: dict[str, str],
    lead: dict[str, str],
) -> dict:
    """Verify authentication and role restrictions."""

    unauthenticated_queue = client.get("/queue")

    unauthenticated_actions = client.get("/actions")

    analyst_actions = client.get(
        "/actions",
        headers=analyst,
    )

    lead_actions = client.get(
        "/actions",
        headers=lead,
    )

    results = {
        "unauthenticated_queue": (unauthenticated_queue.status_code),
        "unauthenticated_actions": (unauthenticated_actions.status_code),
        "analyst_actions": analyst_actions.status_code,
        "soc_lead_actions": lead_actions.status_code,
    }

    results["passed"] = (
        results["unauthenticated_queue"] == 401
        and results["unauthenticated_actions"] == 401
        and results["analyst_actions"] == 403
        and results["soc_lead_actions"] == 200
    )

    return results


def main() -> None:
    """Run deployed application acceptance checks."""

    print("=" * 65)
    print("PHISHGUARD FINAL API ACCEPTANCE VERIFICATION")
    print("=" * 65)

    with httpx.Client(
        base_url=API_URL,
        timeout=30,
        trust_env=False,
    ) as client:
        health = client.get("/health")

        health.raise_for_status()

        print("Backend health: PASS")

        frontend = client.get(FRONTEND_URL)

        frontend.raise_for_status()

        print("Frontend availability: PASS")

        proxy = client.get(f"{FRONTEND_URL}/api/health")

        proxy.raise_for_status()

        print("Nginx API proxy: PASS")

        print("\nAuthentication")

        analyst = authenticate(client, "analyst")

        print("Analyst authentication: PASS")

        lead = authenticate(client, "soclead")

        print("SOC lead authentication: PASS")

        print("\nAC-05: Queue response performance")

        performance = verify_performance(
            client,
            analyst,
        )

        print("\nAC-10: Swagger documentation")

        documentation = verify_openapi(client)

        print(
            "Documented endpoints:",
            documentation["endpoint_count"],
        )

        for endpoint in documentation["endpoints"]:
            print(endpoint)

        print("\nAC-11: Role-based permissions")

        permissions = verify_permissions(
            client,
            analyst,
            lead,
        )

        print(json.dumps(permissions, indent=2))

        ai_health = client.get(
            "/ai/health",
            headers=analyst,
        )

        ai_health.raise_for_status()

        ai_ready = ai_health.json().get("status") == "ready"

    metrics = {
        "evaluated_at": datetime.now(UTC).isoformat(),
        "backend_health": health.status_code,
        "frontend_health": frontend.status_code,
        "nginx_proxy": proxy.status_code,
        "ai_ready": ai_ready,
        "performance": performance,
        "documentation": documentation,
        "permissions": permissions,
    }

    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    OUTPUT.write_text(
        json.dumps(metrics, indent=2),
        encoding="utf-8",
    )

    print("\n" + "=" * 65)
    print("FINAL VERIFICATION SUMMARY")
    print("=" * 65)

    print(
        "Average queue latency:",
        performance["average_seconds"],
        "seconds",
    )

    print(
        "Maximum queue latency:",
        performance["maximum_seconds"],
        "seconds",
    )

    print(
        "P95 queue latency:",
        performance["p95_seconds"],
        "seconds",
    )

    print(
        "AC-05:",
        "PASS"
        if performance["all_under_two_seconds"]
        and performance["timing_headers_present"]
        else "REVIEW",
    )

    print(
        "Swagger response schema review:",
        documentation["missing_response_schemas"],
    )

    print(
        "AC-11:",
        "PASS" if permissions["passed"] else "FAIL",
    )

    print(
        "AI availability:",
        "PASS" if ai_ready else "FAIL",
    )

    print("Saved:", OUTPUT)
    print("=" * 65)

    if not all(
        [
            performance["all_under_two_seconds"],
            performance["timing_headers_present"],
            permissions["passed"],
            ai_ready,
        ]
    ):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
