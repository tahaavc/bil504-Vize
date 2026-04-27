
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from PIL import Image, ImageDraw, ImageFont
import random
import os

SAVE_DIR = os.path.dirname(os.path.abspath(__file__))

# 1) Kaynak kare resmi yükle

src_path = os.path.join(SAVE_DIR, "math_art_rgb.png")

if not os.path.exists(src_path):
    print("HATA: math_art_rgb.png bulunamadı!")
    print("Önce islem1_math_art.py dosyasını çalıştırın.")
    raise SystemExit

src = Image.open(src_path).convert("RGB")
W, H = src.size
side = min(W, H)
src = src.crop((0, 0, side, side))
side = src.size[0]

GRID = 3          
piece_size = side // GRID
NUM_VARIANTS = 4  

# 2) Resmi 9 parçaya böl

pieces = {}
for r in range(GRID):
    for c in range(GRID):
        box = (c * piece_size, r * piece_size,
               (c + 1) * piece_size, (r + 1) * piece_size)
        pieces[(r, c)] = src.crop(box)

def label_piece(img, label_text):
    """Parçanın üzerine orijinal konum numarasını yazar."""
    draw_img = img.copy()
    draw = ImageDraw.Draw(draw_img)
    try:
        font = ImageFont.truetype("arial.ttf", max(18, piece_size // 6))
    except:
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                                       max(18, piece_size // 6))
        except:
            font = ImageFont.load_default()
    
    text = str(label_text)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    
    pad = 6
    cx, cy = piece_size // 2, piece_size // 2
    rect = [cx - tw//2 - pad, cy - th//2 - pad, 
            cx + tw//2 + pad, cy + th//2 + pad]
    draw.rectangle(rect, fill=(0, 0, 0))
    draw.text((cx - tw//2, cy - th//2), text, fill=(255, 255, 255), font=font)
    return draw_img

labeled_pieces = {}
for idx, (r, c) in enumerate(sorted(pieces.keys())):
    num = r * GRID + c + 1  # 1-9
    labeled_pieces[(r, c)] = label_piece(pieces[(r, c)], num)

# 3) Bulmaca oluşturma fonksiyonu

def create_puzzle(pieces_dict, grid, ps, seed=None):
    """Parçaları rastgele karıştırıp birleştirilmiş bulmaca resmi döndürür."""
    positions = [(r, c) for r in range(grid) for c in range(grid)]
    shuffled = positions.copy()
    
    if seed is not None:
        rng = random.Random(seed)
    else:
        rng = random.Random()
    
    while shuffled == positions:
        rng.shuffle(shuffled)
    
    puzzle = Image.new("RGB", (grid * ps, grid * ps))
    
    for target_idx, (tr, tc) in enumerate(positions):
        src_pos = shuffled[target_idx]
        piece = pieces_dict[src_pos]
        puzzle.paste(piece, (tc * ps, tr * ps))
    
    return puzzle, shuffled

# 4) 4 farklı bulmaca versiyonu oluştur

puzzles = []
seeds = [42, 123, 777, 2024]

for i, seed in enumerate(seeds):
    pzl, order = create_puzzle(labeled_pieces, GRID, piece_size, seed=seed)
    puzzles.append((pzl, order))
    pzl.save(os.path.join(SAVE_DIR, f"bulmaca_v{i+1}.png"))

# 5) Sonuç görselleştirme

fig = plt.figure(figsize=(20, 12))
fig.suptitle("İŞLEM 2 — 3×3 Kaydırmalı Bulmaca (4 Farklı Rastgele Dağılım)", 
             fontsize=16, fontweight='bold', y=0.98)

gs = GridSpec(2, 5, figure=fig, hspace=0.3, wspace=0.25,
              width_ratios=[1.2, 1, 1, 1, 1])

# Orijinal resim
ax_orig = fig.add_subplot(gs[:, 0])
ax_orig.imshow(np.array(src))
ax_orig.set_title("Orijinal Resim", fontsize=12, fontweight='bold')
ax_orig.axis('off')

# Parça haritası
ax_map = fig.add_subplot(gs[0, 1])
map_img = Image.new("RGB", (GRID * piece_size, GRID * piece_size))
for (r, c), piece in labeled_pieces.items():
    map_img.paste(piece, (c * piece_size, r * piece_size))
ax_map.imshow(np.array(map_img))
ax_map.set_title("Parça Numaraları\n(Orijinal Konum)", fontsize=10)
ax_map.axis('off')

# 4 bulmaca versiyonu
positions_for_puzzles = [(0, 2), (0, 3), (1, 2), (1, 3)]
for idx, ((pzl, order), (gr, gc)) in enumerate(zip(puzzles, positions_for_puzzles)):
    ax = fig.add_subplot(gs[gr, gc])
    ax.imshow(np.array(pzl))
    order_nums = [r * GRID + c + 1 for (r, c) in order]
    ax.set_title(f"Bulmaca #{idx+1}\nSıra: {order_nums}", fontsize=9)
    ax.axis('off')

# Bölme ızgarası
ax_grid = fig.add_subplot(gs[1, 1])
grid_img = np.array(src).copy()
for i in range(1, GRID):
    grid_img[i * piece_size - 1 : i * piece_size + 1, :, :] = [255, 0, 0]
    grid_img[:, i * piece_size - 1 : i * piece_size + 1, :] = [255, 0, 0]
ax_grid.imshow(grid_img)
ax_grid.set_title("3×3 Bölme Izgara", fontsize=10)
ax_grid.axis('off')

fig.text(0.5, 0.02, 
         "Her bulmacadaki numaralar, o parçanın orijinal konumunu gösterir. "
         "Amaç: Parçaları doğru sıraya getirerek orijinal resmi elde etmek.",
         ha='center', fontsize=10, style='italic',
         bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.8))

plt.savefig(os.path.join(SAVE_DIR, "islem2_sonuc.png"), dpi=150, bbox_inches='tight')
plt.show()

# Detaylı bulmaca karşılaştırması
fig3, axes = plt.subplots(1, 4, figsize=(20, 5))
fig3.suptitle("4 Farklı Bulmaca Dağılımı (Detaylı Görünüm)", fontsize=14, fontweight='bold')
for i, (pzl, order) in enumerate(puzzles):
    axes[i].imshow(np.array(pzl))
    order_nums = [r * GRID + c + 1 for (r, c) in order]
    axes[i].set_title(f"Versiyon {i+1}\n{order_nums}", fontsize=10)
    axes[i].axis('off')
plt.savefig(os.path.join(SAVE_DIR, "islem2_bulmacalar_detay.png"), dpi=150, bbox_inches='tight')
plt.show()

print("=" * 50)
print("İŞLEM 2 TAMAMLANDI!")
print(f"Dosyalar şuraya kaydedildi: {SAVE_DIR}")
print(f"  - bulmaca_v1.png ... bulmaca_v4.png (4 bulmaca)")
print(f"  - islem2_sonuc.png       (özet görsel)")
print(f"  - islem2_bulmacalar_detay.png (detay)")
print("=" * 50)


