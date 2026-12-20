from __future__ import annotations

import base64
import io
import ipaddress
import os
import re
import socket
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup
from PIL import Image

from app.models import FetchResult
from app.pipeline import demo_cache

MAX_RESPONSE_BYTES = 1_500_000
MAX_REDIRECTS = 5
FETCH_TIMEOUT = 10.0

SOCIAL_WALL_DOMAINS = {
    "facebook.com",
    "m.facebook.com",
    "fb.com",
    "instagram.com",
    "tiktok.com",
    "twitter.com",
    "x.com",
    "threads.net",
}

LOGIN_WALL_MARKERS = (
    "log in to facebook",
    "log into facebook",
    "you must log in",
    "sign in to continue",
    "create an account",
    "เข้าสู่ระบบเพื่อดำเนินการต่อ",
    "เข้าสู่ระบบ facebook",
)


def _is_blocked_ip(ip_str: str) -> bool:
    try:
        ip = ipaddress.ip_address(ip_str)
    except ValueError:
        return True
    return (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    )


def validate_url_safe(url: str) -> tuple[bool, str]:
    """Validate that a URL is http/https and does not resolve to private/loopback/link-local IPs."""
    if not url or not isinstance(url, str):
        return False, "Empty URL provided."

    parsed = urlparse(url.strip())
    if parsed.scheme not in ("http", "https"):
        return False, f"Unsupported URL scheme: {parsed.scheme or 'none'}. Only http/https are allowed."

    hostname = (parsed.hostname or "").strip().lower()
    if not hostname:
        return False, "URL has no valid hostname."

    if hostname in ("localhost", "localhost.localdomain") or hostname.endswith((".local", ".internal")):
        return False, f"Blocked local/internal hostname: {hostname}"

    # Check if hostname is already an IP literal
    try:
        ip_obj = ipaddress.ip_address(hostname)
        if _is_blocked_ip(str(ip_obj)):
            return False, f"Blocked non-public IP address: {hostname}"
        return True, ""
    except ValueError:
        pass

    # Resolve DNS and check all returned IP addresses
    try:
        addr_info = socket.getaddrinfo(hostname, parsed.port or (443 if parsed.scheme == "https" else 80))
    except socket.gaierror as exc:
        return False, f"Could not resolve domain '{hostname}': {exc}"

    if not addr_info:
        return False, f"No DNS records found for '{hostname}'."

    for entry in addr_info:
        ip_str = entry[4][0]
        if _is_blocked_ip(ip_str):
            return False, f"Blocked private/loopback/link-local IP resolved for {hostname}: {ip_str}"

    return True, ""


def extract_domain(url: str) -> str:
    parsed = urlparse(url.strip())
    host = (parsed.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    return host


def extract_social_handle(url: str) -> str | None:
    parsed = urlparse(url.strip())
    host = (parsed.hostname or "").lower()
    if any(host == d or host.endswith("." + d) for d in SOCIAL_WALL_DOMAINS):
        parts = [p for p in parsed.path.split("/") if p]
        if parts and parts[0] not in ("share", "sharer.php", "reel", "watch", "p", "groups", "events"):
            return f"@{parts[0].lstrip('@')}"
    return None


def _is_social_domain(domain: str) -> bool:
    return any(domain == d or domain.endswith("." + d) for d in SOCIAL_WALL_DOMAINS)


def _extract_page_image(soup: BeautifulSoup, page_url: str) -> tuple[str | None, str | None]:
    """Read the page's declared preview image; the caller decides whether to display it."""
    image_value = None
    for key, attr in (("property", "og:image"), ("name", "twitter:image")):
        tag = soup.find("meta", attrs={key: attr})
        if tag and tag.get("content"):
            image_value = str(tag["content"]).strip()
            break
    if not image_value:
        return None, None

    image_url = urljoin(page_url, image_value)
    parsed = urlparse(image_url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        return None, None

    image_alt = None
    for key, attr in (("property", "og:image:alt"), ("name", "twitter:image:alt")):
        tag = soup.find("meta", attrs={key: attr})
        if tag and tag.get("content"):
            image_alt = str(tag["content"]).strip()[:240]
            break
    return image_url, image_alt


_APPLY_LINK_RE = re.compile(
    r"(?:\bapply\b|\bapplication\b|\bapplications\b|สมัคร|ยื่นสมัคร|ใบสมัคร)",
    re.IGNORECASE,
)


def _extract_page_links(soup: BeautifulSoup, page_url: str) -> list[dict[str, str]]:
    """Collect likely application links from a page; callers still validate the destination domain."""
    links: list[dict[str, str]] = []
    seen: set[str] = set()
    for anchor in soup.find_all("a", href=True):
        href = urljoin(page_url, str(anchor["href"]).strip())
        parsed = urlparse(href)
        if parsed.scheme not in ("http", "https") or not parsed.hostname or href in seen:
            continue
        label = " ".join(anchor.get_text(" ", strip=True).split())
        context = f"{label} {parsed.path}"
        if not _APPLY_LINK_RE.search(context):
            continue
        seen.add(href)
        links.append({"url": href, "label": label[:160] or parsed.path[:160]})
        if len(links) >= 100:
            break
    return links


async def fetch_url(url: str) -> FetchResult:
    """Fetch a URL safely (SSRF-protected), served from the saved demo cache when demo mode is on."""
    key = url.strip()
    cached = demo_cache.get("fetch", key)
    if cached is not None:
        return FetchResult(**cached)
    result = await _fetch_url_live(key)
    # Failures are saved too, so an offline replay does not wait for a timeout.
    demo_cache.record("fetch", key, result.model_dump())
    return result


async def _fetch_url_live(url: str) -> FetchResult:
    """Fetch a URL safely (SSRF-protected) and extract readable text."""
    url = url.strip()
    is_safe, reason = validate_url_safe(url)
    if not is_safe:
        return FetchResult(success=False, error=reason)

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "th,en-US;q=0.9,en;q=0.8",
    }

    current_url = url
    try:
        async with httpx.AsyncClient(timeout=FETCH_TIMEOUT, follow_redirects=False) as client:
            response: httpx.Response | None = None
            for _ in range(MAX_REDIRECTS + 1):
                ok, err = validate_url_safe(current_url)
                if not ok:
                    return FetchResult(success=False, error=err)

                response = await client.get(current_url, headers=headers)
                if response.status_code in (301, 302, 303, 307, 308):
                    location = response.headers.get("location")
                    if not location:
                        break
                    current_url = urljoin(current_url, location)
                    continue
                break

            if response is None:
                return FetchResult(success=False, error="No HTTP response received.")

            domain = extract_domain(current_url)
            social_handle = extract_social_handle(current_url)

            if response.status_code in (401, 403) and _is_social_domain(domain):
                return FetchResult(
                    success=False,
                    domain=domain,
                    final_url=current_url,
                    social_handle=social_handle,
                    login_wall=True,
                    error=(
                        "This social media link requires login or blocks automated fetching. "
                        "Please use the Paste Text or Upload Screenshot tab instead."
                    ),
                )

            if response.status_code >= 400:
                return FetchResult(
                    success=False,
                    domain=domain,
                    final_url=current_url,
                    social_handle=social_handle,
                    error=f"HTTP {response.status_code} when fetching {domain}.",
                )

            raw_bytes = response.content[:MAX_RESPONSE_BYTES]
            html = raw_bytes.decode(response.encoding or "utf-8", errors="replace")
            soup = BeautifulSoup(html, "html.parser")

            title = soup.title.string.strip() if soup.title and soup.title.string else None
            page_image_url, page_image_alt = _extract_page_image(soup, current_url)
            page_links = _extract_page_links(soup, current_url)

            for tag in soup(["script", "style", "noscript", "svg"]):
                tag.decompose()

            text = soup.get_text(separator="\n")
            lines = [re.sub(r"\s+", " ", ln).strip() for ln in text.splitlines()]
            clean_text = "\n".join(ln for ln in lines if ln)

            lower_text = clean_text.lower()
            if _is_social_domain(domain) and (
                len(clean_text) < 120 or any(marker in lower_text for marker in LOGIN_WALL_MARKERS)
            ):
                return FetchResult(
                    success=False,
                    domain=domain,
                    final_url=current_url,
                    social_handle=social_handle,
                    login_wall=True,
                    error=(
                        "This social media link is behind a login wall. "
                        "Please paste the post text or upload a screenshot instead."
                    ),
                )

            return FetchResult(
                success=True,
                raw_text=clean_text[:15000],
                page_title=title,
                domain=domain,
                final_url=current_url,
                social_handle=social_handle,
                page_image_url=page_image_url,
                page_image_alt=page_image_alt,
                page_links=page_links,
            )

    except httpx.TimeoutException:
        return FetchResult(success=False, error=f"Request timed out after {FETCH_TIMEOUT:.0f}s.")
    except httpx.RequestError as exc:
        return FetchResult(success=False, error=f"Network error while fetching URL: {exc}")


async def extract_text_from_image(image_bytes: bytes, mime_type: str = "image/png") -> FetchResult:
    """Extract text from a screenshot using Gemini Vision (if configured) or local Tesseract OCR."""
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    if gemini_key:
        try:
            b64_data = base64.b64encode(image_bytes).decode("ascii")
            payload = {
                "contents": [
                    {
                        "parts": [
                            {
                                "text": (
                                    "Extract all visible text from this scholarship post screenshot verbatim "
                                    "(preserve Thai and English text, URLs, handles, fees, and dates). "
                                    "Return only the extracted text."
                                )
                            },
                            {"inline_data": {"mime_type": mime_type, "data": b64_data}},
                        ]
                    }
                ]
            }
            endpoint = (
                "https://generativelanguage.googleapis.com/v1beta/models/"
                f"gemini-2.5-flash:generateContent?key={gemini_key}"
            )
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.post(endpoint, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
                    text = "\n".join(p.get("text", "") for p in parts if p.get("text")).strip()
                    if text:
                        return FetchResult(success=True, raw_text=text, ocr_engine="gemini-vision")
        except Exception:
            pass  # Fall back to local Tesseract OCR

    try:
        import pytesseract

        image = Image.open(io.BytesIO(image_bytes))
        try:
            text = pytesseract.image_to_string(image, lang="tha+eng").strip()
        except pytesseract.TesseractError:
            text = pytesseract.image_to_string(image, lang="eng").strip()

        if text:
            return FetchResult(success=True, raw_text=text, ocr_engine="pytesseract")
        return FetchResult(
            success=False,
            error="OCR completed but no readable text was detected in the image.",
        )
    except Exception as exc:
        return FetchResult(
            success=False,
            error=(
                "OCR is unavailable (Tesseract binary not installed and GEMINI_API_KEY not configured). "
                f"Details: {exc}. Please use the Paste Text tab instead."
            ),
        )
