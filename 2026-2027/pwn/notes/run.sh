sudo docker build -t notes_image .


sudo docker run -d \
  --name notes_cont \
  --restart always \
  --memory="256m" \
  --memory-swap="256m" \
  --cpus=".5" \
  --pids-limit=100 \
  -p 1334:5000 \
  notes_image
