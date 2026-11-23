from services.time_features import get_time_features


features = get_time_features(
    hour=14,
    day_of_week=1,
    month=9
)

print("Time features:")

for name, value in features.items():
    print(f"{name}: {value:.6f}")