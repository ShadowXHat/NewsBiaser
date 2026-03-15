# BiasBreaker - AI News Neutralizer

BiasBreaker is a Streamlit web app that analyzes news-style text for potential media bias and rewrites it in a more neutral tone using Google Gemini.

## Features

- Bias score from 0 to 100
- Bias level classification: Low, Medium, High
- 3-axis bias breakdown:
  - Framing
  - Sensationalism
  - Omission
- Detected trigger terms/phrases
- AI explanation of findings
- Neutral rewrite output
- Downloadable text report
- Built-in sample articles for demos

## Tech Stack

- Python
- Streamlit
- Google Generative AI (Gemini)

## Project Structure

- `app.py` - Main Streamlit application

## Prerequisites

- Python 3.10+
- A Google AI Studio API key for Gemini

## Setup

1. Clone or download this project.
2. Create and activate a virtual environment.
3. Install dependencies:

```bash
pip install streamlit google-generativeai
```

## Configure API Key

The app currently uses this line in `app.py`:

```python
genai.configure(api_key="API-KEY")
```

Replace `API-KEY` with your real key.

Recommended (safer) approach: use an environment variable.

PowerShell:

```powershell
$env:GOOGLE_API_KEY="your_api_key_here"
```

Then update `app.py` to read from `GOOGLE_API_KEY`.

## Run the App

From the project root:

```bash
streamlit run app.py
```

Streamlit will print a local URL (usually `http://localhost:8501`). Open it in your browser.

## How to Use

1. Open the **Analyze** tab.
2. Paste a news paragraph/article.
3. Click **Analyze for Bias**.
4. Review:
   - Gauge score
   - Bias-type metrics
   - Indicators and explanation
   - Neutral rewrite
5. Optionally download the generated report.

## Notes

- Gemini model selection is dynamic (`get_working_model`) and falls back to `gemini-pro`.
- The app stores recent analysis history in Streamlit session state.

## License

Add your preferred license (for example, MIT) in a `LICENSE` file.
