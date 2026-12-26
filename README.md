# AI Diet & Meal Planner

Give it the food you have and the diet you follow, and it writes complete recipes for you.

This is a REST API built with Python and FastAPI. Three small AI agents each do one job, and a manager agent runs them in order. I built it as a course project on Hyperskill.

## How it works

```mermaid
flowchart LR
    A[Food list + diet] --> B[Inventory agent]
    B -->|usable items| C[Diet agent]
    C -->|allowed items + 5 meal ideas| D[Planner agent]
    D --> E[Complete recipes]
```

| Agent | What it does |
|---|---|
| Inventory | Removes blank or unusable entries from the food list |
| Diet | Keeps the items that fit the diet and suggests five meal ideas |
| Planner | Turns a meal idea into a recipe with ingredients and numbered steps |
| Manager | Runs the other three in order and passes each result to the next |

The agents ask a large language model (LLM) for JSON, and the app checks each answer with Pydantic before using it. If the LLM fails or sends something unusable, the API returns a 502 error that explains why.

## Set up your API key

You need your own API key from an LLM provider with an OpenAI-compatible API, and a model that supports JSON responses.

Copy `.env.example` to a new file called `.env`, then fill in your values without quotes:

```
OPENAI_API_KEY=your-key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

Git and Docker both ignore `.env`, so your key stays out of the repository and the image.

## Run it with Docker

```
docker build -t ai-diet-planner .
docker run --name ai-diet-planner -p 8000:8000 --env-file .env ai-diet-planner:latest
```

Then open http://localhost:8000/docs to try every endpoint in your browser.

To start it again later, remove the old container first with `docker rm -f ai-diet-planner`.

## Run it without Docker

You need Python 3.12 or later. On Windows:

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn main:app --reload
```

On macOS or Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn main:app --reload
```

## Endpoints

| Endpoint | You send | You get |
|---|---|---|
| `GET /` | Nothing | A message that the server is running |
| `POST /inventory` | `items` | The usable items |
| `POST /diet` | `items`, `diet` | The items that fit the diet, and five meal ideas |
| `POST /ask` | `items`, `diet` | The results of both steps above |
| `POST /plan` | `base_recipe` | One complete recipe |
| `POST /recommend` | `items`, `diet`, `recipe_count` (1 to 5, default 5) | Complete recipes |

### Example

Send this to `POST /recommend`:

```json
{
  "items": ["tofu", "bell pepper", "garlic", "oil"],
  "diet": "vegan",
  "recipe_count": 1
}
```

The answer looks like this. The LLM writes the recipes, so yours will differ.

```json
{
  "recipes": [
    {
      "title": "Vegan Garlic Pepper Tofu",
      "ingredients": ["200 g tofu", "1 bell pepper", "2 cloves garlic", "1 tbsp oil"],
      "steps": [
        { "step_number": 1, "instruction": "Cut the tofu into cubes and slice the pepper." },
        { "step_number": 2, "instruction": "Heat the oil and fry the garlic until fragrant." },
        { "step_number": 3, "instruction": "Add the tofu and cook until golden." },
        { "step_number": 4, "instruction": "Add the pepper and cook until tender." }
      ]
    }
  ]
}
```

## Project structure

```
├── agents/
│   ├── inventory_agent.py
│   ├── diet_agent.py
│   ├── planner_agent.py
│   └── manager_agent.py
├── services/
│   └── llm_client.py      # the only place that calls the LLM
├── main.py                # the API endpoints
├── models.py              # the shape of the data
├── logging_config.py      # one log format for the whole app
├── Dockerfile
└── requirements.txt
```

## Limitations

An LLM decides which foods fit a diet, and it can be wrong. Check the ingredients yourself if you have an allergy or a medical diet.
