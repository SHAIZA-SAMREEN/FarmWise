import argparse
import os
import io
import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd
import tensorflow as tf
import matplotlib.pyplot as plt
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from PIL import Image
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
from tensorflow.keras.models import Model
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = Path(os.environ.get(
    "PLANTVILLAGE_DATA_PATH",
    str(PROJECT_ROOT / "data" / "plantvillage")
))
MODEL_PATH = Path(
    os.environ.get(
        "PLANT_DISEASE_MODEL_PATH",
        str(PROJECT_ROOT / "src" / "vision" / "disease_model.keras"),
    )
)

IMG_SIZE = 224
BATCH_SIZE = 32
EPOCHS = 8

MAX_TRAIN_IMAGES = 10000
MAX_TEST_IMAGES = 2000


def load_data(data_path=DATA_PATH):
    files = glob.glob(str(Path(data_path) / "*.parquet"))

    if not files:
        raise FileNotFoundError(
            "No PlantVillage parquet files found in "
            f"{data_path}. Set PLANTVILLAGE_DATA_PATH to the dataset folder."
        )

    df = pd.concat(
        [pd.read_parquet(file) for file in files],
        ignore_index=True
    )

    train_df = df[df["split"] == "train"].copy()
    test_df = df[df["split"] == "test"].copy()

    train_df = train_df.sample(
        n=min(MAX_TRAIN_IMAGES, len(train_df)),
        random_state=42
    )

    train_df, validation_df = train_test_split(
        train_df,
        test_size=0.1,
        random_state=42,
        stratify=train_df["class_label"],
    )

    test_df = test_df.sample(
        n=min(MAX_TEST_IMAGES, len(test_df)),
        random_state=42
    )

    classes = sorted(df["class_label"].unique())
    class_to_index = {name: i for i, name in enumerate(classes)}

    train_df["label"] = train_df["class_label"].map(class_to_index)
    validation_df["label"] = validation_df["class_label"].map(class_to_index)
    test_df["label"] = test_df["class_label"].map(class_to_index)

    return train_df, validation_df, test_df, classes


def decode_image(image_data):
    image = Image.open(io.BytesIO(image_data["bytes"])).convert("RGB")
    image = image.resize((IMG_SIZE, IMG_SIZE))

    image = np.array(image, dtype=np.float32)
    image = preprocess_input(image)

    return image


def create_dataset(df):
    images = []
    labels = []

    for _, row in df.iterrows():
        images.append(decode_image(row["image"]))
        labels.append(row["label"])

    images = np.array(images, dtype=np.float32)
    labels = np.array(labels, dtype=np.int32)

    dataset = tf.data.Dataset.from_tensor_slices((images, labels))

    dataset = dataset.shuffle(
        buffer_size=len(images),
        seed=42
    )

    dataset = dataset.batch(BATCH_SIZE)
    dataset = dataset.prefetch(tf.data.AUTOTUNE)

    return dataset


def build_model(num_classes):
    base_model = MobileNetV2(
        weights="imagenet",
        include_top=False,
        input_shape=(IMG_SIZE, IMG_SIZE, 3)
    )

    base_model.trainable = True
    for layer in base_model.layers[:-30]:
        layer.trainable = False
    for layer in base_model.layers:
        if isinstance(layer, tf.keras.layers.BatchNormalization):
            layer.trainable = False

    inputs = tf.keras.Input(shape=(IMG_SIZE, IMG_SIZE, 3))
    augmentation = tf.keras.Sequential(
        [
            tf.keras.layers.RandomFlip("horizontal_and_vertical"),
            tf.keras.layers.RandomRotation(0.1),
            tf.keras.layers.RandomZoom(0.1),
        ],
        name="image_augmentation",
    )
    x = augmentation(inputs)
    x = base_model(x, training=False)
    x = GlobalAveragePooling2D()(x)
    x = Dropout(0.3)(x)
    output = Dense(num_classes, activation="softmax")(x)

    model = Model(
        inputs=inputs,
        outputs=output
    )

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-5),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"]
    )

    return model


def main(epochs=EPOCHS, data_path=DATA_PATH, model_path=MODEL_PATH):
    if epochs < 1:
        raise ValueError("epochs must be at least 1.")

    print("Loading PlantVillage dataset...")

    train_df, validation_df, test_df, classes = load_data(data_path)

    print("Training images:", len(train_df))
    print("Validation images:", len(validation_df))
    print("Testing images:", len(test_df))
    print("Number of classes:", len(classes))

    print("\nClasses:")
    for i, class_name in enumerate(classes):
        print(i, class_name)

    print("\nPreparing images...")

    train_dataset = create_dataset(train_df)
    validation_dataset = create_dataset(validation_df)
    test_dataset = create_dataset(test_df)

    print("Building MobileNetV2 model...")

    model = build_model(len(classes))

    model.summary()

    model_path = Path(model_path)
    model_path.parent.mkdir(parents=True, exist_ok=True)

    callbacks = [
        EarlyStopping(
            monitor="val_loss",
            patience=2,
            restore_best_weights=True
        ),
        ModelCheckpoint(
            str(model_path),
            monitor="val_accuracy",
            save_best_only=True
        )
    ]

    print("\nStarting training...")

    history = model.fit(
        train_dataset,
        validation_data=validation_dataset,
        epochs=epochs,
        callbacks=callbacks
    )

    print("\nEvaluating model...")

    loss, accuracy = model.evaluate(test_dataset)

    print("Test Loss:", loss)
    print("Test Accuracy:", accuracy)

    # Plot accuracy
    plt.figure()
    plt.plot(history.history["accuracy"], label="Training Accuracy")
    plt.plot(history.history["val_accuracy"], label="Validation Accuracy")
    plt.xlabel("Epoch")
    plt.ylabel("Accuracy")
    plt.title("Training and Validation Accuracy")
    plt.legend()
    plt.savefig(PROJECT_ROOT / "src" / "vision" / "accuracy.png")
    plt.close()

    # Plot loss
    plt.figure()
    plt.plot(history.history["loss"], label="Training Loss")
    plt.plot(history.history["val_loss"], label="Validation Loss")
    plt.xlabel("Epoch")
    plt.ylabel("Loss")
    plt.title("Training and Validation Loss")
    plt.legend()
    plt.savefig(PROJECT_ROOT / "src" / "vision" / "loss.png")
    plt.close()

    # Predictions
    y_true = []
    y_pred = []

    for images, labels in test_dataset:
        predictions = model.predict(images, verbose=0)
        y_true.extend(labels.numpy())
        y_pred.extend(np.argmax(predictions, axis=1))

    # Classification report
    print("\nClassification Report:")
    print(
        classification_report(
            y_true,
            y_pred,
            target_names=classes
        )
    )

    # Confusion matrix
    cm = confusion_matrix(y_true, y_pred)

    plt.figure(figsize=(16, 14))
    plt.imshow(cm)
    plt.title("Confusion Matrix")
    plt.xlabel("Predicted Label")
    plt.ylabel("True Label")
    plt.colorbar()
    plt.tight_layout()
    plt.savefig(PROJECT_ROOT / "src" / "vision" / "confusion_matrix.png")
    plt.close()

    class_names_path = model_path.with_name(
        f"{model_path.stem}.classes.json"
    )
    with open(class_names_path, "w", encoding="utf-8") as file:
        json.dump(classes, file, indent=2)

    print("\nEvaluation files saved:")
    print(PROJECT_ROOT / "src" / "vision" / "accuracy.png")
    print(PROJECT_ROOT / "src" / "vision" / "loss.png")
    print(PROJECT_ROOT / "src" / "vision" / "confusion_matrix.png")

    print("\nModel saved to:", model_path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Train the crop disease image classifier."
    )
    parser.add_argument("--epochs", type=int, default=EPOCHS)
    parser.add_argument("--data-path", type=Path, default=DATA_PATH)
    parser.add_argument("--model-path", type=Path, default=MODEL_PATH)
    args = parser.parse_args()
    main(
        epochs=args.epochs,
        data_path=args.data_path,
        model_path=args.model_path,
    )