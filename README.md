# مشروع: Smart Multi-language Chat + RAG (عربي/إنجليزي)

قالب مشروع تطبيق ويب متعدد اللغات يجمع واجهة Next.js وBackend FastAPI وRAG محلي (sentence-transformers + FAISS).

محتوى القالب:
- frontend/ : تطبيق Next.js (React) مع واجهة دردشة بسيطة ودعم i18n (en/ar).
- backend/ : FastAPI مع نقطتي نهاية:
  - POST /chat  => إرسال رسالة واستدعاء LLM مع سياق من RAG.
  - POST /docs/upload => رفع مستند نصي(.txt/.md) وفهرسته في FAISS.
- .devcontainer/ : إعدادات GitHub Codespaces prebuilds.
- .github/codespaces/prebuilds.yml : ملف prebuilds.

متغيرات بيئة مطلوبة (backend):
- OPENAI_API_KEY=...  (اختياري، إن أردت استخدام OpenAI لجلب الإجابات)
- OPENAI_MODEL=gpt-4o-mini أو gpt-4o أو gpt-3.5-turbo
- FAISS_INDEX_PATH=./backend/data/faiss.index
- DATA_DIR=./backend/data

تشغيل محلي (تطوير)
1. Backend
   - افتح مجلد backend
   - أنشئ بيئة افتراضية Python، ثم:
     pip install -r requirements.txt
   - شغّل:
     export OPENAI_API_KEY="..."  # إن أردت
     mkdir -p data
     uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

2. Frontend
   - افتح مجلد frontend
   - npm install
   - npm run dev
   - افتح http://localhost:3000

ملاحظات
- رفع الملفات المدعوم حالياً: .txt و.md — يمكن توسيع المعالجات لـ PDF لاحقاً.
- RAG: يستخدم نموذج embeddings من sentence-transformers (all-MiniLM-L6-v2) متعدد اللغات، جيد للعربية والإنجليزية.
- تأكد من وجود مساحة كافية عند بناء FAISS على بعض بيئات CI.

إذا أردت أرفع هذا القالب كمستودع GitHub وأُهيئ prebuilds وأقوم بتهيئة Codespace، أعطني اسم المستودع (owner/repo) وسأقوم بإنشائه وبدء الدفع.
