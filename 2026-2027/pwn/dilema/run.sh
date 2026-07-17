sudo docker build -t dilema_image .


sudo docker run -d \
  --name dilema_cont \
  --restart always \
  --memory="256m" \
  --memory-swap="256m" \
  --cpus=".5" \
  --pids-limit=100 \
  -p 1332:5000 \
  dilema_image
