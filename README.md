
# AI Website Detector

An evidence-based website inspection tool built with Python, Flask, and Playwright.

The application analyzes publicly accessible websites to identify observable AI-related technologies, AI service providers, third-party integrations, and potential AI feature signals.

## Project Objective

The objective of this project is to inspect a public website URL and identify possible AI-related technologies using publicly observable website information.

The detector examines:
- Website page content
- Browser network requests
- JavaScript resources
- Iframe references
- HTML resource references
- AI-related keywords and feature indicators

## Features

- Public website URL analysis
- Automated browser inspection using Playwright Chromium
- Network request monitoring
- First-party and third-party domain classification
- AI provider detection
- AI-related keyword detection
- Potential AI feature identification
- Evidence-based confidence levels
- Request recording limits
- Public URL validation
- Responsive web dashboard
- JSON API endpoint

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Flask | Web application and API |
| Playwright | Browser automation |
| Chromium | Website inspection |
| HTML | Frontend structure |
| CSS | Dashboard styling |
| JavaScript | Frontend interactions |
| JSON | API communication |

## Supported AI Providers

The current provider registry includes:

- OpenAI
- Google Gemini
- Anthropic Claude
- Hugging Face
- Cohere
- Mistral AI
- Perplexity
- Pinecone
- Replicate
- ElevenLabs
- Stability AI
- Groq
- Together AI
- DeepL
- AssemblyAI
- IBM watsonx

The detector also recognizes selected customer-support and chat platforms.

## Project Structure

```text
AI_Website_Detector/
│
├── app.py
├── detector.py
├── requirements.txt
├── README.md
├── .gitignore
│
└── templates/
    └── index.html
```

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AI_Website_Detector
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Install Playwright Chromium

```bash
python -m playwright install chromium
```

## Run the Application

```bash
python app.py
```

Open the following address in your browser:

```text
http://127.0.0.1:5000
```

Enter a publicly accessible website URL and start the analysis.

## API Endpoint

### POST /api/analyze

Analyzes a website URL.

Example request:

```json
{
  "url": "https://huggingface.co"
}
```

Example successful response structure:

```json
{
  "success": true,
  "result": {
    "url": "https://huggingface.co/",
    "status": "Analysis completed",
    "page_title": "The AI community building the future.",
    "http_status": 200,
    "stats": {},
    "first_party": [],
    "third_party": [],
    "mentions": [],
    "technologies": [],
    "feature_signals": []
  }
}
```

The arrays and statistics contain the actual findings from the website inspection.

## Detection Methodology

### 1. URL Validation

The application validates the submitted URL and rejects private, local, or unsupported addresses.

### 2. Browser Inspection

Playwright launches Chromium and opens the requested public website.

### 3. Network Monitoring

The application records browser network requests and extracts the associated hostnames.

### 4. Resource Inspection

The detector examines publicly accessible script, iframe, link, image, and other resource references.

### 5. AI Provider Classification

Observed hostnames are compared against a registry of known AI provider API endpoints and product domains.

### 6. AI Keyword Detection

Visible page content is checked for configured AI-related keywords.

### 7. Feature Signal Detection

Potential features such as machine learning, generative AI, AI chatbots, voice AI, and AI search are identified from matching public evidence.

### 8. Results

The application displays detected technologies, evidence, confidence levels, website statistics, and inspection limitations.

## Confidence Levels

| Confidence | Meaning |
|---|---|
| Strong | A recognized AI API endpoint was observed in browser network requests. |
| Moderate | A recognized API endpoint was referenced in page resources, but a request was not confirmed. |
| Weak | A recognized AI product/company domain or related public evidence was observed. |
| Informational | An AI-related keyword or phrase was found in page content. |

Confidence describes the type of evidence, not proof of successful AI execution.

## Important Limitations

This application inspects publicly observable website information.

It cannot reliably confirm:

- Hidden backend AI model usage
- Server-to-server API requests
- Private infrastructure
- Whether an observed API request successfully executed an AI operation
- Whether a mentioned AI feature is currently active

A detected domain or keyword is evidence, not proof that an AI model is actively being used.

Website owners may also restrict automated browser access or dynamically load content that is not captured during inspection.

## Security Considerations

- Only HTTP and HTTPS URLs are accepted.
- Private and local addresses are rejected.
- Browser requests are checked before navigation.
- Network request recording is limited to 500 requests.
- Detailed request classification uses the recorded sample when the limit is exceeded.

Public URL validation and browser request checks provide safeguards, but do not guarantee complete protection against every DNS rebinding or network-level attack.

## Future Improvements

- Expand the AI provider registry.
- Improve detection of dynamically loaded resources.
- Add more evidence sources.
- Improve duplicate and keyword filtering.
- Add downloadable analysis reports.
- Improve detection accuracy and reduce false positives.
- Add automated regression tests.

## Project Status

Developed as a Python-based website inspection project.

## Author

RUDRA

## Disclaimer

This project is intended for educational and research purposes. Results are based on publicly observable evidence and should not be interpreted as confirmation of hidden AI infrastructure.
