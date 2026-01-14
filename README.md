# 🎵 Spotify Data Analyzer

## 🎯 Project Overview
The main goal of this project is to collect, clean, and analyze musical data from the Spotify API. Instead of simply fetching data, the system implements an **ETL pipeline** (Extract, Transform, Load) and utilizes **Redis caching** to optimize performance and respect API rate limits.

It serves as a demonstration of backend skills, data engineering, and containerization.

---

## ⚡ Core Architecture: "Performance & Reliability"
- **Smart Caching Layer:** Redis integration intercepts API requests. If data exists in cache, it's served instantly (< 200ms) instead of hitting Spotify servers (3–5s).
- **Batch Processing:** Smart batching logic handles API pagination limits, ensuring no data loss when fetching 100+ tracks.
- **Data Enrichment:** Raw JSON is transformed into structured Pandas DataFrames with calculated features (duration in minutes, release dates).
- **Automated Visualization:** Generates statistical charts using Matplotlib and Seaborn.
- **Containerized Environment:** Docker Compose orchestrates Redis and Python app for consistent deployment.

---

## ✨ Features
- **REST API Integration:** Server-to-Server authentication using Spotify Client Credentials Flow
- **High-performance Caching:** Redis for sub-millisecond data access
- **Data Engineering:** Pandas for data cleaning, merging, and CSV export
- **Visual Analytics:** Automatic generation of `.png` reports
- **Containerization:** Full Docker support with multi-service orchestration

---

## 🚀 Quick Start / Installation

### Prerequisites
- Docker  
- Docker Compose  
(latest versions recommended)

---

### Method: Using Docker (Recommended) 🐳

#### 1. Clone Repository
```bash
git clone https://github.com/yourusername/spotify-data-analyzer.git
cd spotify-data-analyzer
```

#### 2. Configure Environment
Create a `.env` file in the root directory:

```env
SPOTIFY_CLIENT_ID=your_actual_spotify_id_here
SPOTIFY_CLIENT_SECRET=your_actual_spotify_secret_here
```

Get these credentials from Spotify Developer Dashboard.

#### 3. Build and Run
```bash
docker-compose up --build
```

#### 4. Check Results
After execution completes, check your project folder for:

- 📄 `tracks.csv` — Complete dataset  
- 📊 `popularity_hist.png` — Popularity distribution chart  
- 📈 `scatter_plot.png` — Duration vs Popularity correlation  
- 📊 `popularity_mean_bar.png` — Album popularity ranking  

---

## 📂 Project Structure
```text
spotify-analysis/
├── main.py                # Core ETL Logic (API -> Redis -> Pandas -> CSV)
├── analysis.py            # Visualization Logic (CSV -> PNG Charts)
├── requirements.txt       # Python dependencies
├── Dockerfile             # Python environment setup
├── docker-compose.yml     # Infrastructure orchestration
├── .env                   # Secrets (Excluded from Git)
├── tracks.csv             # Output Data
└── README.md              # Documentation
```

---

## 🐳 Docker Configuration

### Docker Compose Services
```yaml
version: '3.8'

services:
  redis-db:
    image: redis:latest
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 3s
      retries: 5

  spotify-app:
    build: .
    depends_on:
      redis-db:
        condition: service_healthy
    volumes:
      - .:/app
    env_file:
      - .env
```

### Dockerfile
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD python main.py && python analysis.py
```

---

## 🔌 Spotify API Endpoints Used

### Authentication
- `POST /api/token` — Client Credentials flow for server-to-server authentication

### Data Retrieval
- `GET /v1/search` — Search for artists by name
- `GET /v1/artists/{id}/albums` — Get all albums for a specific artist
- `GET /v1/albums/{id}/tracks` — Get all tracks in an album
- `GET /v1/tracks` — Get detailed track information (batch request for 50 tracks)

---

## 🧠 Caching Strategy
Each endpoint response is cached in Redis with a 1-hour TTL:

- `artist_{artist_name}` — Artist search results
- `albums_{artist_id}` — Artist's album list
- `album_tracks_{album_id}` — Tracks in each album
- `full_info_{batch_index}` — Detailed track information

---

## 📊 Data Pipeline

### ETL Process

**Extract**
- Authenticate with Spotify API using Client Credentials
- Search for artist by name (e.g., "Kendrick Lamar")
- Fetch all albums and tracks in batches of 50
- Cache responses in Redis with 1-hour TTL

**Transform**
- Parse nested JSON structures
- Flatten album metadata into track data
- Calculate derived fields (duration in minutes)
- Clean and structure data with Pandas

**Load**
- Export to CSV (`tracks.csv`)
- Generate visualizations with Matplotlib/Seaborn
- Cache results for future queries

---

## 📈 Generated Outputs

### CSV Columns (`tracks.csv`)
- `name` — Track name
- `popularity` — Spotify popularity score (0–100)
- `duration_ms` — Duration in milliseconds
- `explicit` — Contains explicit content (True/False)
- `album_name` — Album name
- `release_date` — Album release date
- `duration_min` — Duration in minutes (calculated)

### Visualizations
- `popularity_hist.png` — Histogram showing track popularity distribution
- `scatter_plot.png` — Scatter plot analyzing correlation between duration and popularity
- `popularity_mean_bar.png` — Bar chart ranking albums by average popularity

---

## 🔒 Security Notes
- Never commit `.env` file to version control
- Spotify API credentials should remain private
- Redis is configured without authentication for development (add for production)

Add `.env` to `.gitignore`:
```text
.env
*.csv
*.png
__pycache__/
```

---

## 🛠 Useful Commands
```bash
# Check running containers
docker-compose ps

# View application logs
docker-compose logs spotify-app

# View Redis logs
docker-compose logs redis-db

# Clear Redis cache
docker-compose exec redis-db redis-cli FLUSHALL

# Rebuild from scratch
docker-compose down -v
docker-compose up --build

# Run only ETL without Docker
python main.py

# Run only visualization
python analysis.py
```
