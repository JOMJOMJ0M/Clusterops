# ClusterOps

A local GPU-accelerated AI infrastructure platform for serving,
routing, monitoring, and load testing large language models with LiteLLM.


<img width="2557" height="1336" alt="image" src="https://github.com/user-attachments/assets/50c7eb21-e8e0-42c9-9ed6-b4dc431cd033" />
(Grafana dashboards)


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

---

# Kubernetes Deployment

ClusterOps Mini also supports a Kubernetes-based deployment using Minikube. This extends the original Docker Compose implementation to support container orchestration, GPU scheduling, GPU sharing, persistent storage, service discovery, and infrastructure-level observability.

## Additional Technology Stack

- Kubernetes - Container orchestration and workload scheduling
- Minikube - Local Kubernetes cluster
- kubectl - Kubernetes command-line interface
- NVIDIA Kubernetes Device Plugin - GPU resource allocation
- NVIDIA GPU Time-Slicing - Shared GPU access across inference workloads
- DCGM Exporter - GPU hardware metrics
- kube-state-metrics - Kubernetes resource state metrics

## Additional Prerequisites

| Dependency | Version |
|---|---|
| Minikube | 1.39.0 |
| Kubernetes | 1.37.0 |
| NVIDIA Device Plugin | 0.20.0 |
| kubectl | Compatible with Kubernetes API server |

The Kubernetes deployment uses the Docker driver and NVIDIA Container Toolkit configured in the original setup.

## Kubernetes Architecture

```text
                         Host Machine
                              |
                    Kubernetes API Server
                              |
                  Minikube Control Plane
                              |
    +---------------------------------------------------+
    |                  Minikube Node                    |
    |                                                   |
    |                  Inference Stack                  |
    |                                                   |
    |  Client --> LiteLLM Service :30000                 |
    |                    |                              |
    |                LiteLLM Pod                        |
    |               /     |     \                       |
    |              /      |      \                      |
    |       Qwen Service  DB    Smol360 Service          |
    |            |        |          |                  |
    |        vLLM Pod  PostgreSQL  vLLM Pod              |
    |            |        PVC        |                  |
    |            +---------+---------+                  |
    |                      |                            |
    |           NVIDIA GPU Device Plugin                |
    |                  Time-Slicing                     |
    |                      |                            |
    |               RTX 3060 Ti 8 GB                    |
    |                                                   |
    |                   Metrics Stack                   |
    |                                                   |
    |  DCGM Exporter -----------+                        |
    |  kube-state-metrics ------+                        |
    |  Kubernetes API ----------+--> Prometheus          |
    |  LiteLLM Metrics ---------+        |               |
    |  vLLM Metrics ------------+       PVC              |
    |                                   |               |
    |                                Grafana            |
    |                                   |               |
    |                                  PVC              |
    +---------------------------------------------------+
```

The current implementation uses a single-node Kubernetes cluster containing the control plane, inference workloads, database, and monitoring infrastructure.

## Kubernetes Setup

All commands are executed from the project root unless otherwise specified.

### 1. Stop the Docker Compose stack

Stop the original Docker inference and monitoring containers before starting Kubernetes to avoid resource contention.

```bash
docker compose -f Docker/docker-compose-inference.yaml down
docker compose -f Docker/docker-compose-metrics.yaml down
```

Verify that the containers have stopped:

```bash
docker ps
nvidia-smi
```

### 2. Start Minikube

Start Minikube with Docker and NVIDIA GPU support:

```bash
minikube start \
    --driver=docker \
    --container-runtime=docker \
    --gpus=all
```

Verify that the cluster is running:

```bash
minikube status
kubectl get nodes
kubectl get pods -A
```

Inspect the available node resources:

```bash
kubectl describe node minikube
```

Retrieve the cluster IP address:

```bash
minikube ip
```

### 3. Configure Kubernetes Secrets

The Kubernetes deployment uses Secrets to provide sensitive environment variables to application containers.

The inference environment variables are stored locally in:

```text
Docker/.env
```

Required environment variables include:

```dotenv
LITELLM_MASTER_KEY=
LITELLM_LOAD_TEST_KEY=
POSTGRES_USER=
POSTGRES_PASSWORD=
POSTGRES_DB=
HF_TOKEN=
OPENAI_API_KEY=
```

Hugging Face and OpenAI API keys are optional depending on the configured models.

Generate the inference Secret:

```bash
kubectl create secret generic clusterops-secrets \
    --from-env-file=Docker/.env \
    --dry-run=client -o yaml \
    > K8/Inference/secrets.yaml
```

The PostgreSQL credentials and LiteLLM master key must be configured before deployment. The load-testing virtual key can be generated after LiteLLM is running.

Configure Grafana credentials in:

```text
K8/Metrics/secrets.yaml
```

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: metrics-secrets
type: Opaque
stringData:
  GF_SECURITY_ADMIN_USER: "admin"
  GF_SECURITY_ADMIN_PASSWORD: "your-password"
```

Do not commit environment files or populated Kubernetes Secrets to GitHub.

Add the following entries to `.gitignore`:

```gitignore
.env
K8/Inference/secrets.yaml
K8/Metrics/secrets.yaml
```

### 4. Configure NVIDIA GPU Time-Slicing

By default, the NVIDIA device plugin advertises one allocatable GPU resource for each physical GPU.

The RTX 3060 Ti contains one physical GPU, meaning Kubernetes normally allows only one workload requesting `nvidia.com/gpu: 1` to be scheduled at a time.

GPU time-slicing allows multiple inference workloads to share the same physical GPU.

The configuration is located in:

```text
K8/Infrastructure/gpu-sharing.yaml
```

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: nvidia-device-plugin-config
  namespace: kube-system
data:
  config.yaml: |
    version: v1
    sharing:
      timeSlicing:
        renameByDefault: false
        failRequestsGreaterThanOne: true
        resources:
          - name: nvidia.com/gpu
            replicas: 2
```

Verify that the NVIDIA device plugin is running:

```bash
kubectl get daemonsets -n kube-system
```

If inference workloads are already running, scale them down before reconfiguring the device plugin:

```bash
kubectl scale deployment/vllm --replicas=0
kubectl scale deployment/vllm-smol360 --replicas=0
```

Wait until both inference pods have terminated.

Apply the GPU sharing configuration:

```bash
kubectl apply -f K8/Infrastructure/gpu-sharing.yaml
```

Patch the existing NVIDIA device plugin DaemonSet:

```bash
kubectl patch daemonset nvidia-device-plugin-daemonset \
    -n kube-system --type=strategic -p '
spec:
  template:
    spec:
      containers:
        - name: nvidia-device-plugin-ctr
          env:
            - name: CONFIG_FILE
              value: /config/config.yaml
          volumeMounts:
            - name: gpu-sharing-config
              mountPath: /config
              readOnly: true
      volumes:
        - name: gpu-sharing-config
          configMap:
            name: nvidia-device-plugin-config
'
```

Wait for the device plugin to restart:

```bash
kubectl rollout status \
    daemonset/nvidia-device-plugin-daemonset \
    -n kube-system
```

Verify the advertised GPU resources:

```bash
kubectl get node minikube \
    -o jsonpath='{.status.allocatable.nvidia\.com/gpu}{"\n"}'
```

Expected output:

```text
2
```

Both vLLM workloads can now request one GPU allocation while sharing the same physical GPU.

GPU time-slicing does not create additional physical GPUs or provide VRAM isolation. Both inference engines compete for the same GPU memory and compute resources.

### 5. Deploy the Inference Stack

Apply the inference manifests:

```bash
kubectl apply -f K8/Inference/
```

Verify the deployments:

```bash
kubectl rollout status statefulset/postgres
kubectl rollout status deployment/vllm
kubectl rollout status deployment/vllm-smol360
kubectl rollout status deployment/litellm
```

Verify the pods and services:

```bash
kubectl get pods
kubectl get deployments
kubectl get statefulsets
kubectl get services
kubectl get pvc
```

Both vLLM deployments should have one replica when GPU sharing is enabled.

### 6. Deploy the Metrics Stack

Apply the monitoring manifests:

```bash
kubectl apply -f K8/Metrics/
```

Verify the deployments:

```bash
kubectl rollout status deployment/prometheus
kubectl rollout status deployment/grafana
kubectl rollout status deployment/kube-state-metrics
kubectl rollout status daemonset/dcgm-exporter
```

Verify that all workloads are running:

```bash
kubectl get pods
```

## Kubernetes Container Images

| Image | Purpose |
|---|---|
| `vllm/vllm-openai:latest` | LLM inference |
| `docker.litellm.ai/berriai/litellm:latest` | API proxy |
| `postgres:16` | Database |
| `prom/prometheus:latest` | Metrics collection |
| `grafana/grafana:latest` | Monitoring dashboards |
| `nvcr.io/nvidia/k8s-device-plugin` | GPU resource allocation |
| `nvcr.io/nvidia/k8s/dcgm-exporter` | GPU hardware metrics |
| `registry.k8s.io/kube-state-metrics/kube-state-metrics` | Kubernetes resource metrics |

The Kubernetes manifests define the container images and configured image tags.

## Inference Models

| Model Alias | Hugging Face Model |
|---|---|
| `qwen` | Qwen/Qwen2.5-0.5B-Instruct |
| `Smol360` | HuggingFaceTB/SmolLM2-360M-Instruct |

Each model runs in an independent vLLM Deployment with its own Kubernetes Service and persistent model cache.

LiteLLM routes requests to the appropriate inference engine based on the requested model alias.

### Inference Parameters

| Parameter | Configuration |
|---|---|
| Maximum model context length | 1024 tokens |
| Maximum concurrent sequences | 8 |
| GPU allocations per container | 1 |
| GPU memory utilization | Configurable |
| Execution mode | Eager |
| Replicas per model | 1 |

GPU memory utilization can be adjusted to evaluate the trade-offs between KV cache capacity, inference throughput, and GPU memory contention.

## Kubernetes Service Endpoints

The following IP address was assigned to Minikube during development:

```text
192.168.49.2
```

Use `minikube ip` to verify the current address.

### External Endpoints

| Service | Address |
|---|---|
| LiteLLM API | http://192.168.49.2:30000 |
| LiteLLM Admin UI | http://192.168.49.2:30000/ui |
| Grafana | http://192.168.49.2:30001 |
| Prometheus | http://192.168.49.2:30002 |
| Prometheus Targets | http://192.168.49.2:30002/targets |
| Locust | http://localhost:8089 |

### Internal Endpoints

| Service | Address |
|---|---|
| vLLM - Qwen | `http://vllm:8000` |
| vLLM - Smol360 | `http://vllm-smol360:8000` |
| LiteLLM | `http://litellm:4000` |
| PostgreSQL | `db:5432` |
| Prometheus | `http://prometheus:9090` |
| Grafana | `http://grafana:3000` |
| DCGM Exporter | `http://dcgm-exporter:9400` |
| kube-state-metrics | `http://kube-state-metrics:8080` |
| Kubernetes API Server | `https://kubernetes.default.svc:443` |

Internal services communicate using Kubernetes DNS-based service discovery.

## Kubernetes Persistent Storage

PersistentVolumeClaims are used to preserve application data across pod replacements and cluster restarts.

| Persistent Storage | Purpose |
|---|---|
| `qwen-cache` | Downloaded Qwen model files |
| `smol360-cache` | Downloaded Smol360 model files |
| PostgreSQL StatefulSet volume | LiteLLM database and virtual keys |
| `prometheus-data` | Historical time-series metrics |
| `grafana-data` | Grafana configuration and dashboards |

Verify persistent storage:

```bash
kubectl get pv
kubectl get pvc
```

Docker volumes and Kubernetes persistent volumes are separate storage environments. Data from the Docker deployment is not automatically migrated into Kubernetes.

## Prometheus Metrics Collection

Prometheus collects application, hardware, and Kubernetes metrics.

| Scrape Job | Target | Purpose |
|---|---|---|
| Prometheus | `localhost:9090` | Monitoring system metrics |
| LiteLLM | `litellm:4000` | API gateway metrics |
| vLLM | `vllm:8000` | Qwen inference metrics |
| vLLM Smol360 | `vllm-smol360:8000` | Smol360 inference metrics |
| DCGM Exporter | `dcgm-exporter:9400` | GPU hardware metrics |
| kube-state-metrics | `kube-state-metrics:8080` | Kubernetes object state |
| Kubernetes API Server | `kubernetes.default.svc:443` | Control plane metrics |

Prometheus uses a Kubernetes ServiceAccount and RBAC permissions to access authenticated Kubernetes API metrics.

The Prometheus configuration is stored in:

```text
K8/Metrics/configmaps.yaml
```

After modifying the configuration:

```bash
kubectl apply -f K8/Metrics/configmaps.yaml
kubectl rollout restart deployment/prometheus
kubectl rollout status deployment/prometheus
```

Verify the scrape targets:

http://192.168.49.2:30002/targets

The PromQL query below returns the availability of each configured target:

```promql
up
```

## Grafana Dashboards

The Kubernetes monitoring stack uses three dedicated Grafana dashboards.

### 1. Inference Performance Dashboard

Monitors GPU hardware utilization and inference engine performance.

Metrics include:

- GPU utilization
- VRAM utilization
- GPU temperature
- GPU power consumption
- Input token throughput
- Output token throughput
- Running inference requests
- Waiting inference requests
- KV cache utilization
- Time to first token (TTFT)
- Inter-token latency
- End-to-end inference latency
- Request queue waiting time

The dashboard supports comparisons between Qwen and Smol360 while both inference engines share the physical GPU.

### 2. Kubernetes Control Plane Dashboard

Monitors Kubernetes infrastructure health, resource allocation, and API server performance.

Metrics include:

- Node readiness
- Running and pending pods
- Pod readiness
- Container restarts
- GPU resource capacity
- Allocatable GPU resources
- GPU requests by pod
- Deployment replica availability
- PersistentVolumeClaim status
- API server request throughput
- API server latency
- API server errors
- Prometheus scrape target availability

### 3. LiteLLM Gateway Dashboard

Monitors API gateway performance and inference request behavior.

Metrics include:

- Request throughput
- Total request volume
- Request throughput by model
- Failed requests
- Error percentage
- P50 response latency
- P95 response latency
- P99 response latency
- Request distribution by model

### Dashboard Imports

Grafana dashboard JSON configurations can be stored in:

```text
K8/Metrics/dashboards/
├── clusterops-performance.json
├── clusterops-kubernetes.json
└── clusterops-litellm.json
```

To import the dashboards:

1. Open Grafana at http://192.168.49.2:30001.
2. Navigate to Dashboards.
3. Select New and Import.
4. Upload the dashboard JSON file.
5. Select Prometheus as the data source.
6. Import the dashboard.

Some panels may require metric name or label adjustments depending on the installed software versions.

Automatic dashboard provisioning is planned as a future improvement.

## Kubernetes Load Testing

The Kubernetes deployment uses the same Locust testing framework as the Docker deployment.

Activate the Python virtual environment:

```bash
source .venv/bin/activate
```

Create a valid LiteLLM virtual key with access to both local models.

Configure the load-testing key in:

```text
Docker/.env
```

```dotenv
LITELLM_LOAD_TEST_KEY=your-virtual-key
```

The Locust script loads the environment variables using:

```python
dotenv.load_dotenv("Docker/.env")
```

### Start Locust

```bash
locust -f scripts/tests/locustfile.py \
    --host=http://192.168.49.2:30000
```

Open the Locust dashboard at http://localhost:8089.

### Workload Simulation

The load-testing script simulates heterogeneous inference workloads with different request complexities.

| Workload | Task Weight | Probability | Maximum Output Tokens |
|---|---:|---:|---:|
| Short inference | 6 | 60% | 50 |
| Medium inference | 3 | 30% | 150 |
| Long inference | 1 | 10% | 500 |

Each request randomly selects one of the two inference models with equal probability.

User think time follows a uniform distribution between one and five seconds.

Locust generates closed-loop workloads, where simulated users wait for a task to complete before issuing another request.

### Headless Load Testing

Locust can also execute experiments without the web interface.

```bash
mkdir -p results

locust -f scripts/tests/locustfile.py \
    --host=http://192.168.49.2:30000 \
    --headless \
    -u 5 \
    -r 1 \
    -t 5m \
    --csv results/load_5_users \
    --csv-full-history
```

| Argument | Purpose |
|---|---|
| `-u` | Number of simulated users |
| `-r` | User spawn rate |
| `-t` | Experiment duration |
| `--headless` | Run without the web interface |
| `--csv` | Export experiment statistics |
| `--csv-full-history` | Export detailed statistics history |



## Kubernetes Troubleshooting

### Insufficient GPU Resources

```text
FailedScheduling: Insufficient nvidia.com/gpu
```

Kubernetes GPU resource allocation is independent of physical GPU utilization.

Inspect the node resources:

```bash
kubectl describe node minikube
nvidia-smi
```

Verify that GPU time-slicing is configured correctly before deploying multiple GPU workloads.

### vLLM Environment Variable Collision

Kubernetes may automatically inject Service-related environment variables that conflict with vLLM's internal configuration.

```text
ValueError: VLLM_PORT appears to be a URI
```

Disable automatic Service environment variable injection within both vLLM Deployment pod specifications:

```yaml
spec:
  template:
    spec:
      enableServiceLinks: false
```

Kubernetes DNS-based service discovery remains available.

### Prometheus DNS Resolution Failure

Docker container names may differ from Kubernetes Service names.

For example, the original Docker hostname:

```text
vllm-container:8000
```

Must be replaced with the Kubernetes Service hostname:

```text
vllm:8000
```

Inspect the active Prometheus configuration:

```bash
kubectl exec deployment/prometheus -- \
    cat /etc/prometheus/prometheus.yml
```

### LiteLLM Authentication Failure

```text
401 Unauthorized
```

Verify that the Locust script loads the correct environment file and that the virtual key exists in the active LiteLLM PostgreSQL database.

Docker and Kubernetes PostgreSQL databases do not automatically share virtual keys.

### Pod Failures

Inspect the current pod state:

```bash
kubectl get pods
```

Inspect pod events:

```bash
kubectl describe pod <pod-name>
```

Inspect container logs:

```bash
kubectl logs <pod-name>
```

Inspect logs from a previously failed container:

```bash
kubectl logs <pod-name> --previous
```

## Extended Project Structure

The following structure extends the original Docker-based project organization.

```text
llm-stack/
├── Docker/
│   ├── docker-compose-inference.yaml
│   ├── docker-compose-metrics.yaml
│   ├── litellm_config.yaml
│   ├── prometheus.yml
│   └── .env
├── K8/
│   ├── Infrastructure/
│   │   └── gpu-sharing.yaml
│   ├── Inference/
│   │   ├── configmaps.yaml
│   │   ├── secrets.yaml
│   │   ├── storage.yaml
│   │   ├── postgres.yaml
│   │   ├── vllm.yaml
│   │   └── litellm.yaml
│   └── Metrics/
│       ├── configmaps.yaml
│       ├── secrets.yaml
│       ├── storage.yaml
│       ├── rbac.yaml
│       ├── prometheus.yaml
│       ├── grafana.yaml
│       ├── kube-state-metrics.yaml
│       ├── dcgm-exporter.yaml
│       └── dashboards/
│           ├── clusterops-performance.json
│           ├── clusterops-kubernetes.json
│           └── clusterops-litellm.json
├── scripts/
│   ├── check.py
│   ├── inference-client.py
│   └── tests/
│       ├── smoke-test.py
│       └── locustfile.py
├── results/
├── requirements.txt
├── .gitignore
└── README.md
```

Environment files and populated Secrets are maintained locally and excluded from version control. The results directory is created when running headless performance experiments.

## Managing the Kubernetes Stack

### Restart a Deployment

```bash
kubectl rollout restart deployment/vllm
kubectl rollout status deployment/vllm
```

### Restart a StatefulSet

```bash
kubectl rollout restart statefulset/postgres
```

### Restart a DaemonSet

```bash
kubectl rollout restart daemonset/dcgm-exporter -n default
```

### Temporarily Stop Inference

```bash
kubectl scale deployment/vllm \
    deployment/vllm-smol360 \
    --replicas=0
```

This releases inference GPU resources while allowing the monitoring infrastructure to continue running.

### Resume Inference

```bash
kubectl scale deployment/vllm \
    deployment/vllm-smol360 \
    --replicas=1
```

### Monitor GPU Resources

```bash
watch -n 1 nvidia-smi
```

### Stop the Kubernetes Cluster

```bash
minikube stop
```

Stopping Minikube preserves the existing cluster configuration and persistent application data.

### Resume the Kubernetes Cluster

```bash
minikube start
kubectl get pods -w
```
## Future Work

- [ ] **Automated Deployment** - Develop an idempotent deployment script that automates cluster initialization, Secret generation, GPU configuration, Kubernetes workload deployment, and service readiness verification.
- [ ] **Grafana Dashboard Provisioning** - Automatically provision the three existing Grafana dashboards during deployment, eliminating manual JSON imports.
- [ ] **NVIDIA Run:AI Integration** - Integrate inference workloads with a Run:AI-enabled Kubernetes cluster to explore GPU scheduling, resource sharing, workload prioritization, and resource quotas.
Do not use `minikube delete` unless intentionally removing the existing cluster and its associated local storage.
