
# PROJECT REPORT
# AI Website Detector

## 1. Introduction

AI Website Detector is a web-based application developed using Python, Flask, and Playwright.

The application inspects publicly accessible websites to identify observable evidence associated with artificial intelligence technologies and services.

The user provides a website URL, and the application performs browser-based inspection to analyze website content, network requests, scripts, and resource references.

## 2. Problem Statement

Many websites advertise or integrate AI-related products and services. However, identifying such technologies by manually inspecting website resources can be difficult.

The purpose of this project is to automate the inspection process and present possible AI-related evidence in an understandable format.

## 3. Objectives

- Accept a public website URL.
- Inspect website content automatically.
- Monitor browser network requests.
- Identify recognized AI provider domains.
- Separate first-party and third-party resources.
- Detect AI-related keywords.
- Identify potential AI feature signals.
- Display evidence and confidence levels.
- Explain the limitations of public website inspection.

## 4. Technology Stack

- Python
- Flask
- Playwright
- Chromium
- HTML
- CSS
- JavaScript
- JSON

## 5. System Architecture

The project consists of three primary parts:

### Frontend

The HTML, CSS, and JavaScript dashboard allows users to enter website URLs and view analysis results.

### Backend

Flask handles HTTP requests, URL validation, API communication, and response generation.

### Detection Engine

The detector module uses Playwright to inspect websites and Python functions to classify collected evidence.

## 6. Working Methodology

1. User enters a public website URL.
2. Frontend sends the URL to the Flask API.
3. Backend validates the submitted URL.
4. Playwright launches Chromium.
5. Chromium loads the requested website.
6. Browser network requests are monitored.
7. Website scripts, iframe references, links, and visible text are collected.
8. Hostnames are compared with the configured provider registry.
9. AI-related keywords are detected.
10. Potential feature signals are identified.
11. Results are returned in JSON format.
12. Frontend displays the findings.

## 7. Main Detection Components

### URL Validation

Checks whether the submitted website URL is valid and publicly accessible.

### Network Request Monitoring

Captures browser network requests and records the hostnames involved.

### Domain Classification

Classifies observed domains into first-party and third-party resources.

### AI Provider Detection

Compares hostnames against recognized AI API endpoints and product domains.

### Keyword Detection

Searches visible website text for AI-related keywords.

### Feature Signal Detection

Identifies potential AI-related categories using configured patterns.

## 8. Confidence Classification

Strong:
A recognized AI API endpoint was observed in browser network requests.

Moderate:
A recognized API endpoint was referenced in page resources without a confirmed browser request.

Weak:
A recognized AI product/company domain or related evidence was observed.

Informational:
An AI-related keyword was found in visible page content.

## 9. Testing

The following websites were used during functional testing:

| Website | Observed Result |
|---|---|
| IBM | AI-related mentions detected; no confirmed watsonx API endpoint |
| OpenAI | OpenAI product/company domain detected |
| Hugging Face | Hugging Face product/company domain detected |
| Google | No Gemini integration evidence detected |

These tests verify the expected behavior for the inspected pages. They do not establish that hidden backend AI usage is absent or present.

## 10. Limitations

- Hidden backend services cannot be inspected.
- Server-to-server API requests are not visible to the browser.
- Some websites restrict automated access.
- Dynamic content may not always be captured.
- A detected provider domain does not prove successful AI execution.
- Keyword matches do not prove that an AI feature is active.

## 11. Future Scope

- Expand the provider database.
- Improve dynamic content inspection.
- Add downloadable PDF and Excel reports.
- Add more automated test cases.
- Improve false-positive filtering.
- Develop more advanced evidence correlation.

## 12. Conclusion

AI Website Detector provides an automated approach to inspecting publicly observable website resources for possible AI-related technologies.

By combining browser automation, network monitoring, domain classification, and keyword analysis, the application produces structured evidence that helps users understand possible AI-related integrations.

The application clearly distinguishes observable evidence from assumptions about hidden backend infrastructure.
