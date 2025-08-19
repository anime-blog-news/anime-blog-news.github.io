# Anime News Blog

Ein automatischer Anime-News-Blog mit KI-generierten Inhalten und Bildern.

## Features

🎌 **Automatische News-Generierung**: Holt alle 30 Minuten neue Anime-Nachrichten von verschiedenen Quellen
🎨 **KI-generierte Bilder**: Jeder Artikel erhält automatisch ein passendes, KI-generiertes Bild
📱 **Responsive Design**: Funktioniert perfekt auf Desktop und Mobile
🔄 **Live Updates**: Echtzeit-Updates mit modernem React Frontend
🎯 **Verschiedene Kategorien**: News, Reviews, Filme, Community-Posts

## Technologie-Stack

- **Frontend**: React + Vite + Tailwind CSS + shadcn/ui
- **Backend**: Flask + SQLite
- **APIs**: Jikan API (MyAnimeList), OpenAI DALL-E für Bildgenerierung
- **Deployment**: Automatisches Deployment auf Cloud-Plattform

## Autoposter-System

Das System nutzt die Jikan API, um aktuelle Anime-Daten zu sammeln und daraus verschiedene Arten von Artikeln zu generieren:

- **News-Artikel**: Neue Staffeln, Ankündigungen
- **Reviews**: Bewertungen und Analysen
- **Seasonal Posts**: Saisonale Highlights
- **Community Posts**: Beliebte Anime und Trends

Für jeden Artikel wird automatisch ein passendes Bild mit DALL-E generiert, basierend auf dem Inhalt und der Kategorie.

## Installation

1. Repository klonen:
```bash
git clone https://github.com/username/anime-blog-news.github.io.git
cd anime-blog-news.github.io
```

2. Virtual Environment erstellen:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# oder
venv\Scripts\activate  # Windows
```

3. Dependencies installieren:
```bash
pip install -r requirements.txt
```

4. Umgebungsvariablen setzen:
```bash
export OPENAI_API_KEY="your-openai-api-key"
export OPENAI_API_BASE="https://api.openai.com/v1"
```

5. Server starten:
```bash
python src/main.py
```

## API Endpoints

- `GET /api/posts` - Alle Blog-Posts abrufen
- `POST /api/autoposter/run` - Autoposter manuell ausführen
- `GET /api/autoposter/status` - Autoposter-Status abrufen
- `POST /api/autoposter/sample` - Beispiel-Posts erstellen

## Automatisches Scheduling

Der Autoposter kann so konfiguriert werden, dass er alle 30 Minuten automatisch neue Posts erstellt. Dies erfolgt über Cron-Jobs oder Cloud-Scheduler.

## Lizenz

MIT License - Siehe LICENSE Datei für Details.

---

**Powered by AI** 🤖 | **Anime Data by Jikan API** 📊 | **Images by DALL-E** 🎨

