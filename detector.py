
import ipaddress
import re
import socket
from collections import Counter
from urllib.parse import urljoin, urlparse

from playwright.sync_api import sync_playwright


PAGE_TIMEOUT = 45000
MAX_NETWORK_ITEMS = 500
MAX_DISPLAY_ITEMS = 100
MAX_TEXT_LENGTH = 60000

AI_PROVIDERS = {
    "OpenAI": {
        "endpoints": ["api.openai.com"],
        "products": ["openai.com", "chatgpt.com"],
        "meaning": "OpenAI provides AI models and services, including GPT."
    },
    "Google Gemini": {
        "endpoints": [
            "generativelanguage.googleapis.com",
            "aiplatform.googleapis.com",
        ],
        "products": [
            "gemini.google.com",
            "aistudio.google.com",
            "ai.google.dev",
        ],
        "meaning": "Google Gemini provides generative AI models and tools."
    },
    "Anthropic Claude": {
        "endpoints": ["api.anthropic.com"],
        "products": ["anthropic.com", "claude.ai"],
        "meaning": "Anthropic Claude provides AI assistants and language models."
    },
    "Hugging Face": {
        "endpoints": [
            "api-inference.huggingface.co",
            "router.huggingface.co",
        ],
        "products": ["huggingface.co", "hf.co"],
        "meaning": "Hugging Face provides machine learning models and AI tools."
    },
    "Cohere": {
        "endpoints": ["api.cohere.com", "api.cohere.ai"],
        "products": ["cohere.com"],
        "meaning": "Cohere provides language models and enterprise AI services."
    },
    "Mistral AI": {
        "endpoints": ["api.mistral.ai"],
        "products": ["mistral.ai"],
        "meaning": "Mistral AI provides generative language models."
    },
    "Perplexity": {
        "endpoints": ["api.perplexity.ai"],
        "products": ["perplexity.ai"],
        "meaning": "Perplexity provides AI-powered search and answer services."
    },
    "Pinecone": {
        "endpoints": ["api.pinecone.io"],
        "products": ["pinecone.io"],
        "meaning": "Pinecone provides vector database infrastructure for AI applications."
    },
    "Replicate": {
        "endpoints": ["api.replicate.com"],
        "products": ["replicate.com"],
        "meaning": "Replicate provides hosted machine learning model inference."
    },
    "ElevenLabs": {
        "endpoints": ["api.elevenlabs.io"],
        "products": ["elevenlabs.io"],
        "meaning": "ElevenLabs provides AI voice and audio generation services."
    },
    "Stability AI": {
        "endpoints": ["api.stability.ai"],
        "products": ["stability.ai"],
        "meaning": "Stability AI provides generative image and media models."
    },
    "Groq": {
        "endpoints": ["api.groq.com"],
        "products": ["groq.com"],
        "meaning": "Groq provides infrastructure for running AI models."
    },
    "Together AI": {
        "endpoints": ["api.together.xyz"],
        "products": ["together.ai"],
        "meaning": "Together AI provides hosted and open-source AI model services."
    },
    "DeepL": {
        "endpoints": ["api.deepl.com", "api-free.deepl.com"],
        "products": ["deepl.com"],
        "meaning": "DeepL provides AI-powered translation services."
    },
    "AssemblyAI": {
        "endpoints": ["api.assemblyai.com"],
        "products": ["assemblyai.com"],
        "meaning": "AssemblyAI provides speech recognition and audio intelligence APIs."
    },
    "IBM watsonx": {
        "endpoints": [
            "ml.cloud.ibm.com",
            "us-south.ml.cloud.ibm.com",
            "eu-de.ml.cloud.ibm.com",
        ],
        "products": ["watsonx.ai"],
        "meaning": "IBM watsonx provides enterprise AI and machine learning services."
    },
}

CHAT_WIDGETS = {
    "Intercom": {
        "domains": ["intercom.io", "intercomcdn.com"],
        "meaning": "Intercom is a customer communication and support platform."
    },
    "Zendesk": {
        "domains": ["zendesk.com", "zdassets.com"],
        "meaning": "Zendesk provides customer support and messaging tools."
    },
    "Drift": {
        "domains": ["drift.com"],
        "meaning": "Drift provides conversational marketing and chatbot tools."
    },
    "Tidio": {
        "domains": ["tidio.co", "tidio.com"],
        "meaning": "Tidio provides live chat and customer support tools."
    },
    "LivePerson": {
        "domains": ["liveperson.net", "liveperson.com"],
        "meaning": "LivePerson provides digital customer conversation tools."
    },
    "Ada": {
        "domains": ["ada.support", "ada.cx"],
        "meaning": "Ada provides automated customer service and chatbot tools."
    },
    "Botpress": {
        "domains": ["botpress.cloud", "botpress.com"],
        "meaning": "Botpress provides tools for building conversational assistants."
    },
}

AI_KEYWORDS = [
    "artificial intelligence",
    "ai-powered",
    "ai powered",
    "generative ai",
    "machine learning",
    "large language model",
    "language model",
    "llm",
    "neural network",
    "chatgpt",
    "openai",
    "gemini",
    "claude",
    "watsonx",
    "hugging face",
    "text generation",
    "image generation",
    "ai assistant",
    "ai chatbot",
]

FEATURE_PATTERNS = {
    "AI Chatbot / Assistant": [
        "ai chatbot",
        "ai assistant",
        "virtual assistant",
        "chat with ai",
        "ask ai",
        "conversational ai",
        "chatbot",
    ],
    "Generative AI": [
        "generative ai",
        "generate with ai",
        "ai generated",
        "text generation",
        "content generation",
    ],
    "Machine Learning": [
        "machine learning",
        "predictive model",
        "neural network",
        "deep learning",
    ],
    "AI Image Generation": [
        "image generation",
        "generate images",
        "ai image",
        "text to image",
    ],
    "Speech / Voice AI": [
        "speech recognition",
        "voice assistant",
        "text to speech",
        "speech to text",
        "voice generation",
    ],
    "AI Search / Recommendations": [
        "ai search",
        "semantic search",
        "personalized recommendations",
        "recommendation engine",
    ],
    "AI Product / Platform Mentions": [
        "artificial intelligence",
        "ai-powered",
        "generative ai",
        "large language model",
        "watsonx",
        "chatgpt",
        "gemini",
        "claude",
    ],
}


def normalize_url(url):
    if not isinstance(url, str):
        raise ValueError("Please enter a valid website URL.")

    url = url.strip()

    if not url:
        raise ValueError("Please enter a website URL.")

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS websites are supported.")

    if not parsed.hostname:
        raise ValueError("The website URL is invalid.")

    if parsed.username or parsed.password:
        raise ValueError("URLs containing usernames or passwords are not allowed.")

    if len(url) > 2048:
        raise ValueError("The URL is too long.")

    return url


def is_public_hostname(hostname, port=None):
    try:
        if not hostname:
            return False

        hostname = hostname.lower().rstrip(".")

        if (
            hostname == "localhost"
            or hostname.endswith(".localhost")
            or hostname.endswith(".local")
        ):
            return False

        try:
            ip = ipaddress.ip_address(hostname)
            return ip.is_global
        except ValueError:
            pass

        addresses = socket.getaddrinfo(
            hostname,
            port or 443,
            type=socket.SOCK_STREAM
        )

        if not addresses:
            return False

        for address in addresses:
            resolved_ip = ipaddress.ip_address(address[4][0])

            if not resolved_ip.is_global:
                return False

        return True

    except Exception:
        return False


def is_public_url(url):
    try:
        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https"):
            return False

        if not parsed.hostname:
            return False

        if parsed.username or parsed.password:
            return False

        try:
            port = parsed.port
        except ValueError:
            return False

        if port is not None and not (1 <= port <= 65535):
            return False

        return is_public_hostname(
            parsed.hostname,
            port or (443 if parsed.scheme == "https" else 80)
        )

    except Exception:
        return False


def get_hostname(url):
    try:
        return (urlparse(url).hostname or "").lower().rstrip(".")
    except Exception:
        return ""


def belongs_to_domain(hostname, domain):
    hostname = hostname.lower().rstrip(".")
    domain = domain.lower().rstrip(".")

    return hostname == domain or hostname.endswith("." + domain)


def same_organization(host_a, host_b):
    if not host_a or not host_b:
        return False

    host_a = host_a.lower().rstrip(".")
    host_b = host_b.lower().rstrip(".")

    return (
        host_a == host_b
        or belongs_to_domain(host_a, host_b)
        or belongs_to_domain(host_b, host_a)
    )


def find_provider(hostname):
    """
    Matches recognized API endpoints or exact product/company hostnames.
    Exact product matching prevents unrelated CDN subdomains from being
    incorrectly classified as AI provider evidence.
    """

    hostname = hostname.lower().rstrip(".")

    for provider, details in AI_PROVIDERS.items():

        for endpoint in details["endpoints"]:
            if belongs_to_domain(hostname, endpoint):
                return provider, "API Endpoint"

        for product in details["products"]:
            if hostname == product:
                return provider, "AI Product / Company Domain"

    return None, None


def find_chat_widget(hostname):
    hostname = hostname.lower().rstrip(".")

    for widget, details in CHAT_WIDGETS.items():
        for domain in details["domains"]:
            if belongs_to_domain(hostname, domain):
                return widget

    return None


def add_technology(
    collection,
    name,
    category,
    confidence,
    relationship,
    evidence,
    evidence_sources,
    meaning,
    evidence_type=None
):
    existing = next(
        (item for item in collection if item["name"] == name),
        None
    )

    if existing:
        priority = {
            "Informational": 1,
            "Weak": 2,
            "Moderate": 3,
            "Strong": 4,
        }

        if priority.get(confidence, 0) > priority.get(
            existing["confidence"], 0
        ):
            existing["confidence"] = confidence
            existing["category"] = category
            existing["relationship"] = relationship
            existing["evidence_type"] = evidence_type

        existing["evidence"] = list(dict.fromkeys(
            existing["evidence"] + evidence
        ))[:10]

        existing["evidence_sources"] = list(dict.fromkeys(
            existing["evidence_sources"] + evidence_sources
        ))

        return

    collection.append({
        "name": name,
        "category": category,
        "confidence": confidence,
        "relationship": relationship,
        "evidence": list(dict.fromkeys(evidence))[:10],
        "evidence_sources": list(dict.fromkeys(evidence_sources)),
        "meaning": meaning,
        "evidence_type": evidence_type or category,
    })


def extract_page_content(page):
    return page.evaluate("""
    () => {
        const clean = (value) => (value || "").trim();

        const scripts = Array.from(document.scripts)
            .map(script => script.src || "")
            .filter(Boolean);

        const iframes = Array.from(document.querySelectorAll("iframe"))
            .map(frame => frame.src || "")
            .filter(Boolean);

        const links = Array.from(
            document.querySelectorAll(
                'link[href], a[href], source[src], img[src]'
            )
        )
        .map(element =>
            element.href || element.src || element.getAttribute("href") || ""
        )
        .filter(Boolean);

        return {
            title: clean(document.title),
            text: clean(document.body ? document.body.innerText : "")
                .slice(0, 60000),
            scripts: scripts,
            iframes: iframes,
            links: links,
            final_url: window.location.href
        };
    }
    """)


def detect_mentions(text):
    """
    Detects each configured AI keyword only once.
    This avoids repeated keyword entries while preserving the first
    matching context for each keyword.
    """

    text_lower = text.lower()
    mentions = []

    for keyword in AI_KEYWORDS:
        index = text_lower.find(keyword)

        if index == -1:
            continue

        left = max(0, index - 100)
        right = min(len(text), index + len(keyword) + 120)

        context = re.sub(
            r"\s+",
            " ",
            text[left:right]
        ).strip()

        mentions.append({
            "keyword": keyword,
            "context": context,
            "confidence": "Informational",
        })

    return mentions[:MAX_DISPLAY_ITEMS]


def detect_feature_signals(text, urls):
    text_lower = text.lower()
    url_text = " ".join(urls).lower()

    signals = []

    for feature, keywords in FEATURE_PATTERNS.items():
        text_matches = [
            keyword for keyword in keywords
            if keyword in text_lower
        ]

        resource_matches = [
            keyword for keyword in keywords
            if keyword in url_text
        ]

        evidence = list(dict.fromkeys(
            text_matches + resource_matches
        ))

        if not evidence:
            continue

        sources = []

        if text_matches:
            sources.append("Page text")

        if resource_matches:
            sources.append("Resource URL")

        signals.append({
            "name": feature,
            "confidence": "Weak",
            "evidence": evidence[:8],
            "evidence_sources": sources,
            "evidence_source": ", ".join(sources),
            "meaning": (
                "The public page contains wording or resource references "
                "associated with this AI-related feature. This does not "
                "confirm that the feature is active or powered by AI."
            ),
        })

    return signals[:MAX_DISPLAY_ITEMS]


def classify_resources(site_url, request_urls, static_resources):
    site_host = get_hostname(site_url)

    request_counts = Counter()
    request_hosts = []

    for url in request_urls:
        hostname = get_hostname(url)

        if not hostname:
            continue

        request_counts[hostname] += 1
        request_hosts.append(hostname)

    first_party = []
    third_party = []

    for hostname, count in request_counts.most_common(MAX_DISPLAY_ITEMS):
        item = {
            "domain": hostname,
            "count": count,
        }

        if same_organization(hostname, site_host):
            first_party.append(item)
        else:
            third_party.append(item)

    technologies = []

    # Actual browser requests: strongest available public evidence.
    for hostname in dict.fromkeys(request_hosts):
        provider, category = find_provider(hostname)

        if provider:
            details = AI_PROVIDERS[provider]

            if category == "API Endpoint":
                add_technology(
                    technologies,
                    provider,
                    category,
                    "Strong",
                    "Observed network request",
                    [hostname],
                    ["Browser network request"],
                    details["meaning"],
                    "API endpoint observed"
                )
            else:
                add_technology(
                    technologies,
                    provider,
                    category,
                    "Weak",
                    "Observed product/company domain",
                    [hostname],
                    ["Browser network request"],
                    details["meaning"],
                    "Product/company domain observed"
                )

        widget = find_chat_widget(hostname)

        if widget:
            details = CHAT_WIDGETS[widget]

            add_technology(
                technologies,
                widget,
                "Customer Support / Chat Platform",
                "Weak",
                "Observed third-party service",
                [hostname],
                ["Browser network request"],
                details["meaning"],
                "Chat platform domain observed"
            )

    # Static references are kept separate from actual requests.
    requested = set(request_urls)

    for url in static_resources:
        if not url or url in requested:
            continue

        hostname = get_hostname(url)

        if not hostname:
            continue

        provider, category = find_provider(hostname)

        if provider:
            details = AI_PROVIDERS[provider]

            add_technology(
                technologies,
                provider,
                category,
                "Moderate" if category == "API Endpoint" else "Weak",
                "Referenced in page resources",
                [hostname],
                ["HTML resource reference"],
                details["meaning"],
                "Resource reference; request not confirmed"
            )

    return first_party, third_party, technologies


def analyze_website(url):
    result = {
        "url": url,
        "status": "Analysis failed",
        "message": "",
        "page_title": "",
        "http_status": None,
        "stats": {
            "requests": 0,
            "scripts": 0,
            "iframes": 0,
            "requests_recorded": 0,
            "request_limit_reached": False,
        },
        "first_party": [],
        "third_party": [],
        "mentions": [],
        "technologies": [],
        "feature_signals": [],
    }

    try:
        url = normalize_url(url)

        if not is_public_url(url):
            raise ValueError(
                "Please enter a valid public website URL. "
                "Private and local addresses are not allowed."
            )

        captured_requests = []
        total_request_count = 0
        page_data = None
        http_status = None

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(
                headless=True,
                args=[
                    "--disable-dev-shm-usage",
                    "--no-sandbox",
                ]
            )

            context = browser.new_context(
                ignore_https_errors=False,
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/131.0.0.0 Safari/537.36"
                )
            )

            page = context.new_page()
            page.set_default_timeout(PAGE_TIMEOUT)

            def guard_route(route):
                request_url = route.request.url

                if request_url.startswith(("data:", "blob:")):
                    route.continue_()
                    return

                if not is_public_url(request_url):
                    route.abort()
                    return

                route.continue_()

            page.route("**/*", guard_route)

            def capture_request(request):
                nonlocal total_request_count

                total_request_count += 1

                if len(captured_requests) < MAX_NETWORK_ITEMS:
                    captured_requests.append(request.url)

            page.on("request", capture_request)

            try:
                response = page.goto(
                    url,
                    wait_until="domcontentloaded",
                    timeout=PAGE_TIMEOUT
                )

                if response:
                    http_status = response.status

                try:
                    page.wait_for_load_state(
                        "networkidle",
                        timeout=7000
                    )
                except Exception:
                    pass

                page_data = extract_page_content(page)

            finally:
                context.close()
                browser.close()

        if not page_data:
            raise Exception("The website content could not be inspected.")

        result["url"] = page_data.get("final_url") or url
        result["page_title"] = page_data.get("title", "")
        result["http_status"] = http_status

        scripts = page_data.get("scripts", [])
        iframes = page_data.get("iframes", [])
        links = page_data.get("links", [])
        page_text = page_data.get("text", "")[:MAX_TEXT_LENGTH]

        result["stats"] = {
            "requests": total_request_count,
            "scripts": len(scripts),
            "iframes": len(iframes),
            "requests_recorded": len(captured_requests),
            "request_limit_reached": (
                total_request_count > MAX_NETWORK_ITEMS
            ),
        }

        static_resources = []

        for item in scripts + iframes + links:
            absolute_url = urljoin(result["url"], item)

            if absolute_url.startswith(("http://", "https://")):
                static_resources.append(absolute_url)

        first_party, third_party, technologies = classify_resources(
            result["url"],
            captured_requests,
            static_resources
        )

        result["first_party"] = first_party
        result["third_party"] = third_party
        result["technologies"] = technologies

        result["mentions"] = detect_mentions(page_text)

        result["feature_signals"] = detect_feature_signals(
            page_text,
            captured_requests + static_resources
        )

        result["status"] = "Analysis completed"

        if http_status is not None and http_status >= 400:
            result["message"] = (
                "The website responded with HTTP status "
                f"{http_status}. Some content may be restricted or unavailable."
            )
        else:
            result["message"] = (
                "Public website inspection completed using observable page "
                "content, scripts and network requests. Hidden backend AI "
                "usage cannot be confirmed."
            )

        if result["stats"]["request_limit_reached"]:
            result["message"] += (
                " The request recording limit was reached; request totals "
                "show all observed requests, while detailed classification "
                "uses the recorded sample."
            )

        return result

    except ValueError as error:
        result["message"] = str(error)
        return result

    except Exception as error:
        result["status"] = "Analysis failed"
        result["message"] = (
            "The website could not be fully inspected. It may block automated "
            "browsers, require additional access, or have a network issue. "
            f"Details: {str(error)[:250]}"
        )
        return result
