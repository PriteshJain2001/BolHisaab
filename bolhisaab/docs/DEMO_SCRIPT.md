# BolHisaab – 3-minute demo video script

**0:00–0:20 | Introduce the problem**
"Small shopkeepers often maintain customer udhaar in notebooks. Updating entries and checking balances takes time, and many apps expect users to type. BolHisaab lets them speak naturally in Hindi or Hinglish."

**0:20–0:40 | Show the home screen**
"Here is the BolHisaab dashboard. It shows today's sale, total outstanding udhaar, and recent customer transactions. No login or API key is needed for this prototype."

**0:40–1:20 | Record a credit**
Click the microphone and say clearly: "Ramesh ko 500 rupaye udhaar diye."
Show the recognized transcript, spoken confirmation, and new ledger entry. If microphone recognition fails during recording, type the same sentence in the command box and explain the browser fallback.

**1:20–1:50 | Record a repayment**
Say: "Suresh ne 300 rupaye wapas kiye."
Show the payment entry and dashboard refresh.

**1:50–2:20 | Ask a question**
Say: "Ramesh ka balance batao."
Show the response and let the Hindi voice read it aloud. Then ask: "Aaj ki total sale batao."

**2:20–2:45 | Explain the technology**
"React powers the interface, Flask processes commands, and SQLite stores entries. The initial command parser is rules-based, so there is no paid LLM dependency. Browser speech recognition support varies, so text input is included as a fallback."

**2:45–3:00 | Close**
"BolHisaab makes a daily business task more accessible through voice. This is a focused prototype; the next steps are more Indian languages, safer confirmation flows, backups and shopkeeper pilots."
