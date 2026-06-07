import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
import joblib

def main():
    df = pd.read_csv("tasks_labeled.csv")
    df = df.dropna(subset=["text", "label"])
    X = df["text"].astype(str).tolist()
    y = df["label"].astype(int).tolist()

    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=0.2,
        random_state=42,
        stratify=y if len(set(y)) > 1 else None
    )

    model = Pipeline([
        ("tfidf", TfidfVectorizer(
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.95,
            lowercase=True
        )),
        ("clf", LogisticRegression(
            solver="liblinear",      # tốt cho binary + dataset nhỏ/vừa
            class_weight="balanced", # cân bằng nếu TASK ít hơn NOT_TASK
            max_iter=2000
        ))
    ])

    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    print("Confusion matrix:\n", confusion_matrix(y_test, y_pred))
    print(classification_report(y_test, y_pred, digits=4))
    print("Number of samples in test set:", len(y_test))
    print("Number of samples:", len(df))

    joblib.dump(model, "task_sentence_classifier.joblib")
    print("Saved: task_sentence_classifier.joblib")

if __name__ == "__main__":
    main()