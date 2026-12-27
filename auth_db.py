"""OmniPulse Trading — Supabase multi-user authentication & portfolio sync.

Requisitos (st.secrets):
    SUPABASE_URL, SUPABASE_KEY, ADMIN_EMAIL
"""

from __future__ import annotations

import json
from typing import Any, Dict, Optional

import streamlit as st


def _supabase_client():
    """Retorna um cliente Supabase autenticado ou None se secrets não existirem."""
    try:
        from supabase import create_client  # type: ignore

        url = st.secrets.get("SUPABASE_URL", "")
        key = st.secrets.get("SUPABASE_KEY", "")
        if not url or not key:
            return None
        return create_client(url, key)
    except Exception:
        return None


SPK_DISCLAIMER_TURKCE = """
### ⚠️ SPK Yasal Uyarısı ve Kullanım Koşulları

**OmniPulse Trading** uygulaması, yalnızca bilgi amaçlıdır ve **yatırım tavsiyesi değildir**.  
Uygulama tarafından sunulan analizler, sinyaller, portföy dağılımları ve diğer içerikler;

1. **SPK (Sermaye Piyasası Kurulu) düzenlemesine bağlı bir yatırım danışmanlığı hizmeti değildir.**
2. **Kişisel bir yatırım tavsiyesi veya şemsiye kapşesinde bir araç değildir.**
3. Geçmiş performans, gelecek getirileri garantilemez.
4. BIST 100 ve diğer enstrümanlardaki işlemler risklidir; başınızdaki sermaye tamamen kaybolabilir.

**Kullanım Koşulları:**
- Uygulamayı 18 yaş üzerinde ve yetkinlik sahibi bireyler kullanmalıdır.
- Veriler Yahoo Finance gibi açık kaynaklardan (~15 dk gecikmeli) alınabilir ve hatalı olabilir.
- Kullanıcılar, kendi kararlarının ve kayıplarının tam sorumluluğunu kabul eder.
- Verilerinizin KVKK (Kişisel Verilerin Korunması Kanonu) kapsamında şifreli olarak saklanmasını kabul edersiniz.

Onay kutusu işaretleyerek bu koşulları kabul etmiş sayılırsınız.
"""


def _fetch_or_create_profile(sb, user, full_name: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """Kullanıcı profilini Supabase’ten çeker veya yeni oluşturur."""
    uid = user.id
    email = user.email or ""
    admin_email = st.secrets.get("ADMIN_EMAIL", "")
    is_admin = email.lower() == admin_email.lower()
    plan = "admin" if is_admin else "free"

    # 1. Fetch existing profile using .execute() and inspect res.data as a list
    try:
        resp = sb.table("user_profiles").select("*").eq("id", uid).execute()
        rows = resp.data or []
        if rows:
            profile = rows[0]
            if is_admin and profile.get("plan") != "admin":
                sb.table("user_profiles").update({"plan": "admin"}).eq("id", uid).execute()
                profile["plan"] = "admin"
            return {
                "id": profile["id"],
                "email": profile.get("email", email),
                "full_name": profile.get("full_name", full_name or ""),
                "plan": profile.get("plan", plan),
                "is_active": profile.get("is_active", True),
            }
    except Exception as e:
        if not is_admin:
            st.error(str(e))
            return None
        # Admin: fall through to insert / in-memory fallback instead of blocking login

    # 2. No row exists — insert it
    try:
        sb.table("user_profiles").insert({
            "id": uid,
            "email": email,
            "full_name": full_name or "",
            "plan": plan,
            "is_active": True,
        }).execute()
        return {"id": uid, "email": email, "full_name": full_name or "", "plan": plan, "is_active": True}
    except Exception as e:
        # Admin login fallback: never block admin login even if DB is unavailable
        if is_admin:
            return {"id": uid, "email": email, "plan": "admin", "is_active": True}
        st.error(str(e))
        return None


def require_auth() -> Optional[Dict[str, Any]]:
    """Gerekirse giriş ekranını gösterir ve kullanıcı profilini döndürür."""
    if st.session_state.get("supabase_user"):
        return st.session_state["supabase_user"]

    sb = _supabase_client()
    if sb is None:
        st.error("Supabase yapılandırması eksik (SUPABASE_URL / SUPABASE_KEY).")
        st.stop()

    st.title("🔐 OmniPulse Trading — Giriş Yap / Üye Ol")
    tab_login, tab_signup = st.tabs(["🔑 Giriş Yap", "📝 Üye Ol"])

    user_info = None

    with tab_login:
        email = st.text_input("E-posta", key="login_email")
        password = st.text_input("Şifre", type="password", key="login_password")
        if st.button("Giriş yap", type="primary", key="login_btn"):
            try:
                resp = sb.auth.sign_in_with_password({"email": email, "password": password})
                if resp.user:
                    user_info = _fetch_or_create_profile(sb, resp.user)
                    if user_info:
                        st.session_state["supabase_user"] = user_info
                        st.success("Giriş başarılı.")
                        st.rerun()
                    else:
                        st.error("Profil oluşturulamadı. Yöneticiyle iletişime geçin.")
                else:
                    st.error("Giriş başarısız.")
            except Exception as e:
                st.error(f"Giriş hatası: {e}")

    with tab_signup:
        full_name = st.text_input("Ad Soyad", key="signup_name")
        email_s = st.text_input("E-posta", key="signup_email")
        password_s = st.text_input("Şifre", type="password", key="signup_password")
        onay = st.checkbox(
            '"SPK Yasal Uyarısı ve Kullanım Koşullarını okudum, kabul ediyorum"',
            key="signup_onay",
        )
        with st.expander("📄 SPK Yasal Uyarısı ve Kullanım Koşulları (tam metin)"):
            st.markdown(SPK_DISCLAIMER_TURKCE)

        if st.button("Üye ol", type="primary", key="signup_btn"):
            if not onay:
                st.error("Lütfen SPK uyarısını onaylayın.")
            elif not full_name or not email_s or not password_s:
                st.error("Tüm alanları doldurun.")
            else:
                try:
                    resp = sb.auth.sign_up(
                        {
                            "email": email_s,
                            "password": password_s,
                            "options": {"data": {"full_name": full_name}},
                        }
                    )
                    if resp.user:
                        user_info = _fetch_or_create_profile(
                            sb, resp.user, full_name=full_name
                        )
                        if user_info:
                            st.session_state["supabase_user"] = user_info
                            st.success("Kayıt başarılı. Hoş geldiniz!")
                            st.rerun()
                        else:
                            st.error(
                                "Kullanıcı oluşturuldu ancak profil kaydı yapılamadı."
                            )
                    else:
                        st.error(
                            "Kayıt başarısız (e-posta zaten kayıtlı olabilir)."
                        )
                except Exception as e:
                    st.error(f"Kayıt hatası: {e}")

    st.stop()
    return None


def load_user_portfolio(user_id: str) -> Optional[Dict[str, Any]]:
    """Kullanıcının portföyünü Supabase’ten yükler."""
    sb = _supabase_client()
    if sb is None:
        return None
    try:
        resp = (
            sb.table("user_portfolios")
            .select("portfoy_data")
            .eq("user_id", user_id)
            .execute()
        )
        if resp.data:
            return resp.data[0]["portfoy_data"]
        return None
    except Exception:
        return None


def save_user_portfolio(user_id: str, pf_dict: Dict[str, Any]) -> bool:
    """Kullanıcının portföyünü Supabase’de kaydeder (upsert)."""
    sb = _supabase_client()
    if sb is None:
        return False
    try:
        sb.table("user_portfolios").upsert(
            {"user_id": user_id, "portfoy_data": pf_dict}
        ).execute()
        return True
    except Exception:
        return False


def render_admin_panel() -> None:
    """Yalnızca plan == 'admin' kullanıcılar için yönetim paneli."""
    sb = _supabase_client()
    if sb is None:
        st.error("Supabase yapılandırması eksik.")
        return

    st.subheader("👑 Admin Panel")
    st.caption("Tüm kullanıcı profillerini yönetebilirsiniz.")

    try:
        resp = sb.table("user_profiles").select(
            "id, email, full_name, plan, is_active, created_at"
        ).execute()
        users = resp.data or []
    except Exception as e:
        st.error(f"Kullanıcılar yüklenemedi: {e}")
        return

    if not users:
        st.info("Henüz kayıtlı kullanıcı yok.")
        return

    for u in users:
        cols = st.columns([3, 2, 2, 2, 2, 1])
        cols[0].write(u.get("email", ""))
        cols[1].write(u.get("full_name", ""))
        cols[2].write(u.get("plan", "free"))
        cols[3].write("Aktif" if u.get("is_active") else "Pasif")

        plan_opts = ["free", "pro", "admin"]
        current_plan = u.get("plan", "free")
        new_plan = cols[4].selectbox(
            "Plan",
            plan_opts,
            index=plan_opts.index(current_plan) if current_plan in plan_opts else 0,
            key=f"plan_{u['id']}",
        )
        active = cols[5].checkbox(
            "Aktif", value=bool(u.get("is_active")), key=f"active_{u['id']}"
        )

        if st.button("💾 Kaydet", key=f"save_{u['id']}"):
            try:
                sb.table("user_profiles").update(
                    {"plan": new_plan, "is_active": active}
                ).eq("id", u["id"]).execute()
                st.success("Güncellendi.")
                st.rerun()
            except Exception as e:
                st.error(f"Güncelleme hatası: {e}")


def render_spk_footer() -> None:
    """Alt kısma SPK yasal uyarısını ekler."""
    st.markdown("---")
    st.caption(SPK_DISCLAIMER_TURKCE[:500] + "...")
    st.caption(
        "OmniPulse Trading — Yatırım tavsiyesi değildir. SPK / KVKK kapsamında bilgi amaçlıdır."
    )