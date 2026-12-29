import os, json, streamlit as st
from supabase import create_client, Client

SPK_SHORT = (
    "⚠️ **YASAL UYARI:** Burada yer alan yatırım bilgi, yorum ve algoritmik tarama sonuçları "
    "**yatırım danışmanlığı kapsamında değildir.** Teknik veriler ve istatistiksel çıktılar genel "
    "bilgilendirme amaçlı olup alım-satım tavsiyesi niteliği taşımaz."
)

SPK_FULL = """
**OMNİPULSE TRADING — KULLANIM KOŞULLARI VE SPK YASAL UYARISI**

1. **SPK Yasal Uyarısı:** Platform, 6362 sayılı Sermaye Piyasası Kanunu kapsamında yetkilendirilmiş bir yatırım kuruluşu veya aracı kurum değildir. Sunulan tarama sonuçları, grafikler ve istatistiksel çıktılar kişiye özel yatırım tavsiyesi veya getiri garantisi taşımaz.
2. **Veri Gecikmesi:** Piyasa verileri üçüncü taraf sağlayıcılardan temin edilmekte olup en az 15 dakika gecikmeli olabilir.
3. **KVKK:** Üyelik bilgileriniz ve portföy kayıtlarınız yalnızca hesabınıza özel hizmet sunulması amacıyla şifreli veri tabanında saklanır; üçüncü taraflarla paylaşılmaz.
"""

def _get_sb() -> Client | None:
    url = st.secrets.get("SUPABASE_URL", "").strip()
    key = st.secrets.get("SUPABASE_KEY", "").strip()
    if not url or not key:
        return None
    c=create_client(url, key); tok=st.session_state.get(chr(115)+chr(98)+chr(95)+chr(97)+chr(99)+chr(99)+chr(101)+chr(115)+chr(115)+chr(95)+chr(116)+chr(111)+chr(107)+chr(101)+chr(110), chr(32).strip()); c.postgrest.auth(tok) if tok else None; return c

def _seed_admin_portfolio(sb: Client, user_id: str):
    try:
        res = sb.table("user_portfolios").select("user_id, portfoy_data").eq("user_id", user_id).execute()
        rows = res.data or []
        raw_pf = st.secrets.get("PORTFOY_JSON", "")
        initial_pf = json.loads(raw_pf) if raw_pf else {"islemler": [], "hedefler": {}}
        if not rows:
            sb.table("user_portfolios").insert({"user_id": user_id, "portfoy_data": initial_pf}).execute()
        elif not (rows[0].get("portfoy_data") or {}).get("islemler") and initial_pf.get("islemler"):
            sb.table("user_portfolios").update({"portfoy_data": initial_pf}).eq("user_id", user_id).execute()
    except Exception:
        pass

def _ensure_profile(sb: Client, user_id: str, email: str, full_name: str = "") -> dict:
    admin_email = st.secrets.get("ADMIN_EMAIL", "").strip().lower()
    is_admin = bool(admin_email and email.strip().lower() == admin_email)
    default_plan = "admin" if is_admin else "free"
    fallback = {
        "id": user_id,
        "email": email,
        "full_name": full_name or email.split("@")[0],
        "plan": default_plan,
        "is_active": True,
    }
    try:
        res = sb.table("user_profiles").select("*").eq("id", user_id).execute()
        rows = res.data or []
        if rows:
            prof = rows[0]
            if is_admin and prof.get("plan") != "admin":
                try:
                    sb.table("user_profiles").update({"plan": "admin"}).eq("id", user_id).execute()
                except Exception:
                    pass
                prof["plan"] = "admin"
            if is_admin:
                _seed_admin_portfolio(sb, user_id)
            return prof
        try:
            sb.table("user_profiles").insert({
                "id": user_id,
                "email": email,
                "full_name": fallback["full_name"],
                "plan": default_plan,
                "is_active": True,
            }).execute()
        except Exception:
            pass
        if is_admin:
            _seed_admin_portfolio(sb, user_id)
        return fallback
    except Exception:
        return fallback

def require_auth() -> dict | None:
    sb = _get_sb()
    if sb is None:
        return {"id": "local", "email": "local@omnipulse", "plan": "admin", "is_active": True}

    if "auth_user" in st.session_state and st.session_state["auth_user"]:
        return st.session_state["auth_user"]

    st.markdown("## 🔐 OmniPulse Trading — Üye Girişi")
    t_login, t_signup = st.tabs(["🔑 Giriş Yap", "📝 Üye Ol"])

    with t_login:
        with st.form("login_form"):
            email = st.text_input("E-posta")
            password = st.text_input("Şifre", type="password")
            submitted = st.form_submit_button("Giriş Yap", use_container_width=True)
        if submitted:
            try:
                auth_res = sb.auth.sign_in_with_password({"email": email.strip(), "password": password})
                user = auth_res.user
                prof = _ensure_profile(sb, user.id, user.email or email.strip(), (user.user_metadata or {}).get("full_name", ""))
                if not prof.get("is_active", True):
                    st.error("Hesabınız pasif durumdadır. Yönetici ile iletişime geçin.")
                    st.stop()
                st.session_state["auth_user"] = prof
                st.session_state["sb_access_token"] = auth_res.session.access_token if auth_res.session else ""
                st.rerun()
            except Exception as e:
                st.error(f"Giriş başarısız: {e}")

    with t_signup:
        with st.form("signup_form"):
            full_name = st.text_input("Ad Soyad")
            new_email = st.text_input("E-posta")
            new_pass = st.text_input("Şifre (en az 6 karakter)", type="password")
            terms_ok = st.checkbox("SPK Yasal Uyarısı ve Kullanım Koşullarını okudum, kabul ediyorum.")
            reg_sub = st.form_submit_button("Üye Ol", use_container_width=True)
        with st.expander("📄 SPK Yasal Uyarısı ve Kullanım Koşulları Tam Metni"):
            st.markdown(SPK_FULL)
        if reg_sub:
            if not terms_ok:
                st.warning("Devam etmek için SPK Yasal Uyarısı ve Kullanım Koşullarını onaylamalısınız.")
            elif new_email.strip().lower() == "trading@newsletter.vestawood.eu":
                st.error("Bu e-posta adresi ile yeni üyelik oluşturulamaz.")
            else:
                try:
                    s_res = sb.auth.sign_up({
                        "email": new_email.strip(),
                        "password": new_pass,
                        "options": {"data": {"full_name": full_name.strip()}},
                    })
                    # Güvenlik: yalnızca Supabase'in gerçek oturum verdiği kayıt giriş sayılır (formdaki e-postaya güvenilmez)
                    if s_res.user and s_res.session:
                        sb.postgrest.auth(s_res.session.access_token)
                        prof = _ensure_profile(sb, s_res.user.id, s_res.user.email, full_name.strip())
                        if not prof.get("is_active", True):
                            st.error("Hesabınız pasif durumdadır. Yönetici ile iletişime geçin.")
                            st.stop()
                        st.session_state["auth_user"] = prof
                        st.session_state["sb_access_token"] = s_res.session.access_token
                        st.success("Kayıt tamamlandı! Yönlendiriliyorsunuz...")
                        st.rerun()
                    else:
                        st.info("Kayıt isteği alındı. E-posta adresinize gelen onay bağlantısını açtıktan sonra "
                                "**Giriş Yap** sekmesinden giriş yapın.")
                except Exception as e:
                    st.error(f"Kayıt hatası: {e}")

    st.info(SPK_SHORT)
    st.stop()

def load_user_portfolio(user_id: str) -> dict | None:
    sb = _get_sb()
    if sb is None or user_id == "local":
        return None
    try:
        res = sb.table("user_portfolios").select("portfoy_data").eq("user_id", user_id).execute()
        rows = res.data or []
        if rows and isinstance(rows[0].get("portfoy_data"), dict):
            return rows[0]["portfoy_data"]
    except Exception:
        pass
    return None

def save_user_portfolio(user_id: str, pf_dict: dict) -> bool:
    sb = _get_sb()
    if sb is None or user_id == "local":
        return False
    try:
        res = sb.table("user_portfolios").select("user_id").eq("user_id", user_id).execute()
        if res.data:
            sb.table("user_portfolios").update({"portfoy_data": pf_dict}).eq("user_id", user_id).execute()
        else:
            sb.table("user_portfolios").insert({"user_id": user_id, "portfoy_data": pf_dict}).execute()
        return True
    except Exception:
        return False

def render_admin_panel():
    sb = _get_sb()
    st.subheader("👑 Üye ve Yetki Yönetimi")
    if sb is None:
        st.warning("Supabase bağlantısı bulunamadı.")
        return
    try:
        res = sb.table("user_profiles").select("*").order("created_at", desc=True).execute()
        users = res.data or []
        if not users:
            st.info("Henüz kayıtlı üye bulunmuyor.")
            return
        for u in users:
            c1, c2, c3, c4 = st.columns([3, 2, 2, 2])
            c1.write(f"**{u.get('full_name') or '-'}**\n\n{u.get('email')}")
            c2.write(f"Plan: **`{u.get('plan', 'free').upper()}`**")
            if u.get("plan") != "admin":
                new_plan = "pro" if u.get("plan") == "free" else "free"
                if c3.button(f"{new_plan.upper()} Yap", key=f"plan_{u['id']}"):
                    sb.table("user_profiles").update({"plan": new_plan}).eq("id", u["id"]).execute()
                    st.rerun()
                act = u.get("is_active", True)
                if c4.button("Pasif Yap" if act else "Aktif Yap", key=f"act_{u['id']}"):
                    sb.table("user_profiles").update({"is_active": not act}).eq("id", u["id"]).execute()
                    st.rerun()
            st.divider()
    except Exception as e:
        st.error(f"Üye listesi yüklenemedi: {e}")

def render_spk_footer():
    st.divider()
    st.caption(SPK_SHORT)
