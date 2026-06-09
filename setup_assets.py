import os
import urllib.request
from PIL import Image, ImageDraw

def setup():
    # Create UI dir
    os.makedirs("ui", exist_ok=True)
    
    # Download Tailwind CDN script for offline use
    tailwind_url = "https://cdn.tailwindcss.com"
    print("Downloading Tailwind...")
    req = urllib.request.Request(tailwind_url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as response, open("ui/tailwind.cdn.js", 'wb') as out_file:
        out_file.write(response.read())    
    # Generate 128x128 placeholder icon
    print("Generating placeholder icon...")
    img = Image.new('RGB', (128, 128), color = '#1e1e2e')
    d = ImageDraw.Draw(img)
    d.rectangle([32, 20, 96, 108], outline='#a6e3a1', width=8) # Battery body
    d.rectangle([54, 8, 74, 20], fill='#a6e3a1') # Battery tip
    d.rectangle([40, 60, 88, 100], fill='#a6e3a1') # Charge level
    img.save('icon.png')
    
    print("Done!")

if __name__ == "__main__":
    setup()
