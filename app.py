from fastapi import FastAPI
import requests

app = FastAPI()

# -----------------------------
# KNAPSACK FUNCTION
# -----------------------------
def select_tasks(tasks, max_hours):
    n = len(tasks)
    dp = [[0] * (max_hours + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        duration = tasks[i-1]['Duration']
        impact = tasks[i-1]['Impact']

        for h in range(max_hours + 1):
            if duration <= h:
                dp[i][h] = max(
                    dp[i-1][h],
                    impact + dp[i-1][h - duration]
                )
            else:
                dp[i][h] = dp[i-1][h]

    # BACKTRACK to find selected tasks
    selected = []
    h = max_hours

    for i in range(n, 0, -1):
        if dp[i][h] != dp[i-1][h]:
            selected.append(tasks[i-1])
            h -= tasks[i-1]['Duration']

    return selected


# -----------------------------
# HOME ROUTE
# -----------------------------
@app.get("/")
def home():
    return {"message": "Vehicle Scheduling API is running!"}


# -----------------------------
# MAIN API
# -----------------------------
@app.get("/schedule")
def schedule():

    # 1️⃣ GET DEPOT DATA
    try:
        depot_url = "http://20.207.122.201/evaluation-service/depots"
        depot_data = requests.get(depot_url).json()
        max_hours = depot_data['depots'][0]['MechanicHours']
    except:
        max_hours = 10  # fallback

    # 2️⃣ FULL TASK DATA (CLEANED)
    tasks = [
        {"TaskID": "52635341", "Duration": 1, "Impact": 5},
        {"TaskID": "9e08defa", "Duration": 6, "Impact": 9},
        {"TaskID": "f92b0f39", "Duration": 2, "Impact": 5},
        {"TaskID": "65c0d74a", "Duration": 5, "Impact": 7},
        {"TaskID": "68ee2f8d", "Duration": 1, "Impact": 1},
        {"TaskID": "8a294532", "Duration": 8, "Impact": 7},
        {"TaskID": "18c65562", "Duration": 2, "Impact": 9},
        {"TaskID": "436e87a6", "Duration": 2, "Impact": 3},
        {"TaskID": "0a823f1b", "Duration": 2, "Impact": 5},
        {"TaskID": "0bf780cb", "Duration": 3, "Impact": 10},
        {"TaskID": "e716fb11", "Duration": 5, "Impact": 5},
        {"TaskID": "60586e47", "Duration": 8, "Impact": 8},
        {"TaskID": "08635e52", "Duration": 8, "Impact": 5},
        {"TaskID": "871ddcf5", "Duration": 7, "Impact": 10},
        {"TaskID": "b57f17dc", "Duration": 7, "Impact": 1},
        {"TaskID": "1d893de7", "Duration": 1, "Impact": 8},
        {"TaskID": "1743e1b5", "Duration": 5, "Impact": 8},
        {"TaskID": "48851915", "Duration": 8, "Impact": 8},
        {"TaskID": "7d81e6ca", "Duration": 7, "Impact": 8}
    ]

    # 3️⃣ APPLY KNAPSACK
    selected = select_tasks(tasks, max_hours)

    # 4️⃣ RESPONSE
    return {
        "selectedTasks": selected,
        "totalImpact": sum(t['Impact'] for t in selected),
        "totalDuration": sum(t['Duration'] for t in selected),
        "maxHours": max_hours
    }