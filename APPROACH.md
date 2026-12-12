# SHL assessment recommender

I started with a FastAPI health check and a chat route that returned a fixed reply. Then I tried looking up a named test, asking a clarification question, and comparing two titles. Looking up a test by name worked. The step I missed was connecting a recruiter’s description of a job to the skills in an assessment.

## Catalog and conversation

The service loads all 377 records from the supplied JSON at startup. Search looks for complete catalog titles in the latest user message. It returns the first five matches in catalog order, with each assessment’s original URL and test type codes. For comparisons it shows both catalog descriptions. The server stores no conversation state.

On the first unmatched request, the service asks for the role and skills. It can call the configured chat model to word that question. The next search still expects a catalog title, even when the user answers the question with a role and skills. Earlier messages are used to count user turns, but the search does not carry their constraints forward.

## Prompts and AI tools

I used OpenAI Codex to write the API, split the catalog and conversation logic into modules, and exercise the endpoints. Two excerpts from the initial coding prompt were “Complete GET /health so it returns HTTP 200 with {"status": "ok"}” and “Verify the health endpoint and check that a valid chat request returns the placeholder response.”

The clarification system prompt is “Ask one short question about the role and skills the recruiter wants to assess.” It receives the latest user message. If credentials are unavailable or the call fails, the service uses a fixed question. The model plays no part in ranking the catalog.

## Evaluation

Three of six local endpoint tests passed with live model calls disabled. Health, lookup by full title, and comparison by full titles passed. The other cases showed where the approach breaks down.

- After clarification, “A mid-level Java developer with stakeholder skills” produced an empty shortlist.
- “Keep that and add a personality assessment” dropped the previously selected Java test.
- “What is the difference between OPQ and GSA?” prompted a request for two titles instead of a comparison.

These tests cover specific conversations. Recall@5 on the SHL traces remains unmeasured.

## Run locally

```sh
python -m pip install -r requirements.txt
python -m uvicorn main:app
```

Run the checks with `python -m unittest discover -s tests -v`. For model access, set `OPENAI_API_KEY` and `OPENAI_BASE_URL` together. Local runs can also read `api_key` and `base_url` from `llm_api.json` in the project root. The Docker image reads credentials from the environment.
