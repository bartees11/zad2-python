import requests
from io import BytesIO
from PIL import Image
import numpy as np
import matplotlib.pyplot as plt



url = "https://upload.wikimedia.org/wikipedia/commons/3/3f/Fronalpstock_big.jpg"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}

response = requests.get(url, headers=headers)
response.raise_for_status()  


img = Image.open(BytesIO(response.content)).convert("RGB")



gray = img.convert("L") 
gray_np = np.array(gray)

img_np = np.array(img)
R = img_np[:, :, 0]
G = img_np[:, :, 1]
B = img_np[:, :, 2]



bins = 256
hist_range = (0, 255)

hist_gray, _ = np.histogram(gray_np.flatten(), bins=bins, range=hist_range)
hist_R, _    = np.histogram(R.flatten(),       bins=bins, range=hist_range)
hist_G, _    = np.histogram(G.flatten(),       bins=bins, range=hist_range)
hist_B, _    = np.histogram(B.flatten(),       bins=bins, range=hist_range)



plt.figure(figsize=(12, 8))

# Oryginalne zdjęcie
plt.subplot(2, 2, 1)
plt.imshow(img)
plt.axis("off")
plt.title("Oryginalne zdjęcie")

# Histogram jasności
plt.subplot(2, 2, 2)
plt.plot(hist_gray)
plt.title("Histogram jasności (L)")
plt.xlabel("Jasność [0-255]")
plt.ylabel("Liczba pikseli")

# Histogram kanałów R, G, B
plt.subplot(2, 2, 3)
plt.plot(hist_R, label="R")
plt.plot(hist_G, label="G")
plt.plot(hist_B, label="B")
plt.title("Histogram kanałów R, G, B")
plt.xlabel("Jasność [0-255]")
plt.ylabel("Liczba pikseli")
plt.legend()

plt.tight_layout()
plt.show()



def analyze_histogram_quality(hist, eps=1e-4):
  

    hist = hist.astype(np.float64)
    total = hist.sum()

    if total == 0:
        raise ValueError("Pusty histogram - brak danych.")

   
    p = hist / total

    min_i = None
    max_i = None

    for i in range(len(p)):
        if p[i] > eps:
            min_i = i
            break

    for i in range(len(p) - 1, -1, -1):
        if p[i] > eps:
            max_i = i
            break

    if min_i is None or max_i is None:

        dynamic_range = 0
    else:
        dynamic_range = max_i - min_i

   
    clip_range = 3  

    clip_shadows = p[0:clip_range + 1].sum()
    clip_highlights = p[len(p) - (clip_range + 1):].sum()


    shadows = p[0:86].sum()
    midtones = p[86:170].sum()
    highlights = p[170:256].sum()


    score = 100.0

    if dynamic_range < 80:
        score -= 25
    elif dynamic_range < 140:
        score -= 10

    if clip_shadows > 0.05:
        score -= 15
    if clip_highlights > 0.05:
        score -= 15


    if shadows > 0.80:
        score -= 30
    if highlights > 0.80:
        score -= 30


    if midtones >= 0.30 and midtones <= 0.70:
        score += 5


    if score < 0:
        score = 0.0
    if score > 100:
        score = 100.0


    comments = []

    if dynamic_range < 80:
        comments.append("Niski kontrast (wąski zakres dynamiczny).")
    elif dynamic_range > 180:
        comments.append("Wysoki kontrast (szeroki zakres tonów).")

    if clip_shadows > 0.05:
        comments.append("Silne przycięcie cieni (clipping w ciemnych partiach).")
    if clip_highlights > 0.05:
        comments.append("Silne przycięcie świateł (clipping w jasnych partiach).")

    if shadows > 0.80:
        comments.append("Zdjęcie prawdopodobnie niedoświetlone (dominują cienie).")
    if highlights > 0.80:
        comments.append("Zdjęcie prawdopodobnie prześwietlone (dominują światła).")

    if len(comments) == 0:
        comments.append("Histogram zrównoważony – ekspozycja wygląda poprawnie.")

    result = {
        "score": score,
        "dynamic_range": dynamic_range,
        "clip_shadows": clip_shadows,
        "clip_highlights": clip_highlights,
        "shadows": shadows,
        "midtones": midtones,
        "highlights": highlights,
        "comments": comments
    }

    return result



quality = analyze_histogram_quality(hist_gray)

print("Ocena jakości (0-100):", round(quality["score"], 1))
print("Zakres dynamiczny:", quality["dynamic_range"])
print("Clipping cienie:", round(quality["clip_shadows"] * 100, 2), "%")
print("Clipping światła:", round(quality["clip_highlights"] * 100, 2), "%")
print("Udział cieni:", round(quality["shadows"] * 100, 2), "%")
print("Udział średnich tonów:", round(quality["midtones"] * 100, 2), "%")
print("Udział świateł:", round(quality["highlights"] * 100, 2), "%")
print("Komentarze:")
for c in quality["comments"]:
    print(" -", c)
