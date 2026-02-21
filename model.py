import pandas as pd
from sklearn.linear_model import LinearRegression
import pickle

# 1. Create the dataset with 5 matching columns
data = {
    'study_hours': [2, 5, 8, 10, 1, 7, 9, 3, 6, 4],
    'attendance': [60, 80, 90, 95, 40, 85, 92, 65, 75, 70],
    'math': [45, 65, 80, 85, 40, 75, 82, 50, 68, 55],
    'science': [50, 70, 85, 90, 42, 80, 88, 55, 72, 60],
    'english': [55, 75, 90, 95, 48, 85, 92, 60, 76, 65],
    'final_grade': [55, 72, 88, 92, 42, 82, 91, 58, 76, 62]
}

df = pd.DataFrame(data)

# 2. Split into Features (X) and Target (y)
# Now X has exactly 5 features that match your HTML form
X = df[['study_hours', 'attendance', 'math', 'science', 'english']]
y = df['final_grade']

# 3. Initialize and Train the Model
model = LinearRegression()
model.fit(X, y)

# 4. Save the trained model to a file
with open('model.pkl', 'wb') as file:
    pickle.dump(model, file)

print("SUCCESS: Model trained with 5 subjects and saved!")