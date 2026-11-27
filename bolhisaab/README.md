# BolHisaab – Voice-first Digital Khata

BolHisaab is a hackathon prototype for Indian kirana shops and small businesses. Shopkeepers can speak simple Hindi/Hinglish commands to record udhaar, payments and sales, and ask for balances.

## Run with Docker (recommended)

Requirements: Docker Desktop with Docker Compose.

```bash
git clone https://github.com/YOUR-USERNAME/bolhisaab.git
cd bolhisaab
docker compose up --build
```

Open **http://localhost:3000**.

The SQLite database is persisted in the `bolhisaab_data` Docker volume. The app seeds a few clearly illustrative sample transactions on first launch.

## Run without Docker (development)

Terminal 1 – backend:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r backend/requirements.txt
python backend/app.py
```

Terminal 2 – frontend:

```bash
cd frontend
npm install
npm run dev
```

The Vite development server proxies `/api` requests to Flask on port 3000. Open `http://localhost:5173` for the frontend while developing. The simplest judge-ready path is Docker Compose.

## Example voice commands

- `Ramesh ko 500 rupaye udhaar diye`
- `Suresh ne 300 rupaye wapas kiye`
- `Aaj 2000 rupaye ki sale hui`
- `Ramesh ka balance batao`
- `Aaj ki total sale batao`
- `Sabka total udhaar batao`

Use the microphone in a supported browser and allow microphone permission. If speech recognition is unavailable, use the text command field. Speech recognition support and language accuracy vary by browser, device and network.

## API

- `GET /api/health` – health check
- `GET /api/summary` – dashboard totals
- `GET /api/transactions` – latest 50 transactions
- `POST /api/command` – parse and execute a Hindi/Hinglish command; JSON body: `{"text":"Ramesh ko 500 rupaye udhaar diye"}`
- `DELETE /api/transactions/:id` – delete a transaction

## Architecture and limitations

- React + Vite UI, Flask API, SQLite persistence.
- The first prototype uses a deliberately small rules-based Hindi/Hinglish command parser. It is inspectable and has no model/API cost.
- Browser Web Speech recognition and speech synthesis are browser-dependent. Some browsers may use a cloud speech service; check the browser's privacy and network behavior before production use.
- The parser is a demo, not a production accounting engine. It handles a limited set of utterance patterns and should ask for confirmation before committing ambiguous commands in a real deployment.
- No authentication, multi-shop isolation, backups, tax/accounting compliance, WhatsApp integration or payment collection is included.
- Demo data is illustrative. Do not enter real customer financial information in this hackathon prototype.

## Project structure

```text
bolhisaab/
├── backend/
│   ├── app.py
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── main.jsx
│       └── style.css
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

## Before submission

1. Replace `YOUR-USERNAME` with your GitHub username.
2. Push this project to a **public** GitHub repository.
3. Ask a friend to clone it and run `docker compose up --build`.
4. Test the mic on the browser/device you will use in the demo.
5. Record a YouTube demo of 3 minutes or less.
6. Submit the PDF pitch deck and repository URL.

## License

MIT – see `LICENSE`.
