# 🟦 heollama

> ollama עם תמיכה מובנית בעברית — כל הודעה בעברית מתורגמת לאנגלית לפני שליחה למודל.

---

## התקנה

### דרישות מוקדמות
- [ollama](https://ollama.com) מותקן ועובד
- Python 3.x

### התקן כ-CLI גלובלי
```bash
chmod +x install.sh
./install.sh
```

### או הרץ ישירות
```bash
python3 heollama.py <model>
```

---

## שימוש

```bash
heollama llama3
heollama mistral
heollama phi3
heollama gemma2
```

---

## איך זה עובד?

```
אתה כותב בעברית
       ↓
heollama מזהה עברית
       ↓
מתרגם לאנגלית דרך ollama עצמו
       ↓
שולח למודל באנגלית
       ↓
מקבל תגובה
```

> **תרגום חכם**: heollama משתמש באותו מודל שבחרת כדי לתרגם — אין צורך ב-API חיצוני!

---

## פקודות

| פקודה | תיאור |
|-------|--------|
| `/exit` | יציאה מהתוכנית |
| `/quit` | יציאה מהתוכנית |
| `Ctrl+C` | יציאה מהתוכנית |

---

## דוגמה

```
>>> מה זה בינה מלאכותית?
🔄 מתרגם עברית לאנגלית...
📝 תרגום: What is artificial intelligence?
⏳ ממתין לתגובה מ-llama3...

llama3:
Artificial intelligence (AI) refers to the simulation of human intelligence...
```
