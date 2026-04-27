
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from PIL import Image
import os


SAVE_DIR = os.path.dirname(os.path.abspath(__file__))


# 1) Parametre ve koordinat ızgarası

SIZE = 512  # piksel
x = np.linspace(-np.pi, np.pi, SIZE)
y = np.linspace(-np.pi, np.pi, SIZE)
X, Y = np.meshgrid(x, y)

R_dist = np.sqrt(X**2 + Y**2)   # merkeze uzaklık
Theta = np.arctan2(Y, X)         # açısal koordinat


# 2) Her kanal için matematiksel ifadeler

# R kanalı: Dairesel dalga (concentric rings)
R_raw = np.sin(R_dist**2)

# G kanalı: Spiral yaprak deseni
G_raw = np.cos(Theta * 5) * np.sin(R_dist * 3)

# B kanalı: Trigonometrik kafes
B_raw = np.sin(5 * X) * np.cos(5 * Y)


# 3) [0, 255] aralığına normalize et

def normalize(arr):
    mn, mx = arr.min(), arr.max()
    return ((arr - mn) / (mx - mn) * 255).astype(np.uint8)

R_ch = normalize(R_raw)
G_ch = normalize(G_raw)
B_ch = normalize(B_raw)

# RGB birleştir
rgb_image = np.stack([R_ch, G_ch, B_ch], axis=2)

# 4) Resmi kaydet

img = Image.fromarray(rgb_image)
img.save(os.path.join(SAVE_DIR, "math_art_rgb.png"), dpi=(150, 150))

# 5) Görselleştirme: RGB resim + her kanalın 3D mesh grafiği

fig = plt.figure(figsize=(18, 14))
fig.suptitle("İŞLEM 1 — Matematiksel İfadeye Dayalı Yapay RGB Resim", 
             fontsize=16, fontweight='bold', y=0.98)

gs = GridSpec(2, 3, figure=fig, hspace=0.35, wspace=0.3)

# --- Üst satır: Oluşturulan RGB resim (büyük) ---
ax_img = fig.add_subplot(gs[0, :])
ax_img.imshow(rgb_image)
ax_img.set_title("Oluşturulan RGB Resim (512×512)", fontsize=13)
ax_img.axis('off')

# --- Alt satır: Her kanalın 3D mesh/surface grafiği ---
step = 8  
Xs, Ys = X[::step, ::step], Y[::step, ::step]

channel_data = [
    (R_raw[::step, ::step], "R Kanalı\nsin(x² + y²)", 'Reds'),
    (G_raw[::step, ::step], "G Kanalı\ncos(5θ)·sin(3r)", 'Greens'),
    (B_raw[::step, ::step], "B Kanalı\nsin(5x)·cos(5y)", 'Blues'),
]

for i, (Z, title, cmap) in enumerate(channel_data):
    ax = fig.add_subplot(gs[1, i], projection='3d')
    ax.plot_surface(Xs, Ys, Z, cmap=cmap, edgecolor='none', alpha=0.85)
    ax.set_title(title, fontsize=11, pad=10)
    ax.set_xlabel('x')
    ax.set_ylabel('y')
    ax.set_zlabel('z')
    ax.view_init(elev=35, azim=-60)

plt.savefig(os.path.join(SAVE_DIR, "islem1_sonuc.png"), dpi=150, bbox_inches='tight')
plt.show()

# 6) Ek: 2D plot ile her kanalın düz görünümü

fig2, axes = plt.subplots(1, 4, figsize=(20, 5))
fig2.suptitle("Kanal Bazlı Görünüm (2D)", fontsize=14, fontweight='bold')

axes[0].imshow(rgb_image)
axes[0].set_title("RGB Birleşik")
axes[0].axis('off')

for ax, data, title, cmap in zip(
    axes[1:],
    [R_raw, G_raw, B_raw],
    ["R: sin(x²+y²)", "G: cos(5θ)·sin(3r)", "B: sin(5x)·cos(5y)"],
    ['Reds', 'Greens', 'Blues']
):
    im = ax.imshow(data, cmap=cmap, extent=[-np.pi, np.pi, -np.pi, np.pi])
    ax.set_title(title, fontsize=10)
    ax.set_xlabel('x'); ax.set_ylabel('y')
    plt.colorbar(im, ax=ax, fraction=0.046)

plt.savefig(os.path.join(SAVE_DIR, "islem1_2d_kanallar.png"), dpi=150, bbox_inches='tight')
plt.show()

print("=" * 50)
print("İŞLEM 1 TAMAMLANDI!")
print(f"Dosyalar şuraya kaydedildi: {SAVE_DIR}")
print(f"  - math_art_rgb.png       (512x512 RGB resim)")
print(f"  - islem1_sonuc.png       (3D mesh grafikleri)")
print(f"  - islem1_2d_kanallar.png (2D kanal görünümleri)")
print("=" * 50)


