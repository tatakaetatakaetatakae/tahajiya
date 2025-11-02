import os
import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import openai
from dotenv import load_dotenv

# Load .env
load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")  # new v1 style

# FastAPI app
app = FastAPI()

# Allow CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change to your frontend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request model
class TravelRequest(BaseModel):
    user_preferences: dict
    available_locations: list
    weather_forecast: list

# Simple test
@app.get("/")
async def hello():
    return {"message": "hello world"}

# Generate travel guide
@app.post("/generate-guide")
async def generate_guide(data: TravelRequest):
    try:
        prompt = f"""
Tu es un assistant de voyage intelligent qui répond exclusivement en français.

Voici les données reçues de nos APIs :
{json.dumps(data.dict(), indent=2, ensure_ascii=False)}

Tâches :
1. Propose un itinéraire de 3 jours visitant les lieux les plus intéressants.
2. Tiens compte des distances, des préférences de l’utilisateur et des conditions météorologiques.
3. Donne des conseils sur le type de vêtements à porter chaque jour.
4. Réponds strictement en JSON, avec cette structure :
{{
  "itinerary": [
    {{"day": "Day 1", "places": ["..."], "activities": ["..."]}},
    {{"day": "Day 2", "places": ["..."], "activities": ["..."]}},
    {{"day": "Day 3", "places": ["..."], "activities": ["..."]}}
  ],
  "clothing_advice": {{
    "Day 1": "...",
    "Day 2": "...",
    "Day 3": "..."
  }}
}}
⚠️ Les clés restent en anglais, les valeurs en français. Ne renvoie rien d'autre.
"""
        # OpenAI API call
        completion = openai.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": "Tu es un assistant IA précis et francophone, qui génère uniquement du JSON valide."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
        )

        result = completion.choices[0].message.content.strip()

        # Clean markdown if any
        if result.startswith("```"):
            result = result.strip("`").replace("json", "", 1).strip()

        # Parse JSON
        try:
            parsed = json.loads(result)
        except json.JSONDecodeError:
            raise HTTPException(status_code=500, detail="Le modèle n'a pas renvoyé un JSON valide.")

        return parsed

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
