# AI Farmer Advisory

## Run the app

The Streamlit interface and FastAPI backend run as separate processes. Open
two PowerShell terminals at the repository root.

In the first terminal, start the backend:

```powershell
.\venv311\Scripts\python.exe -m uvicorn src.api.main:app --host 127.0.0.1 --port 8000
```

In the second terminal, start the Streamlit app:

```powershell
.\venv311\Scripts\python.exe -m streamlit run app\app.py
```

Keep both terminals open while using the app. The dashboard uses the FastAPI
backend for advisory history and weather requests.

## Configure Gemini

Live text and image advice use the Google Gemini API to generate a response
for each request instead of selecting an answer from the local question
dataset. Create a Gemini API key, then add these lines to a `.env` file in the
repository root (replace the placeholder with your key):

```text
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-3.8-flash
GEMINI_FALLBACK_MODEL=gemini-3.5-flash-lite
```

The app uses the Gemini Interactions API. If the primary model is unavailable,
overloaded, or rate-limited, it tries the fallback model instead.

The app loads `.env` automatically. Install dependencies with
`.\venv311\Scripts\python.exe -m pip install -r requirements.txt`. Do not
commit the key or put it in source control; `.env` is ignored by Git. API
access and an internet connection are required. If the API key is missing or
the service is unavailable, the app shows an error instead of silently
returning an unrelated dataset answer.

Text answers are generated from the question and general model knowledge.
Image analysis provides a best-effort plant identification, visible symptoms,
likely condition, and practical next steps. The assistant should state when
the image is unclear; a photo-based response is not a confirmed diagnosis.
For images, choose **Upload a photo** or **Take a photo** to capture one with
the device camera. The selected photo is sent to Google Gemini when you click
**Analyze this leaf**. Farmer questions and images are sent to Google Gemini
for processing.
For pesticide or fertilizer use, follow locally approved product labels and
ask an agricultural extension officer about local requirements.

## Train and generalize the models

The training scripts below are available for offline experiments. They do
not power the live text/image responses, which use Gemini instead.

Fine-tune the optional farmer-query intent classifier with the labeled CSV
dataset. The default is five epochs; change `--epochs` to choose another
count:

```powershell
.\venv311\Scripts\python.exe -m src.nlp.train_intent_model --epochs 5
```

The trainer uses a stratified validation split, reports validation accuracy,
and saves the model and matching tokenizer to
`models\nlp\farmer-intent-distilbert`.

To train the leaf classifier, first place the PlantVillage parquet files in
`data\plantvillage` or set `PLANTVILLAGE_DATA_PATH` to their directory. Then
run:

```powershell
.\venv311\Scripts\python.exe -m src.vision.train_disease_model --epochs 8
```

The image trainer fine-tunes MobileNetV2 with image augmentation and saves the
training class order beside the model. This optional classifier is limited to
the classes in its training data; the live image screen instead uses Gemini
vision for broader best-effort identification.

## Image analysis on Windows

Leaf disease analysis requires TensorFlow and its native libraries. If image
analysis reports that Windows Application Control blocked a file, the device's
security policy is preventing TensorFlow from loading a required library. Ask
the device administrator to review the Application Control event and provide
an approved Python environment with the required dependencies. Do not disable
or bypass the security policy.
