sudo docker build -t mines_image .


sudo docker run -d \
  --name mines_cont \
  --restart always \
  --memory="256m" \
  --memory-swap="256m" \
  --cpus=".5" \
  --pids-limit=100 \
  -p 1333:5000 \
  mines_image
