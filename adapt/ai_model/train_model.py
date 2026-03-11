import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib

# Generate synthetic training dataset
np.random.seed(42)

samples = 500

bpm = np.random.randint(60,160,samples)
fall = np.random.choice([0,1],samples)
sos = np.random.choice([0,1],samples)
accel = np.random.uniform(0.5,20,samples)  # MPU6050 motion magnitude

status = []

for i in range(samples):

    if sos[i] == 1:
        status.append("CRITICAL")

    elif fall[i] == 1 and bpm[i] > 110:
        status.append("CRITICAL")

    elif bpm[i] > 130 or accel[i] > 12:
        status.append("DANGER")

    elif bpm[i] > 110:
        status.append("WARNING")

    else:
        status.append("SAFE")

data = pd.DataFrame({
    "bpm": bpm,
    "fall": fall,
    "sos": sos,
    "accel": accel,
    "status": status
})

X = data[["bpm","fall","sos","accel"]]
y = data["status"]

X_train,X_test,y_train,y_test = train_test_split(X,y,test_size=0.2)

model = RandomForestClassifier(
    n_estimators=200,
    max_depth=10,
    random_state=42
)

model.fit(X_train,y_train)

pred = model.predict(X_test)

print(classification_report(y_test,pred))

joblib.dump(model,"distress_model.pkl")

print("AI model trained and saved.")