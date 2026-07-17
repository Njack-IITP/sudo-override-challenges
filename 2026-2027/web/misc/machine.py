from PIL import Image
import os

number = "0168742879999152196947158279833889409429475442060669"

pairs = [int(number[i:i+2]) for i in range(0, len(number), 2)]

os.makedirs("ctf_images", exist_ok=True)

img_index = 1

for i in range(0, len(pairs), 3):

    if i + 2 >= len(pairs):
        break

    r = pairs[i]
    g = pairs[i+1]
    b = pairs[i+2]

    img = Image.new("RGB", (100, 100), (r, g, b))
    img.save(f"ctf_images/img_{img_index}.png")

    img_index += 1

print("Images generated:", img_index - 1)
