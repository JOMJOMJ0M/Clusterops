import os

import pytest
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv(
    "LITELLM_BASE_URL", "http://localhost:4000"
)

QWEN_URL = os.getenv(
    "QWEN_BASE_URL", "http://localhost:8000"
)

SMOL_URL = os.getenv(
    "SMOL_BASE_URL", "http://localhost:8002"
)

API_KEY = os.environ["LITELLM_LOAD_TEST_KEY"]

MODELS = ["qwen", "Smol360"]

HEADERS = {
    "Authorization": f"Bearer {API_KEY}"
}

TIMEOUT = 30


# SERVICE HEALTH

def test_gateway_health():
    response = requests.get(
        f"{BASE_URL}/health/liveliness",
        timeout=5
    )

    assert response.status_code == 200


@pytest.mark.parametrize("url", [QWEN_URL, SMOL_URL])
def test_vllm_health(url):
    response = requests.get(
        f"{url}/health",
        timeout=5
    )

    assert response.status_code == 200


# MODEL AVAILABILITY

def test_model_availability():
    response = requests.get(
        f"{BASE_URL}/v1/models",
        headers=HEADERS,
        timeout=5
    )

    assert response.status_code == 200

    available_models = [
        model["id"]
        for model in response.json()["data"]
    ]

    for model in MODELS:
        assert model in available_models


# INFERENCE

@pytest.mark.parametrize("model", MODELS)
def test_inference(model):
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": "Say hello."
            }
        ],
        "max_tokens": 32,
        "temperature": 0
    }

    response = requests.post(
        f"{BASE_URL}/v1/chat/completions",
        json=payload,
        headers=HEADERS,
        timeout=TIMEOUT
    )

    assert response.status_code == 200

    data = response.json()

    assert "choices" in data
    assert len(data["choices"]) > 0

    content = data["choices"][0]["message"]["content"]

    assert isinstance(content, str)
    assert content.strip() != ""

    assert data["usage"]["completion_tokens"] > 0


# AUTHENTICATION

def test_invalid_api_key():
    response = requests.post(
        f"{BASE_URL}/v1/chat/completions",
        headers={
            "Authorization": "Bearer invalid-key"
        },
        json={
            "model": "qwen",
            "messages": [
                {"role": "user", "content": "Hello"}
            ],
            "max_tokens": 8
        },
        timeout=TIMEOUT
    )

    assert response.status_code == 401


# INVALID MODEL

def test_invalid_model():
    response = requests.post(
        f"{BASE_URL}/v1/chat/completions",
        headers=HEADERS,
        json={
            "model": "nonexistent-model",
            "messages": [
                {"role": "user", "content": "Hello"}
            ],
            "max_tokens": 8
        },
        timeout=TIMEOUT
    )

    assert response.status_code in [400, 403, 404]


# MODEL PERMISSIONS

def test_unauthorized_model():
    restricted_model = os.getenv("RESTRICTED_MODEL")

    if not restricted_model:
        pytest.skip("No restricted model configured")

    response = requests.post(
        f"{BASE_URL}/v1/chat/completions",
        headers=HEADERS,
        json={
            "model": restricted_model,
            "messages": [
                {"role": "user", "content": "Hello"}
            ],
            "max_tokens": 1
        },
        timeout=TIMEOUT
    )

    assert response.status_code in [401, 403]


# METRICS

@pytest.mark.parametrize(
    "url", [BASE_URL, QWEN_URL, SMOL_URL]
)
def test_metrics_endpoint(url):
    response = requests.get(
        f"{url}/metrics",
        timeout=5
    )

    assert response.status_code == 200
    assert "# TYPE" in response.text