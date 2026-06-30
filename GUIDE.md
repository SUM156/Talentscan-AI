# 📖 GUIDE.md — Run This Project & Upload to GitHub (Step by Step)

Ye guide aapko 2 cheezain sikhayegi:
1. Project ko apne computer pe chala kar test (dry run) kaise karna hai
2. Project ko GitHub pe upload kaise karna hai

Har command ko **ek ek karke** terminal mein copy-paste karein.

---

## ✅ Part 1 — Project Ko Local Pe Chalana (Dry Run)

### Step 1: Python check karein
Aapke computer mein Python 3.10 ya usse upar hona chahiye.
```bash
python3 --version
```

### Step 2: Project folder mein jayein
```bash
cd talentscan-ai
```

### Step 3: Virtual environment banayein (isolated Python setup)
Ye step zaroori hai taake ye project ke packages aapke baqi system se mix na hon.
```bash
python3 -m venv venv
```

Ab us environment ko "activate" karein:
- **Mac/Linux:**
  ```bash
  source venv/bin/activate
  ```
- **Windows:**
  ```bash
  venv\Scripts\activate
  ```
Activate hone ke baad terminal ke shuru mein `(venv)` likha dikhega.

### Step 4: Dependencies install karein
```bash
pip install -r requirements.txt -r requirements-dev.txt
```
Ye command saari zaroori libraries (Streamlit, FastAPI, pypdf, wagera) install kar degi.

### Step 5: Tests chala kar verify karein ke sab kaam kar raha hai
```bash
pytest tests/ -v
```
Agar sab tests green (`PASSED`) aayein, matlab code sahi se kaam kar raha hai. ✅

### Step 6: App ko chalayein (UI)
```bash
streamlit run src/main.py
```
Browser khud khul jayega: `http://localhost:8501`
Yahan se aap resume upload kar sakte hain, dekh sakte hain, job matching aur analytics use kar sakte hain.

### Step 7 (Optional): API bhi chalayein
Naya terminal tab/window kholain, phir wahan bhi `venv` activate karein, phir:
```bash
uvicorn src.api:app --reload
```
Browser mein jayein: `http://localhost:8000/docs`
Yahan se aap directly API endpoints test kar sakte hain (Swagger UI).

### Step 8: App band karna
Terminal mein `Ctrl + C` dabayein.

---

## 🐳 Alternative: Docker Se Chalana (agar Docker installed hai)

```bash
docker compose up -d --build
```
- UI: `http://localhost:8501`
- API: `http://localhost:8000/docs`

Band karne ke liye:
```bash
docker compose down
```

---

## ✅ Part 2 — GitHub Pe Upload Karna

### Step 1: GitHub pe naya repository banayein
1. https://github.com pe jayein aur login karein
2. Top-right "+" button > "New repository"
3. Repository ka naam dein: `talentscan-ai`
4. **Important:** README, .gitignore, license ko "add" mat karein (kyunke wo already project mein maujood hain)
5. "Create repository" dabayein

### Step 2: Apne project folder mein Git initialize karein
Terminal mein project folder ke andar jayein, phir:
```bash
git init
git add .
git commit -m "Initial commit: TalentScan AI"
```

### Step 3: Branch ka naam "main" set karein
```bash
git branch -M main
```

### Step 4: Apne GitHub repo ko "remote" ke tor pe connect karein
(Apna username yahan replace karein)
```bash
git remote add origin https://github.com/<your-username>/talentscan-ai.git
```

### Step 5: Code push karein
```bash
git push -u origin main
```
GitHub aapse login/token maang sakta hai — agar password kaam na kare to
GitHub > Settings > Developer Settings > Personal Access Tokens se ek token
bana kar password ki jagah use karein.

### Step 6: Verify karein
Apna repo browser mein khol kar dekh lein — saari files (src/, tests/, README.md, etc.) wahan dikhni chahiye.

### Step 7: Future changes push karna (jab bhi code update karein)
```bash
git add .
git commit -m "Describe what you changed"
git push
```

---

## 🔁 Quick Recap (sab commands ek jagah)

```bash
# Local run
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
pytest tests/ -v
streamlit run src/main.py

# GitHub upload
git init
git add .
git commit -m "Initial commit: TalentScan AI"
git branch -M main
git remote add origin https://github.com/<your-username>/talentscan-ai.git
git push -u origin main
```

Bus itna hi — project ab chal bhi raha hai aur GitHub pe bhi mojood hai. 🎉
