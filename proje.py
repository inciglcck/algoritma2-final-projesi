import sqlite3
from datetime import datetime, timedelta
import os


def veritabanini_hazirla():
    """SQLite veritabanını, doktorlar ve randevular tablolarını oluşturur."""
    conn = sqlite3.connect("poliklinik.db")
    cursor = conn.cursor()
    
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS doktorlar (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        isim TEXT NOT NULL,
        uzmanlik TEXT NOT NULL
    )
    """)
    
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS randevular (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        hasta_tc TEXT NOT NULL,
        hasta_ad TEXT NOT NULL,
        doktor_id INTEGER,
        tarih TEXT NOT NULL,
        saat TEXT NOT NULL,
        FOREIGN KEY (doktor_id) REFERENCES doktorlar(id)
    )
    """)
    
    
    cursor.execute("SELECT COUNT(*) FROM doktorlar")
    if cursor.fetchone()[0] == 0:
        ornek_doktorlar = [
            ("Dr. İnci Gülçiçek", "Genel KBB Uzmanı"),
            ("Dr. Ela Çakır", "Rinoloji ve Burun Estetiği"),
            ("Dr. Eslem Torun", "Otolarengoloji (Kulak Hastalıkları)"),
            ("Dr. Selim Gülçiçek", "Baş ve Boyun Cerrahisi"),
            ("Dr. Arda Yılmaz", "Pediatrik (Çocuk) KBB"),
            ("Dr. Elif Ateş", "Ses ve Konuşma Bozuklukları Uzmanı"),
            ("Dr. Eylül Liman", "Uyku Apnesi ve Horlama Tedavisi"),
            ("Dr. Melisa Öztoprak", "Alerjik Nazal Hastalıklar Uzmanı")
        ]
        cursor.executemany("INSERT INTO doktorlar (isim, uzmanlik) VALUES (?, ?)", ornek_doktorlar)
        
    conn.commit()
    conn.close()



def dosyaya_yaz(randevu_sozlugu):
    """Parametre olarak aldığı SÖZLÜK verisini metin dosyasına kalıcı olarak yazar."""
    try:
        with open("randevu_kayitlari.txt", "a", encoding="utf-8") as dosya:
            satir = (f"TC: {randevu_sozlugu['hasta_tc']} | "
                     f"Hasta: {randevu_sozlugu['hasta_ad']} | "
                     f"Tarih: {randevu_sozlugu['tarih']} | "
                     f"Saat: {randevu_sozlugu['saat']} | "
                     f"Doktor: {randevu_sozlugu['doktor_adi']}\n")
            dosya.write(satir)
        print("💾 Dosyalama İşlemi: Bilgiler 'randevu_kayitlari.txt' dosyasına başarıyla işlendi.")
    except Exception as e:
        print(f"Dosyaya yazılırken bir hata oluştu: {e}")



def doktor_listesi_getir():
    conn = sqlite3.connect("poliklinik.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, isim, uzmanlik FROM doktorlar")
    doktorlar = cursor.fetchall()
    conn.close()
    return doktorlar

def bos_saatleri_getir(doktor_id, tarih):
    tum_saatler = ["09:00", "10:00", "11:00", "13:00", "14:00", "15:00", "16:00"]
    conn = sqlite3.connect("poliklinik.db")
    cursor = conn.cursor()
    cursor.execute("SELECT saat FROM randevular WHERE doktor_id = ? AND tarih = ?", (doktor_id, tarih))
    dolu_saatler = [row[0] for row in cursor.fetchall()]
    conn.close()
    return [saat for saat in tum_saatler if saat not in dolu_saatler]

def veritabanina_randevu_ekle(randevu_sozlugu):
    conn = sqlite3.connect("poliklinik.db")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO randevular (hasta_tc, hasta_ad, doktor_id, tarih, saat) 
        VALUES (?, ?, ?, ?, ?)
    """, (
        randevu_sozlugu['hasta_tc'], 
        randevu_sozlugu['hasta_ad'], 
        randevu_sozlugu['doktor_id'], 
        randevu_sozlugu['tarih'], 
        randevu_sozlugu['saat']
    ))
    conn.commit()
    conn.close()

def randevu_gecmisi_goruntule():
    print("\n=== SİSTEMDE KAYITLI TÜM RANDEVULAR (TXT DOSYASINDAN) ===")
    if not os.path.exists("randevu_kayitlari.txt"):
        print("ℹ️ Henüz kaydedilmiş bir randevu bulunmuyor.")
        return
        
    try:
        with open("randevu_kayitlari.txt", "r", encoding="utf-8") as dosya:
            icerik = dosya.readlines()
            if not icerik:
                print("ℹ️ Randevu kayıt dosyası boş.")
            for sira, satir in enumerate(icerik, 1):
                print(f"{sira}- {satir.strip()}")
    except Exception as e:
        print(f"Dosya okunurken hata oluştu: {e}")



def randevu_olustur_akisi():
    print("\n--- Yeni Randevu Oluşturma Ekranı ---")
    
    hasta_tc = input("Lütfen T.C. Kimlik Numaranızı giriniz (11 Haneli): ").strip()
    if len(hasta_tc) != 11 or not hasta_tc.isdigit():
        print("❌ Geçersiz T.C. Kimlik Numarası! Lütfen tekrar deneyin.")
        return
        
    hasta_ad = input("Lütfen Adınızı ve Soyadınızı giriniz: ").strip().upper()
    if not hasta_ad:
        print("❌ İsim alanı boş bırakılamaz.")
        return

    while True:
        
        bugun = datetime.now().date()
        bir_hafta_sonrasi = bugun + timedelta(days=7)
        
        print(f"\n💡 Not: En erken bugün ({bugun.strftime('%d-%m-%Y')}), en geç ise 1 hafta sonrası ({bir_hafta_sonrasi.strftime('%d-%m-%Y')}) için randevu alabilirsiniz.")
        tarih_input = input("Randevu istediğiniz tarihi giriniz (GG-AA-YYYY): ").strip()
        
        try:
            secilen_tarih = datetime.strptime(tarih_input, "%d-%m-%Y").date()
            
            if secilen_tarih < bugun:
                print(f"❌ Geçmiş bir tarihe randevu alamazsınız!")
                continue
            elif secilen_tarih > bir_hafta_sonrasi:
                print(f"❌ Polikliniklerimiz en fazla 1 hafta sonrasına randevu vermektedir. En geç {bir_hafta_sonrasi.strftime('%d-%m-%Y')} tarihini seçebilirsiniz.")
                continue
        except ValueError:
            print("❌ Hatalı tarih formatı! Lütfen GG-AA-YYYY formatına uyun (Örn: 28-05-2026).")
            continue
        
        tarih_degistir = False 
        
        while not tarih_degistir:
            doktorlar = doktor_listesi_getir()
            
            print(f"\n{tarih_input} Tarihinde Hizmet Veren Doktorlarımız:")
            for sira, dok in enumerate(doktorlar, 1):
                print(f"{sira}- {dok[1]} -- Uzmanlık: {dok[2]}")
            
            try:
                secim = int(input("Lütfen doktor seçiminizi yapın (Sıra numarası): "))
                if secim < 1 or secim > len(doktorlar):
                    print("❌ Geçersiz sıra numarası.")
                    continue
                secilen_doktor_id = doktorlar[secim - 1][0]
                secilen_doktor_adi = doktorlar[secim - 1][1]
            except ValueError:
                print("❌ Lütfen sadece sayı giriniz.")
                continue
            
            bos_saatler = bos_saatleri_getir(secilen_doktor_id, tarih_input)
            
            if bos_saatler:
                print(f"\n{secilen_doktor_adi} için uygun saatler:")
                for sira, saat in enumerate(bos_saatler, 1):
                    print(f"{sira}- {saat}")
                print(f"{len(bos_saatler) + 1}- Bana uygun saat yok")
                
                try:
                    saat_secim = int(input("Lütfen bir saat seçiniz: "))
                    
                    if saat_secim == len(bos_saatler) + 1:
                        cevap = input("Başka bir doktor tercihiniz var mı? (Evet/Hayır): ").strip().lower()
                        if cevap in ["evet", "e"]:
                            continue
                        else:
                            tarih_degistir = True
                            break
                    
                    elif 1 <= saat_secim <= len(bos_saatler):
                        secilen_saat = bos_saatler[saat_secim - 1]
                        
                        
                        randevu_sozlugu = {
                            "hasta_tc": hasta_tc,
                            "hasta_ad": hasta_ad,
                            "tarih": tarih_input,
                            "doktor_id": secilen_doktor_id,
                            "doktor_adi": secilen_doktor_adi,
                            "saat": secilen_saat
                        }
                        
                        print("\n--- RANDEVU ÖZETİ ---")
                        print(f"Hasta TC  : {randevu_sozlugu['hasta_tc']}")
                        print(f"Hasta Ad  : {randevu_sozlugu['hasta_ad']}")
                        print(f"Doktor    : {randevu_sozlugu['doktor_adi']}")
                        print(f"Tarih     : {randevu_sozlugu['tarih']}")
                        print(f"Saat      : {randevu_sozlugu['saat']}")
                        
                        onay = input("Randevuyu onaylıyor musunuz? (Evet/Hayır): ").strip().lower()
                        
                        if onay in ["evet", "e"]:
                            print("\n🎉 RANDEVUNUZ BAŞARIYLA OLUŞTURULDU!")
                            veritabanina_randevu_ekle(randevu_sozlugu)
                            dosyaya_yaz(randevu_sozlugu)
                            return 
                        else:
                            print("Randevu iptal edildi. Yeni tarih araması için başa dönülüyor...")
                            tarih_degistir = True
                            break
                    else:
                        print("❌ Geçersiz seçim.")
                except ValueError:
                    print("❌ Geçersiz giriş.")
            else:
                print(f"\n {secilen_doktor_adi} için boş saat kalmamıştır.")
                cevap = input("Başka bir doktor tercihiniz var mı? (Evet/Hayır): ").strip().lower()
                if cevap in ["evet", "e"]:
                    continue
                else:
                    tarih_degistir = True
                    break



def ana_program():
    veritabanini_hazirla()
    while True:
        print("\n======================================")
        print("  ÖZEL İNCİ KBB POLİKLİNİĞİ OTOMASYONU  ")
        print("======================================")
        print("1- Randevu Al")
        print("2- Randevu Geçmişini Görüntüle (Dosyadan)")
        print("3- Sistemden Çıkış")
        
        secim = input("Lütfen yapmak istediğiniz işlemi seçin (1-3): ").strip()
        
        if secim == "1":
            randevu_olustur_akisi()
        elif secim == "2":
            randevu_gecmisi_goruntule()
        elif secim == "3":
            print("\n👋 Özel İnci KBB Poliklinği sistemimizden çıkış yapıldı. Sağlıklı günler dileriz!")
            break
        else:
            print("❌ Geçersiz işlem seçimi! Lütfen 1, 2 veya 3 yazın.")

if __name__ == "__main__":
    ana_program()