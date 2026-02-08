#!/bin/bash

PROJECT="quizbot"

echo "📁 Asosiy papka yaratilmoqda..."
mkdir -p $PROJECT/data/words
mkdir -p $PROJECT/data/questions

cd $PROJECT || exit

touch main.py database.py requirements.txt Dockerfile

echo "📄 requirements.txt yozildi"
cat <<EOF > requirements.txt
aiogram==3.4.1
aiosqlite==0.19.0
EOF

echo "🐳 Dockerfile yozildi"
cat <<EOF > Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["python", "main.py"]
EOF

echo "🧾 Namuna JSON fayllar yaratilmoqda..."

cat <<EOF > data/words/001.json
[
  {
    "word": "Apple",
    "translation": "Olma"
  }
]
EOF

cat <<EOF > data/questions/001.json
[
  {
    "question": "Apple",
    "answer": "Olma",
    "options": ["Anor", "Olma", "Nok", "Uzum"]
  }
]
EOF

echo "📂 Fayllar ochilmoqda..."

if [[ "$OSTYPE" == "darwin"* ]]; then
  open .
  open data/words/001.json
  open data/questions/001.json
else
  xdg-open .
  xdg-open data/words/001.json
  xdg-open data/questions/001.json
fi

echo "✅ Tayyor! Endi JSON’larni to‘ldiring."
#!/bin/bash

# Papka nomi
PROJECT_NAME="quizbot"

echo "📁 Papka yaratilmoqda..."
mkdir -p $PROJECT_NAME
cd $PROJECT_NAME || exit

echo "📄 Fayllar yaratilmoqda..."

touch main.py
touch database.py
touch requirements.txt
touch Dockerfile

echo "📝 requirements.txt yozilmoqda..."
cat <<EOF > requirements.txt
aiogram==3.4.1
aiosqlite==0.19.0
EOF

echo "🐳 Dockerfile yozilmoqda..."
cat <<EOF > Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]
EOF

echo "✅ Tayyor!"
echo "📂 Fayllar ochilmoqda..."

# macOS uchun
if [[ "$OSTYPE" == "darwin"* ]]; then
    open .
    open main.py
    open database.py
    open requirements.txt
    open Dockerfile
else
    # Linux uchun
    xdg-open .
    xdg-open main.py
    xdg-open database.py
    xdg-open requirements.txt
    xdg-open Dockerfile
fi


