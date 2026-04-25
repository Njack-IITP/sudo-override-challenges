sudo docker build -t babypwn_image .


sudo docker run -d \
  --name babypwn_cont \
  --restart always \
  --memory="256m" \
  --memory-swap="256m" \
  --cpus=".5" \
  --pids-limit=100 \
  -p 1331:5000 \
  babypwn_image
