# Deploy ResearchMind to Streamlit Community Cloud

## Preparation

1. Keep these four working Python files in the repository root: `app.py`, `pipeline.py`, `agents.py`, `tools.py`.
2. Place the documentation package alongside them.
3. Review `tools.py`: the function `scrape_url` must be compatible with the dependencies in `requirements.txt`. If you import additional third-party packages, add their package names to `requirements.txt`.
4. Check that the root of `agents.py` loads `GROQ_API_KEY`, and your Tavily client in `tools.py` loads `TAVILY_API_KEY` from environment variables. Streamlit's root-level secrets are exposed as environment variables, so no `.env` is required on the host.
5. Test locally: `python -m pip install -r requirements.txt` then `streamlit run app.py`.
6. Confirm no credentials in staged files. `.gitignore` excludes `.env` and `.streamlit/secrets.toml` but does not detect accidentally hard-coded keys.

## GitHub (PowerShell)

From your existing project folder:

```powershell
cd 'D:\Users\meenu\Downloads\MLPROJECTS\GENAI\multi agent system'
git init
git status --short
git add app.py agents.py pipeline.py tools.py requirements.txt .env.example .gitignore README.md DEPLOYMENT.md SECURITY.md docs .streamlit/secrets.toml.example
git diff --cached --name-only
git diff --cached --check
git commit -m "Initial commit: ResearchMind multi-agent research assistant"
git branch -M main
```

Create an **empty** repository at <https://github.com/new> named `ResearchMind-Multi-Agent`, then:

```powershell
git remote add origin https://github.com/Anishhgupta/ResearchMind-Multi-Agent.git
git push -u origin main
```

If `origin` exists, verify with `git remote -v` and use `git remote set-url origin https://github.com/Anishhgupta/ResearchMind-Multi-Agent.git` instead. If Git is already initialized, `git init` is not necessary.

## Deploy

1. Open <https://share.streamlit.io/> and sign in using GitHub.
2. Select **Create app** → **Yup, I have an app** (wording may change).
3. Choose `Anishhgupta/ResearchMind-Multi-Agent`, branch `main`, entrypoint `app.py`.
4. Choose an optional unique app subdomain, such as `researchmind-anish` if available.
5. Open **Advanced settings**. Select Python 3.12 to match development if offered.
6. Paste the following **actual keys** into Streamlit's Secrets field (not into GitHub):

```toml
GROQ_API_KEY = "PASTE_YOUR_REAL_GROQ_KEY_HERE"
TAVILY_API_KEY = "PASTE_YOUR_REAL_TAVILY_KEY_HERE"
```

7. Save and click Deploy. Use application logs if imports, Python versions, secrets, or model calls fail.
8. Test with one simple research query. Check results and usage quotas.
9. Copy your **actual app URL** (for example, `https://researchmind-anish.streamlit.app/` ONLY IF that subdomain was assigned to you).
10. Edit README's Live demo line (or uncomment the badge and replace the URL), then commit and push:

```powershell
git add README.md
git commit -m "Add Streamlit live demo link"
git push
```

You can also paste the live URL into the GitHub repository's **About → Website** field.

## Operational cautions

- Public app visitors use your API credentials and quotas; use protective controls such as authentication and request budgets before promoting widely.
- If the code processes arbitrary URLs, enforce a reasonable size cap, handle bad responses, and restrict unsafe internal/private destinations before making a public scraper available.
- Any request sent to Groq or Tavily may transfer portions of prompts or content to third-party services.
- Daily and minute Groq limits are independent. Catch temporary 429s, but do not endlessly retry a request that consistently exceeds the 8,000 TPM tier budget.

## Troubleshooting

- `ModuleNotFoundError`: add the missing pip package to requirements.
- `GROQ_API_KEY not found`: verify root-level TOML entries in Streamlit app Secrets and restart/reboot the app.
- `Tavily` client errors: check `TAVILY_API_KEY` and quota.
- `429`: provider rate limit; reduce simultaneous use and respect retry timing.
- `413`: a model request is too large; reduce tool context or output budget.
- `tool_use_failed`: model requested invalid tool arguments; confirm tool schemas and descriptions.
- UI shows a report from an older run: clear `st.session_state` as needed or run a fresh query.

Official documentation:
- <https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy>
- <https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management>
- <https://docs.streamlit.io/deploy/streamlit-community-cloud/share-your-app>
