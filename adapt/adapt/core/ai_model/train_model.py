import pandas as pd
from sklearn.tree import DecisionTreeClassifier
import joblib

# training data
data = {
    "bpm":[70,75,80,90,100,110,120,130,140,150],
    "fall":[0,0,0,0,0,0,0,1,1,1],
    "sos":[0,0,0,0,1,0,0,0,1,1],
    "status":[
        "SAFE",
        "SAFE",
        "SAFE",
        "SAFE",
        "DANGER",
        "SUSPICIOUS",
        "SUSPICIOUS",
        "DANGER",
        "DANGER",
        "DANGER"
    ]
}

df = pd.DataFrame(data)

X = df[["bpm","fall","sos"]]
y = df["status"]

model = DecisionTreeClassifier()
model.fit(X,y)

joblib.dump(model,"distress_model.pkl")

print("Model trained successfully")