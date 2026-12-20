# DataPulse sample-only public demo

This free-tier deployment demonstrates the existing CSV profiling, SQLite ingestion and SQLGlot-protected read-only queries using the repository's small sample CSV. The original Streamlit dashboard and CLI remain unchanged. No visitor uploads are accepted. Only preset queries can execute on the shared fixture, and no LLM API is used.

```sh
docker build -f Dockerfile.demo -t datapulse-demo .
docker run --rm -p 10000:10000 datapulse-demo
```
Open http://localhost:10000 to inspect sample profiles and run query presets. Deploy the `deployment-demo` branch with the Render Blueprint, verify the $0 estimate, and use a Free instance only. Docker build, Streamlit UI, and live endpoint checks remain to be performed. 
