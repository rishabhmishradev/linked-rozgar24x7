"""Helpers for fetching LinkedIn profile data through Apify."""

from __future__ import annotations

from dataclasses import dataclass
import importlib
import json
import os
import ssl
from typing import Any
from urllib.error import HTTPError
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse
from urllib.request import Request, urlopen


from dotenv import load_dotenv

load_dotenv()

_DEFAULT_APIFY_RUNS_URL = (
    "https://api.apify.com/v2/acts/harvestapi~linkedin-profile-scraper/runs"
)
_DEFAULT_TIMEOUT_SECONDS = 90
_DEFAULT_PROFILE_SCRAPER_MODE = "Profile details no email ($4 per 1k)"


@dataclass(frozen=True)
class LinkedinProfileFetchResult:
    requested_url: str
    normalized_url: str
    profile_data: dict[str, Any]


def _build_ssl_context() -> ssl.SSLContext:
    disable_ssl_verify = os.getenv("APIFY_DISABLE_SSL_VERIFY", "").strip().lower() in {"1", "true", "yes"}
    if disable_ssl_verify:
        return ssl._create_unverified_context()

    try:
        certifi = importlib.import_module("certifi")
        certifi_where = getattr(certifi, "where", None)
        if callable(certifi_where):
            return ssl.create_default_context(cafile=certifi_where())
    except Exception:
        pass

    return ssl.create_default_context()


def normalize_linkedin_profile_url(value: str) -> str:
    cleaned = str(value or "").strip()
    if not cleaned:
        raise ValueError("LinkedIn profile URL is required")

    if "://" not in cleaned:
        cleaned = f"https://{cleaned.lstrip('/')}"

    parsed = urlparse(cleaned)
    host = parsed.netloc.lower().removeprefix("www.")
    if host != "linkedin.com":
        raise ValueError("Only linkedin.com profile URLs are supported")

    path_parts = [part for part in parsed.path.split("/") if part]
    if len(path_parts) < 2 or path_parts[0].lower() != "in":
        raise ValueError("LinkedIn public profile URLs must use the /in/ path")

    public_identifier = path_parts[1].strip()
    if not public_identifier:
        raise ValueError("LinkedIn public identifier is missing from the URL")

    normalized_path = f"/in/{public_identifier}"
    return urlunparse(("https", "www.linkedin.com", normalized_path, "", "", ""))


def build_sync_dataset_items_url(runs_url: str) -> str:
    parsed = urlparse(str(runs_url or "").strip())
    if not parsed.scheme or not parsed.netloc or not parsed.path:
        raise ValueError("Invalid Apify runs URL")

    path = parsed.path.rstrip("/")
    if not path.endswith("/runs"):
        raise ValueError("Apify runs URL must end with /runs")

    query_params = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query_params.setdefault("format", "json")
    query_params.setdefault("clean", "true")
    query = urlencode(query_params)
    sync_path = f"{path[:-5]}/run-sync-get-dataset-items"
    return urlunparse((parsed.scheme, parsed.netloc, sync_path, "", query, ""))


def build_runs_url(runs_url: str) -> str:
    parsed = urlparse(str(runs_url or "").strip())
    if not parsed.scheme or not parsed.netloc or not parsed.path:
        raise ValueError("Invalid Apify runs URL")

    path = parsed.path.rstrip("/")
    if not path.endswith("/runs"):
        raise ValueError("Apify runs URL must end with /runs")

    query_params = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query_params["waitForFinish"] = "60"
    query = urlencode(query_params)
    return urlunparse((parsed.scheme, parsed.netloc, path, "", query, ""))


def build_dataset_items_url(runs_url: str, dataset_id: str) -> str:
    parsed = urlparse(str(runs_url or "").strip())
    if not parsed.scheme or not parsed.netloc:
        raise ValueError("Invalid Apify runs URL")

    query_params = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query_params.setdefault("format", "json")
    query_params.setdefault("clean", "true")
    query = urlencode(query_params)
    dataset_path = f"/v2/datasets/{dataset_id}/items"
    return urlunparse((parsed.scheme, parsed.netloc, dataset_path, "", query, ""))


def _http_json_request(url: str, *, method: str, payload: dict[str, Any] | None, timeout: int) -> Any:
    ssl_context = _build_ssl_context()
    request = Request(
        url,
        data=json.dumps(payload).encode("utf-8") if payload is not None else None,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method=method,
    )
    try:
        with urlopen(request, timeout=timeout, context=ssl_context) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        response_text = ""
        try:
            response_text = exc.read().decode("utf-8", errors="replace").strip()
        except Exception:
            response_text = ""
        if response_text:
            raise ValueError(f"Apify request failed with HTTP {exc.code}: {response_text}") from exc
        raise ValueError(f"Apify request failed with HTTP {exc.code}") from exc


def normalize_linkedin_profile_payload(raw_profile: dict[str, Any]) -> dict[str, Any]:
    location = raw_profile.get("location") if isinstance(raw_profile.get("location"), dict) else {}
    location_parsed = location.get("parsed") if isinstance(location.get("parsed"), dict) else {}

    current_positions: list[dict[str, str]] = []
    raw_current_position = raw_profile.get("currentPosition")
    if isinstance(raw_current_position, list):
        for item in raw_current_position[:3]:
            if not isinstance(item, dict):
                continue
            current_positions.append(
                {
                    "company_name": str(item.get("companyName") or "").strip(),
                    "company_linkedin_url": str(item.get("companyLinkedinUrl") or "").strip(),
                }
            )

    experience: list[dict[str, str]] = []
    raw_experience = raw_profile.get("experience")
    if isinstance(raw_experience, list):
        for item in raw_experience[:5]:
            if not isinstance(item, dict):
                continue
            experience.append(
                {
                    "position": str(item.get("position") or "").strip(),
                    "company_name": str(item.get("companyName") or "").strip(),
                    "employment_type": str(item.get("employmentType") or "").strip(),
                    "workplace_type": str(item.get("workplaceType") or "").strip(),
                    "location": str(item.get("location") or "").strip(),
                    "duration": str(item.get("duration") or "").strip(),
                }
            )

    education: list[dict[str, str]] = []
    raw_education = raw_profile.get("education")
    if isinstance(raw_education, list):
        for item in raw_education[:3]:
            if not isinstance(item, dict):
                continue
            education.append(
                {
                    "school_name": str(item.get("schoolName") or item.get("title") or "").strip(),
                    "degree": str(item.get("degreeName") or "").strip(),
                    "field_of_study": str(item.get("fieldOfStudy") or "").strip(),
                }
            )

    return {
        "source": "apify",
        "id": str(raw_profile.get("id") or "").strip(),
        "public_identifier": str(raw_profile.get("publicIdentifier") or "").strip(),
        "linkedin_url": str(raw_profile.get("linkedinUrl") or "").strip(),
        "first_name": str(raw_profile.get("firstName") or "").strip(),
        "last_name": str(raw_profile.get("lastName") or "").strip(),
        "full_name": " ".join(
            part
            for part in (
                str(raw_profile.get("firstName") or "").strip(),
                str(raw_profile.get("lastName") or "").strip(),
            )
            if part
        ).strip(),
        "headline": str(raw_profile.get("headline") or raw_profile.get("position") or "").strip(),
        "about": str(raw_profile.get("about") or "").strip(),
        "top_skills": str(raw_profile.get("topSkills") or "").strip(),
        "open_to_work": bool(raw_profile.get("openToWork")),
        "hiring": bool(raw_profile.get("hiring")),
        "verified": bool(raw_profile.get("verified")),
        "premium": bool(raw_profile.get("premium")),
        "influencer": bool(raw_profile.get("influencer")),
        "photo_url": str(raw_profile.get("photo") or "").strip(),
        "connections_count": int(raw_profile.get("connectionsCount") or 0),
        "follower_count": int(raw_profile.get("followerCount") or 0),
        "location": {
            "display_text": str(location.get("linkedinText") or "").strip(),
            "country_code": str(location.get("countryCode") or "").strip(),
            "country": str(location_parsed.get("country") or "").strip(),
            "state": str(location_parsed.get("state") or "").strip(),
            "city": str(location_parsed.get("city") or "").strip(),
        },
        "current_positions": current_positions,
        "experience": experience,
        "education": education,
    }


def fetch_linkedin_profile(
    linkedin_profile_url: str,
    *,
    timeout_seconds: int | None = None,
) -> LinkedinProfileFetchResult:
    normalized_url = normalize_linkedin_profile_url(linkedin_profile_url)
    runs_url = os.getenv("APIFY_LINKEDIN_PROFILE_SCRAPER_RUNS_URL", _DEFAULT_APIFY_RUNS_URL).strip()
    apify_token = os.getenv("APIFY_TOKEN", "").strip()
    if apify_token and "token=" not in runs_url:
        separator = "&" if "?" in runs_url else "?"
        runs_url = f"{runs_url}{separator}token={apify_token}"
    sync_dataset_items_url = build_sync_dataset_items_url(runs_url)
    wait_runs_url = build_runs_url(runs_url)
    timeout = timeout_seconds or int(os.getenv("APIFY_LINKEDIN_PROFILE_TIMEOUT_SECONDS", _DEFAULT_TIMEOUT_SECONDS))
    actor_input = {
        "urls": [normalized_url],
        "publicIdentifiers": [normalized_url.rstrip("/").split("/")[-1]],
        "profileScraperMode": os.getenv("APIFY_LINKEDIN_PROFILE_SCRAPER_MODE", _DEFAULT_PROFILE_SCRAPER_MODE).strip()
        or _DEFAULT_PROFILE_SCRAPER_MODE,
    }

    dataset_items = _http_json_request(
        sync_dataset_items_url,
        method="POST",
        payload=actor_input,
        timeout=timeout,
    )
    if not isinstance(dataset_items, list) or not dataset_items:
        run_payload = _http_json_request(
            wait_runs_url,
            method="POST",
            payload=actor_input,
            timeout=timeout,
        )
        default_dataset_id = str(run_payload.get("defaultDatasetId") or "").strip() if isinstance(run_payload, dict) else ""
        status = str(run_payload.get("status") or "").strip() if isinstance(run_payload, dict) else ""
        status_message = str(run_payload.get("statusMessage") or "").strip() if isinstance(run_payload, dict) else ""

        fallback_items: Any = []
        if default_dataset_id:
            fallback_items = _http_json_request(
                build_dataset_items_url(runs_url, default_dataset_id),
                method="GET",
                payload=None,
                timeout=timeout,
            )
        if isinstance(fallback_items, list) and fallback_items:
            dataset_items = fallback_items
        else:
            diagnostic_parts = ["Apify did not return any LinkedIn profile data"]
            if status:
                diagnostic_parts.append(f"run status: {status}")
            if status_message:
                diagnostic_parts.append(status_message)
            diagnostic_parts.append("Ensure the LinkedIn URL is a public linkedin.com/in/... profile.")
            raise ValueError(". ".join(diagnostic_parts))

    first_item = dataset_items[0]
    if not isinstance(first_item, dict):
        raise ValueError("Apify returned an unexpected LinkedIn profile payload")

    normalized_payload = normalize_linkedin_profile_payload(first_item)
    return LinkedinProfileFetchResult(
        requested_url=str(linkedin_profile_url or "").strip(),
        normalized_url=normalized_url,
        profile_data=normalized_payload,
    )
