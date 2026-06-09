import json
import time
import streamlit as st
from google import genai
from google.genai import types

# Yeni parametremiz: favori_gecmisi eklendi
def tarif_uret(malzemeler_metni=None, gorsel=None, favori_gecmisi=None, max_deneme=5):
    client = genai.Client(api_key=st.secrets["API_KEY"])
    
    # =================================================================
    # 1. AŞAMA: GÖZLEMCİ AJAN (Girdileri Birleştirme ve Temizleme)
    # =================================================================
    gozlemci_prompt = """
    Sen bir mutfak asistanısın. Görevin, kullanıcının sağladığı girdilerden yenilebilir ana malzemeleri tespit edip listelemektir.
    
    ÇOK ÖNEMLİ KURAL: Kullanıcı sana AYNI ANDA hem yazılı metin göndermiş hem de bir fotoğraf yüklemiş olabilir. 
    Eğer hem metin hem de fotoğraf varsa, KESİNLİKLE birini seçip diğerini ihmal etme! İki gruptaki tüm malzemeleri EKSİKSİZ BİRLEŞTİREREK tek bir ortak liste haline getir.
    
    Kelimeleri ASLA genelleştirme.
    Çıktın SADECE aralarında virgül olan temiz bir liste olmalıdır.
    """
    
    gozlemci_contents = [gozlemci_prompt]
    if malzemeler_metni and malzemeler_metni.strip():
        gozlemci_contents.append(f"\n[KULLANICININ YAZDIĞI METİNSEL MALZEMELER]:\n{malzemeler_metni}")
    if gorsel:
        gozlemci_contents.append("\n[KULLANICININ YÜKLEDİĞİ FOTOĞRAF]:\n")
        gozlemci_contents.append(gorsel)
        
    try:
        gozlemci_yanit = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=gozlemci_contents,
            config=types.GenerateContentConfig(temperature=0.1)
        )
        temiz_malzeme_listesi = gozlemci_yanit.text.strip()
    except Exception as e:
        raise Exception(f"Gözlemci ajan malzemeleri analiz ederken hata oluştu: {e}")

    # =================================================================
    # 2. AŞAMA: ŞEF AJAN (Kişiselleştirilmiş Hafıza ve JSON Üretimi)
    # =================================================================
    
    # Hafıza Kontrolü: Kullanıcının favorileri varsa bunu bir profile dönüştürüyoruz
    profil_notu = ""
    if favori_gecmisi and len(favori_gecmisi) > 0:
        favori_isimleri = [f.get("yemek_adi", "") for f in favori_gecmisi]
        profil_notu = f"""
        [DİNAMİK KULLANICI HAFIZASI]: 
        Bu kullanıcı şu anki oturumunda daha önce şu yemekleri favorilerine kaydetti: {", ".join(favori_isimleri)}.
        Sen bu bilgiye dayanarak kullanıcının damak zevkini, pişirme tarzını (fırın, tencere vs.) veya diyetini tahmin et.
        Tarif seçeneklerini sunarken bu tarzı yansıtan en az bir seçenek ekle ve "sefin_onerisi" kısmında bu duruma tatlı bir gönderme yap (Örn: 'Daha önce kaydettiğiniz ... yemeğine benzer şekilde bunu da çok seveceksiniz').
        """

    sef_prompt = f"""
    Sen profesyonel bir şefsin. Mutfak asistanın, elinizde ŞU MALZEMELERİN olduğunu doğruladı: 
    [{temiz_malzeme_listesi}]
    {profil_notu}
    
    Görevlerin:
    1. SADECE bu listedeki malzemeleri temel alarak 2 veya 3 farklı yemek seçeneği sun.
    2. Malzemeleri ikiye ayır: "Eldeki Malzemeler" ve "Eksik/Temel Malzemeler" (tuz, yağ vb.).
    3. Kullanıcının elinde olmayan ana bir malzemeyi ana tarife KESİNLİKLE dahil etme.
    
    Çıktını SADECE aşağıdaki JSON formatında ver:
    {{
        "secenekler": [
            {{
                "yemek_adi": "1. Seçenek Yemeğin Adı",
                "kisa_aciklama": "Bu yemeğin neden güzel bir tercih olduğuna dair 1 cümle.",
                "hazirlama_suresi": "25 Dk",
                "zorluk_derecesi": "Kolay / Orta",
                "kullanilan_eldeki_malzemeler": ["Listeden Gelen Malzeme 1", "Listeden Gelen Malzeme 2"],
                "eksik_temel_malzemeler": ["Sıvı yağ", "Tuz"],
                "hazirlanisi": ["Adım 1: ...", "Adım 2: ..."],
                "sefin_onerisi": "Eğer marketten pastırma alırsan..."
            }}
        ]
    }}
    """
    
    for deneme in range(max_deneme):
        try:
            sef_yanit = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=[sef_prompt],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.3
                )
            )
            return json.loads(sef_yanit.text)
            
        except Exception as e:
            if "503" in str(e) or "UNAVAILABLE" in str(e):
                if deneme < max_deneme - 1:
                    time.sleep(5)
                    continue
            raise Exception(f"Şef ajan tarifi hazırlarken hata oluştu: {e}")