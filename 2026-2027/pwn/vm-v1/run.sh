sudo docker build -t vm_image .


sudo docker run -d \
  --name vm_cont \
  --restart always \
  --memory="256m" \
  --memory-swap="256m" \
  --cpus=".5" \
  --pids-limit=100 \
  -p 1335:5000 \
  vm_image
