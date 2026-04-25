data = ""

with open("vehicle_diag.log") as f:
    for line in f:
        if "321#" in line:
            data += line.split("321#")[1].strip()

data = data.rstrip("0")
print(bytes.fromhex(data).decode())
