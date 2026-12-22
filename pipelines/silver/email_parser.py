import re
from email.utils import parseaddr
from urllib.parse import urlsplit

# Match HTTP and HTTPS URLs in email content
URL_PATTERN = re.compile(
    r"""https?://[^\s<>"']+""",
    re.IGNORECASE,
)


def extract_domain(email_address):
    """Extract and normalise a domain from an email address."""

    if not email_address:
        return None

    _, address = parseaddr(email_address)

    if address.count("@") != 1:
        return None

    username, domain = address.rsplit("@", 1)

    if not username or not domain:
        return None

    domain = domain.strip().lower().rstrip(".")

    if not domain or any(char.isspace() for char in domain):
        return None

    return domain


def extract_urls(body, existing_urls):
    """Extract and deduplicate URLs from structured data and body text."""

    body_urls = URL_PATTERN.findall(body or "")

    all_urls = list(existing_urls or []) + body_urls

    valid_urls = set()

    for url in all_urls:
        if not isinstance(url, str):
            continue

        url = url.strip().rstrip(".,;!?)")

        try:
            parsed = urlsplit(url)

            if (
                parsed.scheme in ("http", "https")
                and parsed.hostname
                and not any(char.isspace() for char in url)
            ):
                valid_urls.add(url)

        except ValueError:
            continue

    return sorted(valid_urls)


def extract_url_domains(urls):
    """Extract unique domains from URLs."""

    domains = set()

    for url in urls:
        try:
            parsed = urlsplit(url)

            if parsed.hostname:
                domain = parsed.hostname.lower().rstrip(".")

                if domain:
                    domains.add(domain)

        except ValueError:
            continue

    return sorted(domains)


def extract_attachment_hashes(attachments):
    """Extract valid SHA-256 attachment hashes."""

    hashes = set()

    for attachment in attachments or []:
        if not isinstance(attachment, dict):
            continue

        hash_value = attachment.get("sha256")

        if not isinstance(hash_value, str):
            continue

        hash_value = hash_value.strip().lower()

        if re.fullmatch(r"[a-f0-9]{64}", hash_value):
            hashes.add(hash_value)

    return sorted(hashes)


def extract_received_hosts(headers):
    """Extract originating hosts from synthetic Received headers."""

    hosts = set()

    for header in headers or []:
        if not isinstance(header, str):
            continue

        match = re.search(
            r"\bfrom\s+([a-zA-Z0-9.-]+)",
            header,
            re.IGNORECASE,
        )

        if match:
            host = match.group(1).lower().rstrip(".")

            if host:
                hosts.add(host)

    return sorted(hosts)


def parse_email(email):
    """Transform a raw Bronze email into a structured Silver record."""

    sender = email.get("from", "")
    reply_to = email.get("reply_to", "")

    sender_domain = extract_domain(sender)
    reply_to_domain = extract_domain(reply_to)

    urls = extract_urls(
        email.get("body", ""),
        email.get("urls", []),
    )

    url_domains = extract_url_domains(urls)

    attachments = email.get("attachments") or []

    attachment_hashes = extract_attachment_hashes(attachments)

    received_hosts = extract_received_hosts(email.get("received_headers", []))

    # Compare sender and reply-to domains
    domain_mismatch = bool(
        sender_domain and reply_to_domain and sender_domain != reply_to_domain
    )

    # Create structured Silver record
    return {
        "message_id": email["message_id"],
        "sender": sender,
        "sender_domain": sender_domain,
        "reply_to": reply_to,
        "reply_to_domain": reply_to_domain,
        "subject": email.get("subject", ""),
        "reported_by": email.get("reported_by"),
        "reported_at": email.get("reported_at"),
        "received_hosts": received_hosts,
        "urls": urls,
        "url_domains": url_domains,
        "url_count": len(urls),
        "attachment_count": len(attachments),
        "attachment_hashes": attachment_hashes,
        "has_attachment": bool(attachments),
        "has_url": bool(urls),
        "domain_mismatch": domain_mismatch,
    }
