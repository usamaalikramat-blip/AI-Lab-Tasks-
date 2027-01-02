# AI LAB TASKS 7 TO 13
# Install once in the VS Code terminal:
#   pip install pandas matplotlib scikit-learn flask joblib
# Put train.csv (with a "Survived" column) in the same folder as this file.

import os

import joblib
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

# Always read and save files in this script's folder
os.chdir(os.path.dirname(os.path.abspath(__file__)))

numeric_features = ["Pclass", "Age", "SibSp", "Parch", "Fare"]
categorical_features = ["Sex", "Embarked"]
features = numeric_features + categorical_features


# ---------------------------------------------------------
# HELPER FUNCTIONS
# ---------------------------------------------------------

def load_data():
    try:
        data = pd.read_csv("train.csv")
    except FileNotFoundError:
        print("train.csv was not found. Put it in the same folder as this file.")
        return None

    missing = [c for c in features + ["Survived"] if c not in data.columns]
    if missing:
        print("train.csv is missing these columns:", missing)
        return None

    return data


def make_preprocessor():
    numeric = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])
    categorical = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])
    return ColumnTransformer([
        ("numeric", numeric, numeric_features),
        ("categorical", categorical, categorical_features)
    ])


PAGE = """
<h2>Titanic Survival Prediction</h2>
<form method="post">
  Class: <select name="Pclass"><option>1</option><option>2</option><option>3</option></select><br><br>
  Sex: <select name="Sex"><option>male</option><option>female</option></select><br><br>
  Age: <input name="Age" type="number" step="any" min="0" required><br><br>
  Siblings/Spouses: <input name="SibSp" type="number" min="0" value="0" required><br><br>
  Parents/Children: <input name="Parch" type="number" min="0" value="0" required><br><br>
  Fare: <input name="Fare" type="number" step="any" min="0" required><br><br>
  Embarked: <select name="Embarked"><option>S</option><option>C</option><option>Q</option></select><br><br>
  <button type="submit">Predict</button>
</form>
<h3>{{ result }}</h3>
"""


def start_flask(model_file):
    from flask import Flask, render_template_string, request
    model = joblib.load(model_file)
    app = Flask(__name__)

    @app.route("/", methods=["GET", "POST"])
    def home():
        result = ""
        if request.method == "POST":
            try:
                row = {name: float(request.form[name]) for name in numeric_features}
                row.update({name: request.form[name] for name in categorical_features})
                prediction = model.predict(pd.DataFrame([row]))[0]
                result = "Survived" if prediction == 1 else "Did not survive"
            except (ValueError, KeyError):
                result = "Invalid or missing passenger details."
        return render_template_string(PAGE, result=result)

    print("Open http://127.0.0.1:5000 in your browser. Press Ctrl+C to stop.")
    app.run(debug=False)


# ---------------------------------------------------------
# LABS 7 TO 12 (replace these with your own code)
# ---------------------------------------------------------

def not_added():
    print("\nThis lab's code has not been added to the file yet.")


lab7 = lab8 = lab9 = lab10 = lab11 = lab12 = not_added


# ---------------------------------------------------------
# LAB 13: TITANIC SURVIVAL PREDICTION
# ---------------------------------------------------------

def lab13():
    print("\nLAB 13 - TITANIC SURVIVAL PREDICTION")

    data = load_data()

    if data is None:
        return

    print("\nFirst five rows:")
    print(data.head())

    print("\nLast five rows:")
    print(data.tail())

    print("\nShape:")
    print(data.shape)

    print("\nMissing values:")
    print(data.isnull().sum())

    print("\nSurvival count:")
    print(data["Survived"].value_counts())

    print(data.columns, data.dtypes, 'Duplicates:', data.duplicated().sum())
    # EDA graphs
    data["Survived"].value_counts().plot(kind="bar")
    plt.title("Survival Count")
    plt.show()

    pd.crosstab(data["Pclass"], data["Survived"]).plot(kind="bar")
    plt.title("Survival by Passenger Class")
    plt.show()

    pd.crosstab(data["Sex"], data["Survived"]).plot(kind="bar")
    plt.title("Survival by Gender")
    plt.show()

    # Select input and output
    X = data[features]
    y = data["Survived"]

    # Split data into training and testing
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Four models
    models = {
        "Logistic Regression": LogisticRegression(max_iter=1000),
        "Decision Tree": DecisionTreeClassifier(random_state=42),
        "Random Forest": RandomForestClassifier(random_state=42),
        "SVM": SVC()
    }

    results = {}
    best_accuracy = 0
    best_model = None

    for name, classifier in models.items():

        model = Pipeline([
            ("preprocessing", make_preprocessor()),
            ("classifier", classifier)
        ])

        model.fit(X_train, y_train)

        prediction = model.predict(X_test)

        accuracy = accuracy_score(y_test, prediction)

        results[name] = accuracy

        print("\nModel:", name)
        print("Accuracy:", accuracy)

        if accuracy > best_accuracy:
            best_accuracy = accuracy
            best_model = model

    print("\nModel Comparison:")
    for name, accuracy in results.items():
        print(name, ":", accuracy)

    print("\nBest Accuracy:", best_accuracy)

    # Save best model
    joblib.dump(best_model, "best_model.pkl")
    print("\nBest model saved as best_model.pkl")

    # Show comparison graph
    plt.bar(results.keys(), results.values())
    plt.title("Model Accuracy Comparison")
    plt.xlabel("Models")
    plt.ylabel("Accuracy")
    plt.xticks(rotation=20)
    plt.tight_layout()
    plt.show()

    print("\nYou can run the Lab 13 Flask app from the menu.")


def lab13_flask():
    try:
        start_flask("best_model.pkl")
    except FileNotFoundError:
        print("best_model.pkl was not found. Run Lab 13 first.")


# ---------------------------------------------------------
# MAIN MENU
# ---------------------------------------------------------


if __name__ == "__main__":
    import sys
    if "--app" in sys.argv:
        lab13_flask()
    else:
        lab13()
