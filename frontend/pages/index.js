import { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import Head from 'next/head';
import { useRouter } from 'next/router';

export default function Home() {
  const [messages, setMessages] = useState([
    { role: 'system', text: 'مرحبًا! ارسل سؤالك، وسأحاول المساعدة.' }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [lang, setLang] = useState('ar');
  const fileRef = useRef(null);
  const router = useRouter();

  useEffect(() => {
    if (router.locale) {
      setLang(router.locale);
    }
  }, [router.locale]);

  async function sendMessage() {
    if (!input.trim()) return;
    const userMsg = { role: 'user', text: input };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setLoading(true);
    try {
      const res = await axios.post('/api/chat', {
        message: input,
        language: lang
      });
      const bot = { role: 'bot', text: res.data.reply, sources: res.data.sources || [] };
      setMessages(prev => [...prev, bot]);
    } catch (err) {
      const bot = { role: 'bot', text: 'خطأ في الاتصال بالخادم.' };
      setMessages(prev => [...prev, bot]);
    } finally {
      setLoading(false);
    }
  }

  async function uploadDocs(e) {
    e.preventDefault();
    const file = fileRef.current.files[0];
    if (!file) return alert('اختر ملفًا (txt أو md)');
    const fd = new FormData();
    fd.append('file', file);
    const res = await axios.post('/api/docs/upload', fd, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    alert(res.data.detail || 'File uploaded');
  }

  return (
    <div className="container" dir={lang === 'ar' ? 'rtl' : 'ltr'}>
      <Head>
        <title>Smart Chat (Arabic + Multilang)</title>
      </Head>
      <h2>{lang === 'ar' ? 'محادثة ذكية' : 'Smart Chat'}</h2>
      <div className="chat">
        {messages.map((m, i) => (
          <div key={i} className={`message ${m.role === 'user' ? 'user' : m.role === 'bot' ? 'bot' : ''}`}>
            <div><strong>{m.role === 'user' ? (lang === 'ar' ? 'أنت' : 'You') : (m.role === 'bot' ? (lang === 'ar' ? 'المساعد' : 'Assistant') : '')}</strong></div>
            <div>{m.text}</div>
            {m.sources && m.sources.length > 0 && (
              <div style={{marginTop:6, fontSize:12, color:'#333'}}>
                <em>{lang === 'ar' ? 'المصادر:' : 'Sources:'}</em>
                <ul>
                  {m.sources.map((s, idx) => (<li key={idx}><a href={s.link || '#'} target="_blank" rel="noreferrer">{s.title || s.id}</a></li>))}
                </ul>
              </div>
            )}
          </div>
        ))}
      </div>

      <div className="controls">
        <select value={lang} onChange={(e)=>setLang(e.target.value)}>
          <option value="ar">العربية</option>
          <option value="en">English</option>
        </select>
        <textarea value={input} onChange={(e)=>setInput(e.target.value)} placeholder={lang === 'ar' ? 'اكتب سؤالك هنا...' : 'Type your question...'} />
        <button onClick={sendMessage} disabled={loading}>{loading ? (lang === 'ar' ? 'جاري...' : 'Sending...') : (lang === 'ar' ? 'أرسل' : 'Send')}</button>
      </div>

      <hr />
      <form onSubmit={uploadDocs}>
        <input ref={fileRef} type="file" accept=".txt,.md" />
        <button type="submit">{lang === 'ar' ? 'رفع وفهرسة المستند' : 'Upload & Index'}</button>
      </form>
    </div>
  )
}
