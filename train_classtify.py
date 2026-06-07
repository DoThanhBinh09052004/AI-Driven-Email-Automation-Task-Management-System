import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score
import joblib

CSV_PATH = "email_classification_dataset .csv" 

df = pd.read_csv(
    CSV_PATH,
    encoding="utf-8",
    sep=","
)

df.columns = df.columns.str.strip()

print(df.columns.tolist())

#Xử lý điền chuỗi rỗng nếu có ô bị trống (NaN) tránh việc dính chữ "nan" vào text tuyển tập
df["from_email"] = df["from_email"].fillna("")
df["subject"] = df["subject"].fillna("")
df["body"] = df["body"].fillna("")

# Gộp text: from + subject + body
df["text"] = (
    "FROM: " + df["from_email"] + "\n" +
    "SUBJECT: " + df["subject"] + "\n" +
    "BODY: " + df["body"]
)

# Chuẩn hóa label: xóa khoảng trắng, chuyển về chữ thường
X = df["text"].astype(str)
y = df["label"].astype(str).str.strip().str.lower()

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

model = Pipeline([
    ("tfidf", TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        min_df=2,
        max_df=0.95
    )),
    ("clf", LogisticRegression(max_iter=3000))
])

model.fit(X_train, y_train)

pred = model.predict(X_test)
acc = accuracy_score(y_test, pred)

print("Accuracy:", acc)
print(classification_report(y_test, pred))
print("Number of samples in test set:", len(y_test))
print("Number of samples:", len(df))

joblib.dump(model, "email_classifier.joblib")
print("Saved model -> email_classifier.joblib")