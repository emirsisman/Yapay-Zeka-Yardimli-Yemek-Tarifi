import streamlit as st
from PIL import Image
from services.ai_service import tarif_uret

st.set_page_config(page_title="Yapay Zeka Şef", page_icon="👨‍🍳", layout="wide") # 'wide' yaparak yan menüye alan açtık

# --- DURUM YÖNETİMİ (SESSION STATE) ---
if "tarif_verisi" not in st.session_state:
    st.session_state.tarif_verisi = None
if "secilen_tarif" not in st.session_state:
    st.session_state.secilen_tarif = None
if "kaydedilen_tarifler" not in st.session_state:
    st.session_state.kaydedilen_tarifler = [] # Kaydedilenleri tutacağımız liste

# --- YAN MENÜ (SIDEBAR): KAYDEDİLEN TARİFLER ---
with st.sidebar:
    st.header("📌 Favori Tariflerim")
    if len(st.session_state.kaydedilen_tarifler) == 0:
        st.info("Henüz kaydedilmiş bir tarifin yok. Beğendiğin tarifleri buradan hızlıca bulabilirsin.")
    else:
        for i, kayitli_tarif in enumerate(st.session_state.kaydedilen_tarifler):
            # Expander (açılır kapanır kutu) ile şık bir görünüm
            with st.expander(kayitli_tarif.get("yemek_adi")):
                st.caption(f"⏱️ {kayitli_tarif.get('hazirlama_suresi')} | 📊 {kayitli_tarif.get('zorluk_derecesi')}")
                # Kaydedilen tarife tekrar gitme butonu
                if st.button("Görüntüle", key=f"git_btn_{i}", use_container_width=True):
                    st.session_state.secilen_tarif = kayitli_tarif
                    st.rerun()

# --- EKRAN 1: VERİ GİRİŞİ ---
if st.session_state.tarif_verisi is None and st.session_state.secilen_tarif is None:
    st.title("👨‍🍳 Yapay Zeka Şef: Ne Pişirsem?")
    st.markdown("Malzemelerini yaz veya fotoğrafını yükle, sana özel seçenekler sunalım!")

    tab1, tab2 = st.tabs(["📝 Metin ile Yaz", "📸 Fotoğraf Yükle"])

    malzeme_girdisi = None
    yuklenen_gorsel = None
    gorsel_objesi = None

    with tab1:
        malzeme_girdisi = st.text_area("Elindeki Malzemeler", placeholder="Örn: 2 domates, dolmalık biber, kıyma...", height=100)
    with tab2:
        yuklenen_gorsel = st.file_uploader("Malzemelerin fotoğrafını yükle", type=["jpg", "jpeg", "png"])
        if yuklenen_gorsel:
            gorsel_objesi = Image.open(yuklenen_gorsel)
            st.image(gorsel_objesi, caption="Yüklenen Malzemeler", use_container_width=True)

    if st.button("Tarif Seçenekleri Üret 🚀", type="primary", use_container_width=True):
        if not malzeme_girdisi and not yuklenen_gorsel:
            st.warning("Lütfen malzemeleri yazın veya fotoğraf yükleyin.")
        else:
            with st.spinner("Şef senin için harika seçenekler hazırlıyor..."):
                try:
                    st.session_state.tarif_verisi = tarif_uret(malzemeler_metni=malzeme_girdisi, gorsel=gorsel_objesi)
                    st.rerun()
                except Exception as e:
                    st.error(f"Bir aksilik çıktı: {e}")

# --- EKRAN 2: SEÇENEKLERİ LİSTELEME ---
elif st.session_state.tarif_verisi is not None and st.session_state.secilen_tarif is None:
    st.title("🍽️ Şefin Önerileri")
    st.markdown("Elindeki malzemelerle yapabileceğin tarifler aşağıda. Detayını görmek istediğini seç!")
    
    secenekler = st.session_state.tarif_verisi.get("secenekler", [])
    
    cols = st.columns(len(secenekler))
    for i, secenek in enumerate(secenekler):
        with cols[i]:
            st.info(f"### Seçenek {i+1}")
            st.subheader(secenek["yemek_adi"])
            st.write(secenek["kisa_aciklama"])
            if st.button("Bu Tarifi İncele 🔍", key=f"sec_btn_{i}", width='stretch'):
                st.session_state.secilen_tarif = secenek
                st.rerun()
                
    st.divider()
    if st.button("🔄 Yeni Malzemelerle Tekrar Dene"):
        st.session_state.tarif_verisi = None
        st.rerun()

# --- EKRAN 3: SEÇİLEN TARİF DETAYI ---
elif st.session_state.secilen_tarif is not None:
    tarif = st.session_state.secilen_tarif
    
    # Üst Menü: Geri Dön ve Kaydet Butonları yan yana
    col_geri, col_kaydet = st.columns([1, 1])
    with col_geri:
        if st.button("⬅️ Seçeneklere Dön"):
            st.session_state.secilen_tarif = None
            st.rerun()
            
    with col_kaydet:
        # Tarif zaten listede var mı kontrolü (Aynı şeyi iki kez kaydetmemek için)
        kayitli_mi = any(t.get("yemek_adi") == tarif.get("yemek_adi") for t in st.session_state.kaydedilen_tarifler)
        
        if not kayitli_mi:
            if st.button("💾 Bu Tarifi Kaydet", type="primary", use_container_width=True):
                st.session_state.kaydedilen_tarifler.append(tarif)
                st.toast('Tarif başarıyla kaydedildi! Sol menüden ulaşabilirsin.', icon='✅') # Sağ alttan çıkan şık bildirim
                st.rerun()
        else:
            st.button("✅ Bu Tarif Kaydedildi", disabled=True, use_container_width=True)

    st.title(f"🍽️ {tarif.get('yemek_adi')}")
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric(label="⏱️ Hazırlama Süresi", value=tarif.get('hazirlama_suresi', '-'))
    with col2:
        st.metric(label="📊 Zorluk Derecesi", value=tarif.get('zorluk_derecesi', '-'))
        
    st.divider()
    
    if tarif.get("eksik_temel_malzemeler"):
        st.warning(f"⚠️ **Dikkat! Bu tarif için elindekilere ek olarak şunlar da lazım:** \n\n" + 
                   ", ".join(tarif["eksik_temel_malzemeler"]))
    
    col_malzeme, col_tarif = st.columns([1, 2])
    
    with col_malzeme:
        st.subheader("🛒 Sendeki Malzemeler")
        for malzeme in tarif.get("kullanilan_eldeki_malzemeler", []):
            st.markdown(f"✅ {malzeme}")
            
    with col_tarif:
        st.subheader("👨‍🍳 Hazırlanışı")
        for i, adim in enumerate(tarif.get("hazirlanisi", [])):
            st.checkbox(adim, key=f"adim_detay_{i}")
            
    st.markdown("<br>", unsafe_allow_html=True)
    st.success(f"💡 **Şefin Ekstra Önerisi:** {tarif.get('sefin_onerisi', '')}")