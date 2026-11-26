import docker
import openai

client = docker.from_env()          # connects to the Docker daemon through /var/run/docker.sock
running = client.containers.list()  # list of Container objects, same as `docker ps`

print("openai version:", openai.__version__)
print("running containers:", [c.name for c in running])   # e.g. ['litellm', 'vllm']