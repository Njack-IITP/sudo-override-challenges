Decode the file using basic steganography. Extract the LSB of all the pixels in the image.

```
from PIL import Image

def decode_lsb(image_path):
    img = Image.open(image_path)
    pixels = img.load()
    width, height = img.size

    binary_data = []
    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y][:3]  # Get RGB values (ignoring alpha if present)
            binary_data.append(r & 1)  # Extract LSB from Red
            binary_data.append(g & 1)  # Extract LSB from Green
            binary_data.append(b & 1)  # Extract LSB from Blue

    # Here we will convert the binary lists into bytes.
    message = []
    for i in range(0, len(binary_data), 8):
        byte = binary_data[i:i+8]
        if len(byte) < 8:
            break  # Incomplete byte
        char = int(''.join(map(str, byte)), 2)
        if char == 0:  # Null terminator (optional)
            break
        message.append(chr(char))

    return ''.join(message)

image_path = "final_NJACK.png"
hidden_message = decode_lsb(image_path)
print("Hidden Message:", hidden_message)
```
