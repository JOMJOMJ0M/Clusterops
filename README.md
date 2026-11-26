# ClusterOps Mini

A local GPU-accelerated AI infrastructure platform for serving,
routing, monitoring, and load testing large language models with LiteLLM.

## Technology Stack

- Docker and Docker Compose - Container orchestration
- NVIDIA Container Toolkit - GPU access for containers
- vLLM - LLM inference
- LiteLLM - API proxy and model routing
- PostgreSQL - Persistent database for LiteLLM
- Prometheus - Metrics collection
- Grafana - Metrics visualization
- Open WebUI - Chat interface (optional)
- Pytest - Smoke testing
- Locust - Load testing
- Python - Client applications and automation

## Development System

| Component | Specification |
|---|---|
| OS | Fedora Linux 44 (KDE Plasma) |
| CPU | Intel Core i5-13600KF |
| GPU | NVIDIA RTX 3060 Ti |
| VRAM | 8 GB GDDR6 |
| Motherboard | ASRock B760 Pro RS WiFi |
| Architecture | x86_64 |
| NVIDIA Driver | 620.73.04 |
| CUDA Driver Support | 13.5 |

## Prerequisites

The following software must be installed on the host machine.
Versions listed are those used during development.

| Dependency | Version |
|---|---|
| Python | 3.14.10 |
| pip | 26.0.1 |
| Docker Engine | 29.10.0 |
| Docker Compose | 5.8.0 |
| NVIDIA Container Toolkit | 1.20.2 |
| Git | 2.56.1 |
| curl | 8.18.0 |

An NVIDIA GPU with compatible drivers is required for local
GPU inference.

## Setup

### 1. Create a Python virtual environment

From the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

To deactivate the environment:

```bash
deactivate
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure NVIDIA Container Toolkit

```bash
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker
```

Verify GPU availability:

```bash
nvidia-smi
```

### 4. Create the Docker network

```bash
docker network create clusteropsnet
```

This shared network allows inference, proxy, database, and
monitoring containers to communicate with one another.

### 5. Configure environment variables

Create a `.env` file in the project root.

```bash
touch .env
```

Configure the API keys, database credentials, and other
environment variables required by the project configuration.

Do not commit `.env` to GitHub.

### 6. Start Docker containers

Start the inference stack:

```bash
docker compose -f docker-compose-inference.yaml up -d
```

Start the monitoring stack:

```bash
docker compose -f docker-compose-metrics.yaml up -d
```

Verify that the containers are running:

```bash
docker ps
```

## Docker Images

| Image | Purpose |
|---|---|
| `vllm/vllm-openai:latest` | LLM inference |
| `docker.litellm.ai/berriai/litellm:latest` | API proxy |
| `postgres:16` | Database |
| `prom/prometheus:latest` | Metrics collection |
| `grafana/grafana:latest` | Monitoring dashboards |
| `ghcr.io/open-webui/open-webui:main` | Optional chat interface |

Docker Compose automatically pulls the images required by
its configuration files.

Open WebUI is optional and is not currently included in
the Docker Compose stack.

## Service Endpoints

| Service | Address |
|---|---|
| vLLM - Model 1 | http://localhost:8000 |
| vLLM - Model 2 | http://localhost:8002 |
| LiteLLM | http://localhost:4000 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3001 |
| PostgreSQL | localhost:5432 |
| Locust | http://localhost:8089 |

Locust is available when load testing is running.

## Persistent Storage

Docker volumes are used to store application data across
container restarts.

| Volume | Purpose |
|---|---|
| `llm-stack_postgres_data` | PostgreSQL data |
| `llm-stack_grafana-data` | Grafana configuration and dashboards |
| `llm-stack_open-webui-data` | Open WebUI data |

## Running Scripts

Activate the virtual environment before running Python scripts:

```bash
source .venv/bin/activate
```

### System Check

```bash
python scripts/check.py
```

### Inference Client

```bash
python scripts/inference-client.py
```

### Smoke Testing

```bash
python -m pytest scripts/tests/smoke-test.py -v
```

### Load Testing

```bash
locust -f scripts/tests/locustfile.py \
    --host=http://localhost:4000
```

Open the Locust dashboard at http://localhost:8089.

## Project Structure

```text
llm-stack/
├── scripts/
│   ├── check.py
│   ├── inference-client.py
│   └── tests/
│       ├── smoke-test.py
│       └── locustfile.py
├── docker-compose-inference.yaml
├── docker-compose-metrics.yaml
├── litellm_config.yaml
├── prometheus.yml
├── docker-commands.md
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## Stopping the Stack

```bash
docker compose -f docker-compose-metrics.yaml down
docker compose -f docker-compose-inference.yaml down
```