import json
import time
import streamlit as st
from google import genai
from google.genai import types

def tarif_uret(malzemeler_metni=None, gorsel=None, max_deneme=3):
    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
    
    # Prompt içine kesin kurallar ve "Örnekler" (Few-Shot) ekledik
    prompt = """
    Sen yaratıcı ama kurallara bağlı profesyonel bir şefsin. 
    
    ÇOK ÖNEMLİ KURAL: Kullanıcının girdiği veya fotoğrafta tespit ettiğin malzemelerin ismini ASLA genelleştirme, kısaltma veya değiştirme. Birebir kullanıcının yazdığı kelimeleri kullan.
    Örnek 1: Kullanıcı "Dolmalık biber" yazdıysa, sen de kesinlikle "Dolmalık biber" yazmalısın. "Biber" yazamazsın.
    Örnek 2: Kullanıcı "Süzme yoğurt" yazdıysa, sen de "Süzme yoğurt" yazmalısın. "Yoğurt" yazamazsın.
    
    Görevlerin:
    1. Kullanıcıya elindeki malzemelerle yapabileceği 2 veya 3 farklı yemek seçeneği sun.
    2. Malzemeleri ikiye ayır: "Eldeki Malzemeler" ve tarifi tamamlamak için gereken "Eksik/Temel Malzemeler" (tuz, yağ, soğan vb.).
    3. Kullanıcının elinde olmayan ana bir malzemeyi ana tarife dahil etme.
    
    Çıktını SADECE aşağıdaki JSON formatında ver:
    {
        "secenekler": [
            {
                "yemek_adi": "1. Seçenek Yemeğin Adı",
                "kisa_aciklama": "Bu yemeğin neden güzel bir tercih olduğuna dair 1 cümle.",
                "hazirlama_suresi": "25 Dk",
                "zorluk_derecesi": "Kolay / Orta",
                "kullanilan_eldeki_malzemeler": ["Dolmalık biber", "Kıyma"],
                "eksik_temel_malzemeler": ["Sıvı yağ", "Tuz", "1 adet soğan (Opsiyonel)"],
                "hazirlanisi": ["Adım 1: ...", "Adım 2: ..."],
                "sefin_onerisi": "Eğer marketten pastırma alırsan..."
            }
        ]
    }
    """
    
    contents = [prompt]
    if malzemeler_metni:
        contents.append(f"Kullanıcının girdiği malzemeler: {malzemeler_metni}")
    if gorsel:
        contents.append(gorsel)
        
    for deneme in range(max_deneme):
        try:
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=contents,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.2 # Yaratıcılığı kısıp, kesinliği (katılığı) artırdık!
                )
            )
            return json.loads(response.text)
        except Exception as e:
            if "503" in str(e) or "UNAVAILABLE" in str(e):
                if deneme < max_deneme - 1:
                    time.sleep(2)
                    continue
            raise Exception(f"Model yanıtı işlenirken hata oluştu: {e}")