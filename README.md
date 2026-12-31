# First Trace

A LangGraph agent that performs first-response incident investigation from alerts using logs, metrics, and traces

## Architecture

```mermaid
sequenceDiagram
    box User
        participant Discord
    end

    box FullTower(Ubuntu)
        participant Main
        participant SQLite
        participant LangGraph
        participant Ollama
    end

    box OpenTelemetry Demo(Docker)
        participant Grafana
        participant Data as Prometheus / OpenSearch / Jaeger
    end

    Grafana ->> Main: Alert
    Main ->> LangGraph: Alert

    loop Max 5 times
        LangGraph ->> Ollama: Alert + Results
        Ollama ->> LangGraph: What to check
        LangGraph ->> Data: Request
        Data ->> LangGraph: Result
        LangGraph ->> Ollama: Found the cause?
        Ollama ->> LangGraph: Yes / No
    end

    LangGraph ->> Ollama: Alert + Results
    Ollama ->> LangGraph: Report
    LangGraph ->> Main: Report
    Main ->> SQLite: Alert + Report
    Main ->> Discord: Report
```

## Output

- Discord : One channel, one message per alert

```
**[ad] High error rate**
- time: 2026-12-31 09:10
- checks: 2

Cause: What went wrong, in 1-2 sentences

Results:
- Prometheus: Only GetAds is failing
- OpenSearch: Exceptions found in the ad service logs

Next steps:
- What a person should do
```

## Tech Stack

- Python 3.13
    - uv
    - Starlette
    - HTTPX
    - LangGraph
- Ollama
    - gemma4:26b
- SQLite
- Docker
    - OpenTelemetry Demo

## Project Structure

```
first-trace/
├── README.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .python-version
├── .gitignore
├── .env
├── data/
│   └── first_trace.db
└── src/
    └── first_trace/
        ├── __init__.py
        ├── server.py
        ├── config.py
        ├── models.py
        ├── graph.py
        ├── sources/
        │   ├── __init__.py
        │   ├── prometheus.py
        │   ├── opensearch.py
        │   └── jaeger.py
        ├── store.py
        └── notify.py
```
