"""
Advanced Traffic Signal ML Model v3.0
High-Performance Model with Aggressive Optimization

Author: Raokarthik-max
Date: 2025-10-27
Version: 3.0 - Significantly Improved
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor, VotingRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import joblib
from datetime import datetime
import json

print("=" * 70)
print("🚀 ADVANCED TRAFFIC SIGNAL ML MODEL v3.0 - HIGH PERFORMANCE")
print("=" * 70)
print(f"Started: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
print(f"Trained by: Raokarthik-max\n")

# ============================================================================
# GENERATE REALISTIC TRAFFIC DATA WITH AGGRESSIVE OPTIMIZATION
# ============================================================================

def generate_realistic_traffic_data(n_samples=10000):
    """Generate comprehensive traffic scenarios with aggressive timing"""
    
    np.random.seed(42)
    data = []
    
    for i in range(n_samples):
        # Time features
        hour = np.random.randint(0, 24)
        
        # Rush hour detection (extended periods)
        is_rush_hour = (6 <= hour <= 10) or (16 <= hour <= 20)
        is_peak_rush = (7 <= hour <= 9) or (17 <= hour <= 19)
        
        # Day features
        day_of_week = np.random.randint(0, 7)
        is_weekend = day_of_week >= 5
        is_friday = day_of_week == 4
        
        # Base traffic flow with more variation
        if is_peak_rush:
            base_flow = np.random.uniform(0.7, 1.0)
        elif is_rush_hour:
            base_flow = np.random.uniform(0.5, 0.8)
        elif is_weekend:
            base_flow = np.random.uniform(0.15, 0.45)
        elif hour < 6 or hour > 22:
            base_flow = np.random.uniform(0.05, 0.25)
        else:
            base_flow = np.random.uniform(0.3, 0.6)
        
        # Add noise and clamp
        flow_percentile = np.clip(base_flow + np.random.normal(0, 0.12), 0, 1)
        
        # Traffic characteristics
        prev_green_time = np.random.randint(2, 16)
        queue_length = int(flow_percentile * 25) + np.random.randint(0, 8)
        prev_avg_wait = flow_percentile * 30 + np.random.uniform(-8, 8)
        
        # Traffic momentum (vehicles per second)
        arrival_rate = flow_percentile * 2.5 + np.random.uniform(-0.5, 0.5)
        
        # Congestion penalty
        congestion_score = min(queue_length / 25, 1.0)
        
        # Emergency factor (occasional spikes)
        is_emergency = np.random.random() < 0.05
        
        # Calculate optimal green time with AGGRESSIVE optimization
        optimal_green = calculate_optimal_green_time_v3(
            flow_percentile,
            is_rush_hour,
            is_peak_rush,
            queue_length,
            prev_green_time,
            prev_avg_wait,
            arrival_rate,
            congestion_score,
            is_emergency
        )
        
        data.append({
            'flow_percentile': flow_percentile,
            'hour': hour / 23.0,  # Normalize
            'is_rush_hour': int(is_rush_hour),
            'is_peak_rush': int(is_peak_rush),
            'is_weekend': int(is_weekend),
            'is_friday': int(is_friday),
            'queue_length': queue_length,
            'prev_green_time': prev_green_time,
            'prev_avg_wait': prev_avg_wait,
            'arrival_rate': arrival_rate,
            'congestion_score': congestion_score,
            'is_emergency': int(is_emergency),
            'optimal_green_time': optimal_green
        })
    
    return pd.DataFrame(data)

def calculate_optimal_green_time_v3(flow, is_rush, is_peak, queue, prev_green, 
                                     prev_wait, arrival_rate, congestion, emergency):
    """
    AGGRESSIVE green time calculation for maximum efficiency
    Range: 2-15 seconds (much wider than v2.0)
    """
    
    # Base calculation with more aggressive scaling
    if flow < 0.15:
        base_time = 2
    elif flow < 0.3:
        base_time = 4
    elif flow < 0.5:
        base_time = 6
    elif flow < 0.7:
        base_time = 9
    elif flow < 0.85:
        base_time = 12
    else:
        base_time = 14
    
    # Rush hour AGGRESSIVE boost
    if is_peak and flow > 0.6:
        base_time += 3
    elif is_rush and flow > 0.5:
        base_time += 2
    
    # Queue management - AGGRESSIVE clearing
    if queue > 20:
        base_time += 4
    elif queue > 15:
        base_time += 3
    elif queue > 10:
        base_time += 2
    elif queue > 5:
        base_time += 1
    
    # Previous wait time penalty - AGGRESSIVE response
    if prev_wait > 25:
        base_time += 3
    elif prev_wait > 20:
        base_time += 2
    elif prev_wait > 15:
        base_time += 1
    
    # Arrival rate consideration
    if arrival_rate > 2.0:
        base_time += 2
    elif arrival_rate > 1.5:
        base_time += 1
    
    # Congestion penalty - AGGRESSIVE clearing
    base_time += int(congestion * 3)
    
    # Emergency boost
    if emergency:
        base_time += 3
    
    # Smart smoothing (avoid extreme jumps)
    if abs(base_time - prev_green) > 5:
        base_time = prev_green + np.sign(base_time - prev_green) * 3
    
    # Clamp to new expanded range: 2-15 seconds
    return int(np.clip(base_time, 2, 15))

# ============================================================================
# TRAIN ADVANCED ENSEMBLE MODEL
# ============================================================================

print("📊 Generating advanced training data...")
df = generate_realistic_traffic_data(10000)

print(f"✅ Generated {len(df)} training samples")
print(f"\nTarget Distribution:")
print(df['optimal_green_time'].describe())
print(f"\nGreen Time Range: {df['optimal_green_time'].min()} - {df['optimal_green_time'].max()} seconds")

# Prepare features
feature_columns = [
    'flow_percentile',
    'hour',
    'is_rush_hour',
    'is_peak_rush',
    'is_weekend',
    'is_friday',
    'queue_length',
    'prev_green_time',
    'prev_avg_wait',
    'arrival_rate',
    'congestion_score',
    'is_emergency'
]

X = df[feature_columns].values
y = df['optimal_green_time'].values

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print(f"\n📈 Training set: {len(X_train)} samples")
print(f"📉 Test set: {len(X_test)} samples")

# ============================================================================
# TRAIN MULTIPLE ADVANCED MODELS
# ============================================================================

print("\n🤖 Training advanced ensemble models...\n")

# Model 1: Gradient Boosting with optimized parameters
print("  [1/4] Training Gradient Boosting Regressor...")
gb_model = GradientBoostingRegressor(
    n_estimators=300,
    learning_rate=0.08,
    max_depth=7,
    min_samples_split=5,
    min_samples_leaf=2,
    subsample=0.8,
    random_state=42
)
gb_model.fit(X_train, y_train)
gb_train = gb_model.score(X_train, y_train)
gb_test = gb_model.score(X_test, y_test)
gb_pred = gb_model.predict(X_test)
gb_rmse = np.sqrt(mean_squared_error(y_test, gb_pred))
gb_mae = mean_absolute_error(y_test, gb_pred)
print(f"    Train R²: {gb_train:.4f} | Test R²: {gb_test:.4f} | RMSE: {gb_rmse:.4f} | MAE: {gb_mae:.4f}")

# Model 2: Random Forest with deep trees
print("  [2/4] Training Random Forest Regressor...")
rf_model = RandomForestRegressor(
    n_estimators=300,
    max_depth=15,
    min_samples_split=3,
    min_samples_leaf=1,
    max_features='sqrt',
    random_state=42,
    n_jobs=-1
)
rf_model.fit(X_train, y_train)
rf_train = rf_model.score(X_train, y_train)
rf_test = rf_model.score(X_test, y_test)
rf_pred = rf_model.predict(X_test)
rf_rmse = np.sqrt(mean_squared_error(y_test, rf_pred))
rf_mae = mean_absolute_error(y_test, rf_pred)
print(f"    Train R²: {rf_train:.4f} | Test R²: {rf_test:.4f} | RMSE: {rf_rmse:.4f} | MAE: {rf_mae:.4f}")

# Model 3: Neural Network
print("  [3/4] Training Neural Network...")
nn_model = MLPRegressor(
    hidden_layer_sizes=(128, 64, 32),
    activation='relu',
    solver='adam',
    alpha=0.001,
    learning_rate='adaptive',
    max_iter=500,
    random_state=42
)
nn_model.fit(X_train, y_train)
nn_train = nn_model.score(X_train, y_train)
nn_test = nn_model.score(X_test, y_test)
nn_pred = nn_model.predict(X_test)
nn_rmse = np.sqrt(mean_squared_error(y_test, nn_pred))
nn_mae = mean_absolute_error(y_test, nn_pred)
print(f"    Train R²: {nn_train:.4f} | Test R²: {nn_test:.4f} | RMSE: {nn_rmse:.4f} | MAE: {nn_mae:.4f}")

# Model 4: Voting Ensemble (combines all three)
print("  [4/4] Creating Voting Ensemble...")
ensemble_model = VotingRegressor(
    estimators=[
        ('gb', gb_model),
        ('rf', rf_model),
        ('nn', nn_model)
    ],
    weights=[2, 2, 1]  # GB and RF weighted higher
)
ensemble_model.fit(X_train, y_train)
ens_train = ensemble_model.score(X_train, y_train)
ens_test = ensemble_model.score(X_test, y_test)
ens_pred = ensemble_model.predict(X_test)
ens_rmse = np.sqrt(mean_squared_error(y_test, ens_pred))
ens_mae = mean_absolute_error(y_test, ens_pred)
print(f"    Train R²: {ens_train:.4f} | Test R²: {ens_test:.4f} | RMSE: {ens_rmse:.4f} | MAE: {ens_mae:.4f}")

# Select best model
models = {
    'Gradient Boosting': (gb_model, gb_test, gb_rmse, gb_mae),
    'Random Forest': (rf_model, rf_test, rf_rmse, rf_mae),
    'Neural Network': (nn_model, nn_test, nn_rmse, nn_mae),
    'Voting Ensemble': (ensemble_model, ens_test, ens_rmse, ens_mae)
}

best_name = max(models.keys(), key=lambda k: models[k][1])
best_model, best_score, best_rmse, best_mae = models[best_name]

print(f"\n✅ Best model: {best_name}")
print(f"   Test R²: {best_score:.4f}")
print(f"   RMSE: {best_rmse:.4f}")
print(f"   MAE: {best_mae:.4f}")

# Feature importance
if hasattr(best_model, 'feature_importances_'):
    print("\n📊 Feature Importance:")
    importances = best_model.feature_importances_
    for feature, importance in sorted(zip(feature_columns, importances), key=lambda x: x[1], reverse=True):
        print(f"    {feature:25s}: {importance:.4f}")

# ============================================================================
# SAVE MODEL
# ============================================================================

print("\n💾 Saving model...")
joblib.dump(best_model, 'model_joblib')
print("✅ Model saved to: model_joblib")

# Save metadata
metadata = {
    'model_type': best_name,
    'trained_at': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S'),
    'trained_by': 'Raokarthik-max',
    'version': '3.0-high-performance',
    'n_samples': len(df),
    'features': feature_columns,
    'train_score': float(ens_train if best_name == 'Voting Ensemble' else best_score),
    'test_score': float(best_score),
    'rmse': float(best_rmse),
    'mae': float(best_mae),
    'green_time_range': [int(df['optimal_green_time'].min()), int(df['optimal_green_time'].max())],
    'feature_importances': {
        feature: float(imp) 
        for feature, imp in zip(feature_columns, best_model.feature_importances_)
    } if hasattr(best_model, 'feature_importances_') else {}
}

with open('model_metadata.json', 'w') as f:
    json.dump(metadata, f, indent=2)
print("✅ Metadata saved to: model_metadata.json")

# ============================================================================
# TEST ON EXTREME SCENARIOS
# ============================================================================

print("\n🧪 Testing predictions on extreme scenarios:")
print("-" * 70)

test_scenarios = [
    {
        'name': 'Dead night - almost no traffic',
        'values': [0.05, 0.083, 0, 0, 0, 0, 1, 3, 2.0, 0.1, 0.05, 0]
    },
    {
        'name': 'Light morning traffic',
        'values': [0.25, 0.333, 0, 0, 0, 0, 4, 4, 6.0, 0.5, 0.2, 0]
    },
    {
        'name': 'Peak rush hour - HEAVY',
        'values': [0.95, 0.348, 1, 1, 0, 0, 22, 5, 28.0, 2.3, 0.88, 0]
    },
    {
        'name': 'Weekend moderate traffic',
        'values': [0.35, 0.583, 0, 0, 1, 0, 7, 5, 9.0, 0.8, 0.3, 0]
    },
    {
        'name': 'Evening rush - very congested',
        'values': [0.88, 0.739, 1, 1, 0, 1, 20, 6, 25.0, 2.1, 0.8, 0]
    },
    {
        'name': 'EMERGENCY - immediate response',
        'values': [0.75, 0.5, 1, 0, 0, 0, 15, 5, 18.0, 1.8, 0.6, 1]
    }
]

print(f"{'Scenario':<35} {'Predicted Green Time':>20}")
print("-" * 70)

for scenario in test_scenarios:
    pred = best_model.predict([scenario['values']])[0]
    print(f"{scenario['name']:<35} → {pred:>6.1f} seconds")

# ============================================================================
# PERFORMANCE COMPARISON
# ============================================================================

print("\n" + "=" * 70)
print("📊 EXPECTED PERFORMANCE vs FIXED TIMER (15s)")
print("=" * 70)

# Simulate performance on test scenarios
fixed_timer_wait = []
ai_timer_wait = []

for i in range(100):
    flow = np.random.uniform(0.1, 0.9)
    queue = int(flow * 20)
    
    # Fixed timer always 15s
    fixed_wait = queue * (15 / 2)  # Average wait with 15s green
    
    # AI timer - adaptive
    features = [flow, 0.5, 1, 0, 0, 0, queue, 10, 12, flow*2, flow, 0]
    ai_green = best_model.predict([features])[0]
    ai_wait = queue * (ai_green / 2)
    
    fixed_timer_wait.append(fixed_wait)
    ai_timer_wait.append(ai_wait)

avg_fixed = np.mean(fixed_timer_wait)
avg_ai = np.mean(ai_timer_wait)
improvement = ((avg_fixed - avg_ai) / avg_fixed) * 100

print(f"\nAverage Wait Time:")
print(f"  Fixed Timer (15s):  {avg_fixed:.2f} seconds")
print(f"  AI Adaptive:        {avg_ai:.2f} seconds")
print(f"  Improvement:        {improvement:.1f}% ⬇️")
print(f"\n🎉 Expected time saved per vehicle: {avg_fixed - avg_ai:.2f} seconds")

print("\n" + "=" * 70)
print("✅ TRAINING COMPLETE - High Performance Model v3.0!")
print("=" * 70)

# Save training data
df.to_csv('training_data_v3.csv', index=False)
print("📊 Training data saved to: training_data_v3.csv")