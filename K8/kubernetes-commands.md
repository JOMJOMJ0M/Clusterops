## initial check
nvidia-smi
docker info
nvidia-ctk --version



## start kubernetes cluster

minikube start \
  --driver=docker \
  --container-runtime=docker \
  --gpus=all


## cluster verification
minikube status
kubectl cluster-info
kubectl get nodes -o wide
kubectl get pods -A

