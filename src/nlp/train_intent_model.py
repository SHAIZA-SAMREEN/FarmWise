import argparse
import math
import os
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.model_selection import train_test_split
from torch.utils.data import Dataset
from transformers import (
    AutoModelForSequenceClassification,
    AutoTokenizer,
    DataCollatorWithPadding,
    Trainer,
    TrainingArguments,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "intent_dataset.csv"
DEFAULT_MODEL_PATH = Path(
    os.environ.get(
        "FARMER_INTENT_MODEL_PATH",
        str(PROJECT_ROOT / "models" / "nlp" / "farmer-intent-distilbert"),
    )
)
DEFAULT_RESULTS_PATH = PROJECT_ROOT / "models" / "nlp" / "distilbert_results"
DEFAULT_BASE_MODEL = (
    str(DEFAULT_MODEL_PATH)
    if (DEFAULT_MODEL_PATH / "config.json").exists()
    else "distilbert-base-uncased"
)


class IntentDataset(Dataset):
    def __init__(self, encodings, labels):
        self.encodings = encodings
        self.labels = labels

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, index):
        item = {
            key: torch.tensor(value[index])
            for key, value in self.encodings.items()
        }
        item["labels"] = torch.tensor(self.labels[index], dtype=torch.long)
        return item


def load_intent_data(data_path):
    dataframe = pd.read_csv(data_path)
    required_columns = {"question", "intent"}
    missing_columns = required_columns.difference(dataframe.columns)

    if missing_columns:
        raise ValueError(
            "Intent dataset is missing required columns: "
            + ", ".join(sorted(missing_columns))
        )

    dataframe = dataframe.dropna(subset=["question", "intent"]).copy()
    dataframe["question"] = dataframe["question"].astype(str).str.strip()
    dataframe["intent"] = dataframe["intent"].astype(str).str.strip()
    dataframe = dataframe[
        (dataframe["question"] != "")
        & (dataframe["intent"] != "")
    ]

    if dataframe.empty:
        raise ValueError(f"No labeled questions found in {data_path}")

    labels = sorted(dataframe["intent"].unique())
    label_to_id = {label: index for index, label in enumerate(labels)}
    dataframe["label"] = dataframe["intent"].map(label_to_id)

    class_counts = dataframe["label"].value_counts()
    if len(class_counts) < 2 or int(class_counts.min()) < 2:
        raise ValueError(
            "Each intent needs at least two rows for a stratified "
            "training/validation split."
        )

    train_rows, validation_rows = train_test_split(
        dataframe,
        test_size=0.2,
        random_state=42,
        stratify=dataframe["label"],
    )

    return train_rows, validation_rows, labels


def encode_rows(tokenizer, rows):
    return tokenizer(
        rows["question"].tolist(),
        truncation=True,
        max_length=128,
    )


def compute_metrics(evaluation):
    logits, labels = evaluation
    predictions = np.argmax(logits, axis=1)
    return {"accuracy": float(np.mean(predictions == labels))}


def train_model(
    data_path=DEFAULT_DATA_PATH,
    base_model=DEFAULT_BASE_MODEL,
    output_dir=DEFAULT_MODEL_PATH,
    results_dir=DEFAULT_RESULTS_PATH,
    epochs=5,
    batch_size=16,
    learning_rate=2e-5,
):
    if epochs < 1:
        raise ValueError("epochs must be at least 1.")
    if batch_size < 1:
        raise ValueError("batch_size must be at least 1.")

    train_rows, validation_rows, labels = load_intent_data(data_path)
    label_to_id = {label: index for index, label in enumerate(labels)}
    tokenizer = AutoTokenizer.from_pretrained(base_model)
    model = AutoModelForSequenceClassification.from_pretrained(
        base_model,
        num_labels=len(labels),
        id2label={index: label for index, label in enumerate(labels)},
        label2id=label_to_id,
        ignore_mismatched_sizes=True,
    )

    train_dataset = IntentDataset(
        encode_rows(tokenizer, train_rows),
        train_rows["label"].tolist(),
    )
    validation_dataset = IntentDataset(
        encode_rows(tokenizer, validation_rows),
        validation_rows["label"].tolist(),
    )

    training_args = TrainingArguments(
        output_dir=str(results_dir),
        num_train_epochs=epochs,
        per_device_train_batch_size=batch_size,
        per_device_eval_batch_size=batch_size * 2,
        learning_rate=learning_rate,
        weight_decay=0.01,
        warmup_steps=max(
            1,
            math.ceil(len(train_dataset) / batch_size * epochs * 0.1),
        ),
        eval_strategy="epoch",
        save_strategy="epoch",
        logging_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="accuracy",
        greater_is_better=True,
        save_total_limit=2,
        report_to="none",
        seed=42,
        fp16=torch.cuda.is_available(),
        dataloader_num_workers=0,
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=validation_dataset,
        data_collator=DataCollatorWithPadding(tokenizer=tokenizer),
        compute_metrics=compute_metrics,
    )

    print(f"Training rows: {len(train_dataset)}")
    print(f"Validation rows: {len(validation_dataset)}")
    print(f"Intents ({len(labels)}): {', '.join(labels)}")
    print(f"Training for up to {epochs} epochs.")

    train_metrics = trainer.train()
    evaluation_metrics = trainer.evaluate()
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    trainer.save_model(str(output_dir))
    tokenizer.save_pretrained(str(output_dir))

    print(f"Training metrics: {train_metrics.metrics}")
    print(f"Validation metrics: {evaluation_metrics}")
    print(f"Trained model saved to {output_dir}")
    return evaluation_metrics


def parse_args():
    parser = argparse.ArgumentParser(
        description="Fine-tune the farmer-query intent classifier."
    )
    parser.add_argument("--data-path", type=Path, default=DEFAULT_DATA_PATH)
    parser.add_argument("--base-model", default=DEFAULT_BASE_MODEL)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_MODEL_PATH)
    parser.add_argument("--results-dir", type=Path, default=DEFAULT_RESULTS_PATH)
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--learning-rate", type=float, default=2e-5)
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    train_model(
        data_path=args.data_path,
        base_model=args.base_model,
        output_dir=args.output_dir,
        results_dir=args.results_dir,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.learning_rate,
    )