import streamlit as st
import subprocess, sys
import os

try:
    from pypdf import PdfReader
    from google import genai
except ModuleNotFoundError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pypdf", "google-genai"])
    from pypdf import PdfReader
    from google import genai

# إعداد الصفحة من اليمين للشمال
st.set_page_config(page_title="ملخص المحاضرات الذكي", page_icon="📚", layout="centered")
st.title("📚 ملخص المحاضرات الذكي")
st.write("ارفع ملف الـ PDF بتاع المحاضرة وهلخصهولك فوراً بالذكاء الاصطناعي!")

# قراءة الـ API Key من الإعدادات السرية (عشان محدش يسرقه لما ترفع الكود)
API_KEY = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=API_KEY)

# زرار رفع الملف
uploaded_file = st.file_uploader("اختار ملف المحاضرة (PDF)", type=["pdf"])

if uploaded_file is not None:
    if st.button("لخّص المحاضرة الآن 🚀"):
        with st.spinner("جاري قراءة الملف والتلخيص... ثواني"):
            reader = PdfReader(uploaded_file)
            pdf_text = ""
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    pdf_text += text + "\n"

            if not pdf_text.strip():
                st.error("الملف ده مفهوش نص مقروء (ممكن يكون عبارة عن صور).")
            else:
                prompt = f"""
                لخص المحاضرة التالية باللغة العربية بطريقة سهلة ومنظمة على شكل:
                1. أهم الأفكار الرئيسية في نقاط.
                2. أهم المصطلحات وتعريفها باختصار.
                النص:
                {pdf_text}
                """
                models_to_try = [
                    "gemini-3.5-flash-lite",
                    "gemini-3.5-flash",
                    "gemini-3.6-flash",
                    "gemini-3.1-flash-lite",
                ]
                response = None
                for m in models_to_try:
                    try:
                        response = client.models.generate_content(model=m, contents=prompt)
                        break
                    except Exception:
                        continue

                if response and response.text:
                    st.success("تم التلخيص بنجاح!")
                    st.markdown(response.text)
                else:
                    st.error("كل الموديلات مشغولة حالياً، جرب تاني بعد دقيقة.")
