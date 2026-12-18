# Speech metadata replay

This fork adds an offline SQLite ingestion path to the [team project](https://github.com/create-speech-to-text-pipeline/pipeline). The distributed stack and contributor credits below describe the original work. The replay runs independently with Python 3.11+.

```sh
python -m unittest test_speech_metadata -v
python speech_metadata.py fixtures/speech_metadata.jsonl build/demo.sqlite
python speech_metadata.py fixtures/speech_metadata.jsonl build/demo.sqlite
```

A fresh catalog accepts two records, skips one duplicate and rejects one row. Repeating the batch inserts zero rows. All examples are synthetic metadata. No speaker recordings or audio are included in this fixture.

```mermaid
flowchart LR
  JSONL --> Validation --> Identity
  Identity --> Recordings
  Identity --> Duplicates
  Identity --> Rejects
  Validation --> Rejects
```

## Operator runbook

- Supply UTF-8 JSON Lines with exactly the six fields in the fixture. IDs and transcripts must be nonblank (120 and 5000 characters maximum). Language uses two or three lowercase letters. Duration is an integer from 1 to 600000 ms.
- Synthetic records require `not_applicable` consent. For `consented_recording`, independently verify permission and scope before setting `granted`. The importer checks labels only. Keep real transcripts and catalogs in access-controlled storage.
- Read the JSON counts after each run. Row errors allow valid rows to commit. Inspect `SELECT line_number, reason, digest FROM rejects` in SQLite. Match the line and SHA-256 of its decoded text with normalized newlines to the source. The audit table deduplicates identical errors across runs.
- Correct invalid input and replay. The first valid payload owns each ID. Investigate conflicting IDs before correcting the source. Changes to existing records require separate review. A decoding or database failure rolls back the batch. Check encoding, available disk space and competing writers before retrying.

---

![Logo](./img/logo.png)

# Speech-to-Text Data Collection

A tool that can be deployed to process posting and receiving text and audio files from and into a data lake, apply transformation in a distributed manner, and load it into a warehouse in a suitable format to train a speech-to-text model.

## Data Capture Pipeline

![Pipeline Diagram](./img/pipelineDiagram.png)

## Directory Structure

```bash
.
├── airflow
│   ├── dags
│   │   ├── extract_load.py
│   │   └── scripts
│   │       ├── dataloader.py
│   │       ├── db_connection.py
│   │       ├── __init__.py
│   │       └── schema
│   │           └── amharicnews.sql
│   ├── data
│   │   └── AmharicNewsDataset.csv
│   ├── docker-compose.yaml
│   └── logs
│       └── scheduler
│           └── latest -> /opt/airflow/logs/scheduler/2022-10-05
├── backend
│   └── dummy.txt
├── frontend
│   ├── dummy.txt
│   ├── frontend
│   │   ├── package.json
│   │   ├── package-lock.json
│   │   ├── public
│   │   │   ├── favicon.ico
│   │   │   ├── index.html
│   │   │   ├── logo192.png
│   │   │   ├── logo512.png
│   │   │   ├── manifest.json
│   │   │   └── robots.txt
│   │   ├── README.md
│   │   └── src
│   │       ├── App.css
│   │       ├── App.js
│   │       ├── App.test.js
│   │       ├── index.css
│   │       ├── index.js
│   │       ├── logo.svg
│   │       ├── reportWebVitals.js
│   │       └── setupTests.js
│   └── proto.png
├── img
│   ├── logo.png
│   └── pipelineDiagram.png
├── LICENSE
├── logging
│   └── dummy.txt
├── notebook
│   └── Amharic_news_Classification.ipynb
├── README.md
├── requirements.txt
├── screenshots
│   ├── airflowscreenshoot.png
│   └── design diagram.png
└── testing
    ├── dummy.txt
    └── test_dataloading.py

17 directories, 39 files

```

## Run Locally

Clone the project

```bash
  git clone https://github.com/create-speech-to-text-pipeline/pipeline
```

Go to the project directory

```bash
  cd pipeline
```

Install dependencies

```bash
  pip3 install -r requirements.txt
```

Set up pipeline

```bash
  python3 setup.py
```

## Screenshots

![App Screenshot](https://via.placeholder.com/468x300?text=App+Screenshot+Here)

## Authors

- [Haylemicheal](https://github.com/Haylemicheal)
- [Janerose](https://github.com/KaydeeJR)
- [Mohammed](https://github.com/MohammedEsamaldin)
- [Nahom](https://github.com/nahomHmichael)
- [Patrick](https://github.com/prubayita)
- [Wangui](https://github.com/akrobi)
- [Yonas](https://github.com/yonamg)
