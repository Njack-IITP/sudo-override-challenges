sudo docker build -t archivist_image .


sudo docker run -d \
  --name archivist_cont \
  --restart always \
  --memory="256m" \
  --memory-swap="256m" \
  --cpus=".5" \
  --pids-limit=100 \
  -p 1330:5000 \
  archivist_image
