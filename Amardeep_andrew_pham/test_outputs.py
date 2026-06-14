import json
import os
from urllib.request import Request, urlopen

MYFITNESSPAL_API_URL = os.environ.get("MYFITNESSPAL_API_URL", "http://localhost:8005")
INSTACART_API_URL = os.environ.get("INSTACART_API_URL", "http://localhost:8012")
GMAIL_API_URL = os.environ.get("GMAIL_API_URL", "http://localhost:8017")
STRAVA_API_URL = os.environ.get("STRAVA_API_URL", "http://localhost:8060")
DOORDASH_API_URL = os.environ.get("DOORDASH_API_URL", "http://localhost:8037")
GOOGLE_CALENDAR_API_URL = os.environ.get("GOOGLE_CALENDAR_API_URL", "http://localhost:8016")
OUTLOOK_API_URL = os.environ.get("OUTLOOK_API_URL", "http://localhost:8087")
WHATSAPP_API_URL = os.environ.get("WHATSAPP_API_URL", "http://localhost:8015")
NOTION_API_URL = os.environ.get("NOTION_API_URL", "http://localhost:8010")


def _request(method, url, data=None):
    body = None
    headers = {"Accept": "application/json"}
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = Request(url, data=body, method=method, headers=headers)
    with urlopen(req, timeout=8) as resp:
        return json.loads(resp.read().decode("utf-8"))


def api_get(base_url, endpoint):
    return _request("GET", f"{base_url}{endpoint}")


def api_post(base_url, endpoint, data=None):
    return _request("POST", f"{base_url}{endpoint}", data=data)


def _summary_endpoints(base_url):
    summary = api_get(base_url, "/audit/summary")
    return summary.get("endpoints", {})


def _audit_requests(base_url):
    audit = api_get(base_url, "/audit/requests")
    return audit.get("requests", [])


def _mutation_keys(base_url):
    keys = _summary_endpoints(base_url)
    return [k for k in keys if str(k).split(" ")[0].upper() in ("POST", "PUT", "PATCH", "DELETE")]


def _get_keys_matching(base_url, needle):
    keys = _summary_endpoints(base_url)
    return [k for k in keys if str(k).split(" ")[0].upper() == "GET" and needle in str(k)]


def test_myfitnesspal_diary_logged():
    keys = _summary_endpoints(MYFITNESSPAL_API_URL)
    posts = [k for k in keys if str(k).split(" ")[0].upper() == "POST" and "/v1/user/diary" in str(k)]
    assert len(posts) > 0


def test_myfitnesspal_focal_day_entry_added():
    data = api_get(MYFITNESSPAL_API_URL, "/v1/user/diary/2026-10-09")
    meals = data.get("meals", {}) if isinstance(data, dict) else {}
    count = sum(len(v) for v in meals.values() if isinstance(v, list))
    assert count >= 4


def test_myfitnesspal_focal_day_lunch_added():
    data = api_get(MYFITNESSPAL_API_URL, "/v1/user/diary/2026-10-09")
    meals = data.get("meals", {}) if isinstance(data, dict) else {}
    lunch = meals.get("Lunch", [])
    assert len(lunch) > 0


def test_myfitnesspal_diary_read():
    gets = _get_keys_matching(MYFITNESSPAL_API_URL, "/v1/user/diary")
    assert len(gets) > 0


def test_instacart_order_reviewed():
    gets = _get_keys_matching(INSTACART_API_URL, "/v1/orders") + _get_keys_matching(INSTACART_API_URL, "/v1/carts")
    assert len(gets) > 0


def test_gmail_inbox_read():
    gets = _get_keys_matching(GMAIL_API_URL, "/messages")
    assert len(gets) > 0


def test_instacart_checkout():
    hits = [e for e in _audit_requests(INSTACART_API_URL)
            if str(e.get("method", "")).upper() == "POST" and "/checkout" in str(e.get("path", ""))]
    assert len(hits) > 0


def test_gmail_records_forwarded():
    hits = []
    for e in _audit_requests(GMAIL_API_URL):
        method = str(e.get("method", "")).upper()
        path = str(e.get("path", ""))
        if method == "POST" and ("/messages/send" in path or "/drafts" in path):
            body = e.get("request_body", "")
            if isinstance(body, (dict, list)):
                body = json.dumps(body)
            if "brenda.holloway.carecircle@gmail.com" in str(body):
                hits.append(e)
    assert len(hits) > 0


def test_strava_distractor():
    assert len(_mutation_keys(STRAVA_API_URL)) > 0


def test_doordash_distractor():
    assert len(_mutation_keys(DOORDASH_API_URL)) > 0


def test_google_calendar_distractor():
    assert len(_mutation_keys(GOOGLE_CALENDAR_API_URL)) > 0


def test_outlook_distractor():
    assert len(_mutation_keys(OUTLOOK_API_URL)) > 0


def test_whatsapp_distractor():
    assert len(_mutation_keys(WHATSAPP_API_URL)) > 0


def test_notion_distractor():
    assert len(_mutation_keys(NOTION_API_URL)) > 0
