BLOOM DEPLOYMENT PACKAGE

This folder is a clean copy for GitHub + Streamlit Community Cloud.
It does not include your local SQLite database, .env file, migration script,
or virtual environment.

Files:
- streamlit_app.py: Bloom cloud app. Reads local .env during local development
  and Streamlit Community Cloud app secrets when deployed.
- requirements.txt: Python dependencies.
- .streamlit/config.toml: light pastel theme.
- .gitignore: excludes credentials and local database files.

Before deploying, add these two values in Streamlit Community Cloud -> Advanced settings -> Secrets:
SUPABASE_URL = "your Supabase project URL"
SUPABASE_KEY = "your Supabase publishable key"

Never commit .env, secrets.toml, a database file, or Supabase secret/service_role keys.
