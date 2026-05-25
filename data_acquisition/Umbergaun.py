import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from tqdm import tqdm

# =========================
# CONFIG
# =========================
BASE_URL = "https://wi-dataset.s3.ap-south-1.amazonaws.com/IN-UMBERGAUM-LP-24-09-2025-VU0003/images/"
OUTPUT_DIR = "downloaded_images_v3"

IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# =========================
# FETCH FILE LIST
# =========================
print("Fetching file list...")
response = requests.get(BASE_URL)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

links = [
    link.get("href")
    for link in soup.find_all("a")
    if link.get("href") and link.get("href").lower().endswith(IMAGE_EXTENSIONS)
]

print(f"Found {len(links)} images")

# =========================
# DOWNLOAD FILES
# =========================
for filename in tqdm(links, desc="Downloading images"):
    file_url = urljoin(BASE_URL, filename)
    output_path = os.path.join(OUTPUT_DIR, filename)

    if os.path.exists(output_path):
        continue  # Skip already downloaded files

    with requests.get(file_url, stream=True) as r:
        r.raise_for_status()
        with open(output_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

print("✅ Download complete!")
