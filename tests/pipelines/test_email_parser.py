import pytest

from pipelines.silver.email_parser import parse_email

# Synthetic attachment hashes
HASH_A = "a" * 64
HASH_B = "b" * 64


# AC-01: Thirty independent extraction fixtures
TEST_CASES = [
    # 1
    (
        {"from": "user@office.example"},
        {"sender_domain": "office.example"},
    ),
    # 2
    (
        {"from": "user@OFFICE.EXAMPLE"},
        {"sender_domain": "office.example"},
    ),
    # 3
    (
        {"from": "Employee <user@company.test>"},
        {"sender_domain": "company.test"},
    ),
    # 4
    (
        {"from": "admin@mail.office.example"},
        {"sender_domain": "mail.office.example"},
    ),
    # 5
    (
        {"from": ""},
        {"sender_domain": None},
    ),
    # 6
    (
        {"from": "invalid-address"},
        {"sender_domain": None},
    ),
    # 7
    (
        {"reply_to": "support@help.test"},
        {"reply_to_domain": "help.test"},
    ),
    # 8
    (
        {"reply_to": "admin@SUPPORT.TEST"},
        {"reply_to_domain": "support.test"},
    ),
    # 9
    (
        {
            "from": "user@office.example",
            "reply_to": "admin@portal.test",
        },
        {"domain_mismatch": True},
    ),
    # 10
    (
        {
            "from": "user@office.example",
            "reply_to": "admin@office.example",
        },
        {"domain_mismatch": False},
    ),
    # 11
    (
        {"body": "Visit https://portal.test/page"},
        {"urls": ["https://portal.test/page"]},
    ),
    # 12
    (
        {"body": "No links in this email"},
        {"url_count": 0},
    ),
    # 13
    (
        {"urls": ["https://office.example"]},
        {"has_url": True},
    ),
    # 14
    (
        {
            "urls": [
                "https://portal.test",
                "https://portal.test",
            ]
        },
        {"url_count": 1},
    ),
    # 15
    (
        {
            "urls": [
                "https://alpha.test",
                "https://beta.test",
            ]
        },
        {"url_count": 2},
    ),
    # 16
    (
        {"urls": ["https://PORTAL.TEST/page"]},
        {"url_domains": ["portal.test"]},
    ),
    # 17
    (
        {"urls": ["https://mail.office.example/page"]},
        {"url_domains": ["mail.office.example"]},
    ),
    # 18
    (
        {"urls": ["invalid-url"]},
        {"url_count": 0},
    ),
    # 19
    (
        {
            "body": "Visit https://portal.test/page",
            "urls": ["https://portal.test/page"],
        },
        {"url_count": 1},
    ),
    # 20
    (
        {"body": "See https://office.example/page."},
        {"urls": ["https://office.example/page"]},
    ),
    # 21
    (
        {"attachments": []},
        {"has_attachment": False},
    ),
    # 22
    (
        {"attachments": [{"sha256": HASH_A}]},
        {"attachment_hashes": [HASH_A]},
    ),
    # 23
    (
        {"attachments": [{"sha256": HASH_A.upper()}]},
        {"attachment_hashes": [HASH_A]},
    ),
    # 24
    (
        {"attachments": [{"sha256": "invalid"}]},
        {"attachment_hashes": []},
    ),
    # 25
    (
        {
            "attachments": [
                {"sha256": HASH_A},
                {"sha256": HASH_B},
            ]
        },
        {"attachment_count": 2},
    ),
    # 26
    (
        {
            "attachments": [
                {"sha256": HASH_A},
                {"sha256": HASH_A},
            ]
        },
        {"attachment_hashes": [HASH_A]},
    ),
    # 27
    (
        {"received_headers": ["from portal.test by mail.example"]},
        {"received_hosts": ["portal.test"]},
    ),
    # 28
    (
        {"received_headers": ["from OFFICE.EXAMPLE by mail.example"]},
        {"received_hosts": ["office.example"]},
    ),
    # 29
    (
        {
            "received_headers": [
                "from alpha.test by mail.example",
                "from beta.test by mail.example",
            ]
        },
        {"received_hosts": ["alpha.test", "beta.test"]},
    ),
    # 30
    (
        {},
        {
            "url_count": 0,
            "attachment_count": 0,
            "has_url": False,
            "has_attachment": False,
            "domain_mismatch": False,
        },
    ),
]


@pytest.mark.parametrize(
    "input_email, expected",
    TEST_CASES,
    ids=[f"AC01-fixture-{number:02d}" for number in range(1, 31)],
)
def test_indicator_extraction(input_email, expected):

    email = {
        "message_id": "<fixture@mail.example>",
        **input_email,
    }

    result = parse_email(email)

    for field, expected_value in expected.items():
        assert result[field] == expected_value
