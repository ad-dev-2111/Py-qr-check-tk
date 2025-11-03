from pyzbar.pyzbar import decode
from PIL import Image

print(decode(Image.open('pasted_image.png')))
