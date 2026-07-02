import pygame
import sys
import random
import os

pygame.init()

GENİŞLİK = 800
YÜKSEKLİK = 400
ekran = pygame.display.set_mode((GENİŞLİK, YÜKSEKLİK))
pygame.display.set_caption("RunChickRun 🐥")

BEYAZ = (255, 255, 255)
SİYAH = (0, 0, 0)
SARI = (255, 215, 0)
TURUNCU = (255, 140, 0)
GÖK_MAVİSİ = (135, 206, 250)
KOYU_YEŞİL = (0, 100, 0)
KIRMIZI = (220, 20, 60)
GRİ = (50, 50, 50)

civciv_x = 100
civciv_y = 300
yerçekimi = 0.8
zıplama_gücü = -15
hız_y = 0
zeminde_mi = False
double_jump_kullanildi = False

engeller = []
engel_hızı = 5
son_engel_zamanı = 0
engel_aralığı = 1900

paralar = []
son_para_zamanı = 0

skor = 0
kazanc = 0
font = pygame.font.SysFont(None, 36)
font_büyük = pygame.font.SysFont(None, 48)

oyun_bitti = False
oyun_başladı = False
animasyon_sayaci = 0

HIGHSCORE_DOSYASI = "highscore.txt"

def high_score_oku():
    if os.path.exists(HIGHSCORE_DOSYASI):
        with open(HIGHSCORE_DOSYASI, "r") as dosya:
            return int(dosya.read())
    return 0

def high_score_yaz(yeni_skor):
    with open(HIGHSCORE_DOSYASI, "w") as dosya:
        dosya.write(str(yeni_skor))

high_score = high_score_oku()

çalışıyor = True
saat = pygame.time.Clock()

bulutlar = []
for i in range(5):
    bulutlar.append({
        "x": random.randint(0, GENİŞLİK),
        "y": random.randint(30, 120),
        "hız": random.uniform(0.3, 0.8)
    })

def civciv_çiz(ekran, x, y, animasyon):
    pygame.draw.ellipse(ekran, SARI, (x, y + 5, 42, 32))
    pygame.draw.circle(ekran, SARI, (x + 32, y + 8), 14)
    pygame.draw.circle(ekran, SİYAH, (x + 36, y + 5), 4)
    pygame.draw.polygon(ekran, TURUNCU, [(x + 42, y + 8), (x + 52, y + 8), (x + 42, y + 12)])
    pygame.draw.ellipse(ekran, (255, 180, 0), (x + 8, y + 12, 18, 14))

    bacak_y = y + 32
    if animasyon % 2 == 0:
        pygame.draw.line(ekran, KOYU_YEŞİL, (x + 12, bacak_y), (x + 8, bacak_y + 12), 3)
        pygame.draw.line(ekran, KOYU_YEŞİL, (x + 28, bacak_y), (x + 32, bacak_y + 12), 3)
    else:
        pygame.draw.line(ekran, KOYU_YEŞİL, (x + 12, bacak_y), (x + 18, bacak_y + 12), 3)
        pygame.draw.line(ekran, KOYU_YEŞİL, (x + 28, bacak_y), (x + 22, bacak_y + 12), 3)

def kaktüs_çiz(ekran, x, y, genişlik, yükseklik):
    pygame.draw.rect(ekran, KOYU_YEŞİL, (x + 8, y, genişlik - 16, yükseklik))
    pygame.draw.rect(ekran, KOYU_YEŞİL, (x, y + 15, 12, 25))
    pygame.draw.rect(ekran, KOYU_YEŞİL, (x + genişlik - 12, y + 25, 12, 20))
    pygame.draw.rect(ekran, KOYU_YEŞİL, (x + 5, y - 8, genişlik - 10, 12))

def bulut_çiz(ekran, x, y):
    pygame.draw.circle(ekran, BEYAZ, (x, y), 18)
    pygame.draw.circle(ekran, BEYAZ, (x + 20, y - 5), 22)
    pygame.draw.circle(ekran, BEYAZ, (x + 40, y), 18)

def başlangıç_ekranı(ekran):
    ekran.fill(GÖK_MAVİSİ)
    for b in bulutlar:
        bulut_çiz(ekran, b["x"], b["y"])
    baslik = font_büyük.render("RunChickRun 🐥", True, SİYAH)
    ekran.blit(baslik, (GENİŞLİK//2 - baslik.get_width()//2, 80))
    high_score_yazi = font.render(f"En Yüksek Skor: {high_score}", True, SİYAH)
    ekran.blit(high_score_yazi, (GENİŞLİK//2 - high_score_yazi.get_width()//2, 140))
    bilgi = font.render("Başlamak için SPACE tuşuna bas", True, SİYAH)
    ekran.blit(bilgi, (GENİŞLİK//2 - bilgi.get_width()//2, 220))
    pygame.display.update()

while çalışıyor:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            çalışıyor = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if not oyun_başladı:
                    oyun_başladı = True
                else:
                    if zeminde_mi:
                        hız_y = zıplama_gücü
                        zeminde_mi = False
                        double_jump_kullanildi = False
                    elif not double_jump_kullanildi:
                        hız_y = zıplama_gücü * 0.85
                        double_jump_kullanildi = True

            if oyun_bitti:
                if event.key == pygame.K_r:
                    civciv_y = 300
                    hız_y = 0
                    engeller.clear()
                    paralar.clear()
                    skor = 0
                    kazanc = 0
                    double_jump_kullanildi = False
                    engel_hızı = 5
                    oyun_bitti = False
                if event.key == pygame.K_ESCAPE:
                    çalışıyor = False

    if not oyun_başladı:
        başlangıç_ekranı(ekran)
        continue

    if not oyun_bitti:
        hız_y += yerçekimi
        civciv_y += hız_y

        if civciv_y >= 300:
            civciv_y = 300
            hız_y = 0
            zeminde_mi = True
            double_jump_kullanildi = False

        if skor > 0 and skor % 10 == 0:
            engel_hızı = min(engel_hızı + 0.02, 12)

        for b in bulutlar:
            b["x"] -= b["hız"]
            if b["x"] < -60:
                b["x"] = GENİŞLİK + 20
                b["y"] = random.randint(30, 120)

        simdiki_zaman = pygame.time.get_ticks()
        if simdiki_zaman - son_engel_zamanı > engel_aralığı:
            engeller.append({"x": GENİŞLİK, "y": 340 - 70})
            son_engel_zamanı = simdiki_zaman

        if simdiki_zaman - son_para_zamanı > 3200:
            paralar.append({"x": GENİŞLİK, "y": random.randint(180, 280)})
            son_para_zamanı = simdiki_zaman

        civciv_rect = pygame.Rect(civciv_x, civciv_y, 42, 40)

        for engel in engeller[:]:
            engel["x"] -= engel_hızı

            # === SKOR ARTIŞI (BURASI ÖNEMLİ) ===
            if engel["x"] + 35 < civciv_x and not engel.get("geçildi", False):
                skor += 1
                engel["geçildi"] = True

            if engel["x"] < -50:
                engeller.remove(engel)

        for para in paralar[:]:
            para["x"] -= engel_hızı
            if para["x"] < -30:
                paralar.remove(para)
            if civciv_rect.colliderect(pygame.Rect(para["x"], para["y"], 20, 20)):
                kazanc += 5
                paralar.remove(para)

        for engel in engeller:
            if civciv_rect.colliderect(pygame.Rect(engel["x"], engel["y"], 35, 70)):
                oyun_bitti = True

        animasyon_sayaci += 1

    ekran.fill(GÖK_MAVİSİ)

    for b in bulutlar:
        bulut_çiz(ekran, int(b["x"]), b["y"])

    pygame.draw.rect(ekran, (34, 139, 34), (0, 340, GENİŞLİK, 60))
    for i in range(0, GENİŞLİK, 25):
        pygame.draw.line(ekran, (0, 100, 0), (i, 340), (i + 15, 400), 2)

    civciv_çiz(ekran, civciv_x, civciv_y, animasyon_sayaci)

    for engel in engeller:
        kaktüs_çiz(ekran, engel["x"], engel["y"], 35, 70)

    for para in paralar:
        pygame.draw.circle(ekran, (255, 215, 0), (int(para["x"]) + 10, para["y"] + 10), 10)
        pygame.draw.circle(ekran, (255, 180, 0), (int(para["x"]) + 10, para["y"] + 10), 6)

    skor_yazi = font.render(f"Skor: {skor}", True, SİYAH)
    ekran.blit(skor_yazi, (20, 20))
    para_yazi = font.render(f"Para: {kazanc}", True, (255, 215, 0))
    ekran.blit(para_yazi, (20, 55))

    if oyun_bitti:
        if skor > high_score:
            high_score = skor
            high_score_yaz(high_score)

        s = pygame.Surface((GENİŞLİK, YÜKSEKLİK))
        s.set_alpha(180)
        s.fill(GRİ)
        ekran.blit(s, (0, 0))

        kutu_yazi = font_büyük.render("KAYBETTİN!", True, KIRMIZI)
        ekran.blit(kutu_yazi, (GENİŞLİK//2 - kutu_yazi.get_width()//2, 100))

        skor_yazi2 = font.render(f"Skorun: {skor}", True, BEYAZ)
        ekran.blit(skor_yazi2, (GENİŞLİK//2 - skor_yazi2.get_width()//2, 160))

        if skor > high_score:
            rekor_yazi = font.render("🎉 YENİ REKOR! 🎉", True, (255, 215, 0))
            ekran.blit(rekor_yazi, (GENİŞLİK//2 - rekor_yazi.get_width()//2, 195))

        para_yazi2 = font.render(f"Toplanan Para: {kazanc}", True, (255, 215, 0))
        ekran.blit(para_yazi2, (GENİŞLİK//2 - para_yazi2.get_width()//2, 230))

        high_yazi = font.render(f"En Yüksek Skor: {high_score}", True, BEYAZ)
        ekran.blit(high_yazi, (GENİŞLİK//2 - high_yazi.get_width()//2, 270))

        tekrar = font.render("R = Tekrar Başla    ESC = Çık", True, BEYAZ)
        ekran.blit(tekrar, (GENİŞLİK//2 - tekrar.get_width()//2, 320))

    pygame.display.update()
    saat.tick(60)

pygame.quit()
sys.exit()