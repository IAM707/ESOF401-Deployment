# ESOF401 – Deploy and Observe

A small Celsius-to-Fahrenheit API for learning deployment and monitoring.

## Run locally

Install requirements with `python -m pip install -r requirements.txt`, run `python -m unittest discover -s tests -v`, then `python app.py`.

## Run with Docker

Stop the local Flask server first. Run `docker compose up --build -d` and `docker compose ps`.

- http://localhost:8000/health
- http://localhost:8000/convert?celsius=25
- http://localhost:8000/convert?celsius=abc (400)
- http://localhost:8000/fail (intentional 500)
- http://localhost:8000/metrics
- http://localhost:9090/targets (Prometheus)
- http://localhost:3000 (Grafana; initial local login admin/admin, change password)

Generate requests using the endpoints, then inspect `docker compose logs app`. In Grafana Explore select Prometheus and query `sum by (status) (api_requests_total)` or `histogram_quantile(0.95, sum by (le) (rate(api_request_duration_seconds_bucket[5m])))`.

Stop with `docker compose down`.

## Architecture

```mermaid
flowchart LR
  User --> Flask
  Flask --> Logs[Container logs]
  Prometheus -->|Scrape metrics| Flask
  Grafana -->|Query| Prometheus
  GitHubActions -->|Test and build| DockerImage
  DockerImage --> Flask
```

Docker packages the app; GitHub Actions tests and performs a temporary CI container deployment; Prometheus collects metrics; Grafana visualizes them. No persistent remote deployment is configured. Flask development server and simulated failure endpoint are for local demonstration only.

## Evidence and limitations

Capture actual test output, CI run, Docker containers, API responses, JSON logs, Prometheus target and Grafana queries. Do not claim success until verified. Compare Docker with Podman, GitHub Actions with GitLab CI, and Prometheus with other monitoring systems. AI assisted in generating this starter; review and adapt configurations yourself and disclose assistance in the report. Centralized logging (Loki) and a report are not included.
