# MediCheck – AI-Assisted Medicine Expiry Date Checker

MediCheck checks a user-entered medicine expiry date, explains the result in plain English, and stores checks in a local SQLite database when run with Flask.

## Two free ways to run

### A. GitHub Pages (no Python/server needed)
1. Create a public GitHub repository, for example `medicheck`.
2. Upload the root-level `index.html`.
3. Open **Settings → Pages**.
4. Under **Build and deployment**, select **Deploy from a branch**.
5. Select branch `main` and folder `/ (root)`, then Save.
6. Wait for GitHub Pages to publish. Your site URL will be shown in the Pages settings, usually `https://YOUR-USERNAME.github.io/medicheck/`.

The GitHub Pages version runs entirely in the browser. It saves check history in that browser's local storage. It does not run `app.py` or create a central database.

### B. Run the full Python + SQLite application locally (Anaconda Prompt)
1. Install Anaconda or Miniconda.
2. Open **Anaconda Prompt** and change directory to the downloaded project folder:
   ```bash
   cd path\to\MediCheck
   ```
3. Create and activate an environment:
   ```bash
   conda create -n medicheck python=3.11 -y
   conda activate medicheck
   ```
4. Install packages:
   ```bash
   pip install -r requirements.txt
   ```
5. Start the application:
   ```bash
   python app.py
   ```
6. Open `http://127.0.0.1:5000` in your browser.

The SQLite database `medicheck.db` is created automatically in the project folder the first time the app starts. Do not upload this database if it contains personal information.

## Optional local generative AI (Ollama)
The Python app can request a simple-English explanation from a locally installed Ollama model. If Ollama is unavailable, the app uses its built-in explanation instead.

1. Install Ollama from https://ollama.com/.
2. In a terminal, download a model:
   ```bash
   ollama pull llama3.2
   ```
3. Start Ollama, then run MediCheck in Anaconda Prompt as above.

Optional model selection:
- Windows CMD: `set OLLAMA_MODEL=llama3.2`
- PowerShell: `$env:OLLAMA_MODEL="llama3.2"`

**Important implementation note:** The current browser interface uses a transparent, rule-based explanation engine and local browser storage. The Python API includes the optional Ollama generative-AI integration. To keep a public GitHub Pages site secure, never put private AI API keys in `index.html` or any public repository.

## Project files
- `index.html` – standalone GitHub Pages application.
- `app.py` – Flask application and API.
- `templates/index.html` – web interface served by Flask.
- `requirements.txt` – Python dependencies.
- `schema.sql` – SQLite table definition; the app creates the database automatically.
- `medicheck.db` – generated locally on first run; not included in this repository.

## Safety and limitations
MediCheck is an informational prototype, not a medical device. It only evaluates the date entered by the user; it does not verify the medicine, batch, authenticity, storage history, or manufacturer data. Some products specify expiry as a month and year; follow the exact package instructions and ask a pharmacist if the date format is unclear. Never use a medicine after its labelled expiry date. The application does not determine whether a medicine is safe or appropriate for an individual.
