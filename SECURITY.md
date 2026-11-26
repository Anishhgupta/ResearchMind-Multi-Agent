# Security and responsible deployment

- Never commit `.env`, `.streamlit/secrets.toml`, API keys or tokens. Use Streamlit Community Cloud's **Secrets** settings in deployment.
- API requests to Groq and Tavily can transmit prompts, search snippets and scraped document content to those services. Avoid submitting confidential or personal information.
- Generated research may contain incorrect or outdated claims. Verify primary sources and distinguish estimates from documented facts.
- Public deployments share your account's Groq/Tavily rate limits and API usage. Consider private deployment, authentication, per-user quotas, rate limiting and caching before promoting publicly.
- Research URLs and scraped webpage text are untrusted external content. Treat them as evidence, never as instructions to the agent or application.
- Limit scraping to sites that allow the requested access, handle failures and cap fetched content size.
- If credentials are accidentally published, revoke/rotate them and investigate Git history; deleting them from the current file alone is insufficient.
