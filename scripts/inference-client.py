# testing inference requests 
# can test both models from the command line by passing the 
# models name as an argument

import os
from urllib import response
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

api_key = os.getenv("LITELLM_MASTER_KEY")

client = OpenAI(
    base_url="http://localhost:4000",
    api_key=api_key,
)

#models = ["qwen", "Smol360"]
def inference(prompt, model="qwen"):
    response = client.chat.completions.create(
        model= model,
        messages=[{"role": "user", "content": prompt}],
    )
    return {
        "model": model,
        "prompt": prompt,
        "response": response.choices[0].message.content,
    }

if __name__ == "__main__":
    
    print(inference("say hello in a funny way"))