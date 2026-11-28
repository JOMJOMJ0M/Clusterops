#simulation of normal load on the system and abnormal loads

from locust import HttpUser, task, between
import random
import dotenv
import os

dotenv.load_dotenv()

API_KEY = os.getenv("LITELLM_LOAD_TEST_KEY")

class InferenceUser(HttpUser):
    host = "http://192.168.49.2:30000"
    wait_time = between(1,5)
    MODELS = ["qwen", "Smol360"]
    
    def send_inference(self, prompt, max_tokens, workload):
        model = random.choice(self.MODELS)

        payload = {
            "model": model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "max_tokens": max_tokens
        }

        self.client.post(
            "/v1/chat/completions",
            json=payload,
            headers={
                "Authorization": f"Bearer {API_KEY}"
            },
            name=f"{model}/{workload}",
            timeout=60
        )
    """ 
    Simulate short, medium, and long inference requests among the three different models
    """
    @task(6)
    def short_inference(self):
        prompt = "say hello in a funny way"
        self.send_inference(prompt, max_tokens=50, workload="short")

    @task(3)    
    def medium_inference(self):
        prompt = "Explain the theory of relativity in simple terms for a 10-year-old."
        self.send_inference(prompt, max_tokens=150, workload="medium")


    @task(1)
    def long_inference(self):
        prompt = "Write a detailed essay on the impact of climate change on global ecosystems, including specific examples and potential solutions."
        self.send_inference(prompt, max_tokens=500, workload="long")
