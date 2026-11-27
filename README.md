# AI Travel Story Generator

**Tagline:** Don't Just Travel, Experience Every Story.

A Streamlit travel-planning demonstration with Gemini-generated itinerary/story/diary content, Open-Meteo weather, Nominatim geocoding, OpenStreetMap/Folium maps, Unsplash photography, and a transparent approximate budget split.

## Features
- Trip input and validation (starting point, destination, travellers, days, budget, travel style, season, accommodation, transport)
- Gemini-powered destination guide, day-wise itinerary, story, editable diary, and travel assistant
- Open-Meteo current conditions and short forecast
- Nominatim destination geocoding and interactive OpenStreetMap map
- Optional Unsplash cover photography
- Budget allocation chart and download buttons
- Session-state persistence and local diary history
- Graceful errors when external services or keys are unavailable

## Requirements
- Python 3.10+
- Internet connection for APIs and map tiles
- Gemini API key (Google AI Studio) for AI generation
- Unsplash access key is optional; without it, the app uses a text fallback

## Run locally in VS Code
1. Extract the project ZIP and open the `AI_TRAVEL_STORY_GENERATOR` folder in VS Code.
2. Create and activate a virtual environment:
   - Windows PowerShell: `python -m venv .venv` then `.venv\\Scripts\\Activate.ps1`
   - macOS/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
3. Install packages: `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and add your API keys.
5. Run: `streamlit run app.py`

## API keys
Set `GEMINI_API_KEY` and optionally `UNSPLASH_ACCESS_KEY` in `.env`, or configure them in `.streamlit/secrets.toml`:
```toml
GEMINI_API_KEY = "your-key"
UNSPLASH_ACCESS_KEY = "your-key"
```
Never commit real keys. `.env` and Streamlit secrets are ignored by Git.

## Deployment: Streamlit Community Cloud
1. Push the project to a GitHub repository without `.env` or secrets.
2. Create a Streamlit Community Cloud app and select `app.py` as the entry point.
3. Add keys in the app's **Settings → Secrets**.
4. Deploy. The app uses Nominatim and Open-Meteo without keys; external service availability and usage policies apply.

## Notes and limitations
- Budget splits are illustrative planning allocations, not live prices or a quote.
- The map pins the geocoded destination center. Attraction names in Gemini output are not automatically geocoded, so no unverified attraction coordinates are plotted.
- Weather is fetched from Open-Meteo and is not predicted by Gemini.
- Unsplash photography requires an access key; if unavailable, the app remains usable.
- Nominatim public service requires a descriptive User-Agent and should be used responsibly. For production/high traffic, use a suitable geocoding provider.
- Gemini model availability can change; if the configured model is unavailable, update `MODEL` in `services/gemini_service.py`.
