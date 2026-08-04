import pandas as pd
from sklearn.tree import DecisionTreeRegressor
import numpy as np
import joblib

excel_file = 'Dosagesdata.xlsx'

# Read the Excel file
data = pd.read_excel(excel_file)

# Data preprocessing
X = data.drop(columns=['Dosage'])  # Features
y = data['Dosage']  # Target variable
feature_labels = X.columns.tolist()

#model training
model = DecisionTreeRegressor(random_state=42)
model.fit(X, y)

sequence = [8, 2]
new_data_encoded = sequence.copy()
new_data_encoded = np.array(new_data_encoded).reshape(1, -1)  # Reshape for single sample

# Make predictions
predicted_dosage = model.predict(new_data_encoded)
print('Predicted Dosage:', predicted_dosage)

# Save the trained model to a file
joblib.dump(model, 'decision_tree_regressor_model.pkl')

excel_file = 'drugDosageData.xlsx'

# Read the Excel file
data = pd.read_excel(excel_file)
data = data.drop(columns=['S.No'])

# Data preprocessing
X = data.drop(columns=['Disease'])  # Features
y = data['Disease']  # Target variable

#model training
model = DecisionTreeRegressor(random_state=42)
model.fit(X, y)

# Prediction example
# Assuming 'new_data' is a new observation
sequence = [0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0]
new_data_encoded = sequence.copy()
new_data_encoded = np.array(new_data_encoded).reshape(1, -1)  # Reshape for single sample

# Make predictions
predicted_disease = model.predict(new_data_encoded)
print('Predicted Disease:', predicted_disease)

# Save the trained model to a file
joblib.dump(model, 'drugs.pkl')
