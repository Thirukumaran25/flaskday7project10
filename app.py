from flask import Flask, request
from flask_restful import Resource, Api, abort

app = Flask(__name__)
api = Api(app)

workouts = {}
current_id = 1

def get_workout_or_404(workout_id):
    if workout_id not in workouts:
        abort(404, message=f"Workout {workout_id} not found")
    return workouts[workout_id]

def is_valid_duration(duration):
    try:
        return float(duration) > 0
    except (ValueError, TypeError):
        return False

class WorkoutListResource(Resource):
    def get(self):
        return list(workouts.values()), 200

    def post(self):
        global current_id
        data = request.get_json()

        user = data.get("user")
        workout_type = data.get("type")
        duration = data.get("duration")

        if not user or not workout_type or duration is None:
            abort(400, message="Fields 'user', 'type', and 'duration' are required.")

        if not is_valid_duration(duration):
            abort(400, message="Duration must be a number greater than 0.")

        workout = {
            "id": current_id,
            "user": user,
            "type": workout_type,
            "duration": float(duration)
        }
        workouts[current_id] = workout
        current_id += 1
        return workout, 201

class WorkoutResource(Resource):
    def get(self, id):
        return get_workout_or_404(id), 200

    def put(self, id):
        workout = get_workout_or_404(id)
        data = request.get_json()

        if "user" in data:
            workout["user"] = data["user"]
        if "type" in data:
            workout["type"] = data["type"]
        if "duration" in data:
            if not is_valid_duration(data["duration"]):
                abort(400, message="Duration must be a number greater than 0.")
            workout["duration"] = float(data["duration"])

        return workout, 200

    def delete(self, id):
        get_workout_or_404(id)
        del workouts[id]
        return {"message": f"Workout {id} deleted"}, 200

class WorkoutSummaryResource(Resource):
    def get(self):
        summary = {}
        for w in workouts.values():
            summary[w["user"]] = summary.get(w["user"], 0) + w["duration"]
        return {"total_duration_per_user": summary}, 200


api.add_resource(WorkoutListResource, "/workouts")
api.add_resource(WorkoutResource, "/workouts/<int:id>")
api.add_resource(WorkoutSummaryResource, "/summary")


if __name__ == "__main__":
    app.run(debug=True)
