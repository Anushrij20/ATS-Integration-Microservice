import json
from services.ats_client import ZohoRecruitClient

def map_application(app, job_id):
    candidate = app.get("Candidate_Name", {}) or {}

    if isinstance(candidate, dict):
        candidate_name = candidate.get("name", "")
        candidate_id = candidate.get("id", "")
    else:
        candidate_name = ""
        candidate_id = ""

    return {
        "id": str(app.get("id", "")),
        "candidate_name": candidate_name,
        "email": app.get("Email", ""),
        "status": app.get("Application_Status") or "APPLIED",
        "job_id": str(job_id),
        "candidate_id": str(candidate_id)
    }

def get_applications(event, context):
    try:
        params = event.get("queryStringParameters") or {}
        job_id = params.get("job_id")

        if not job_id:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "job_id is required"})
            }

        client = ZohoRecruitClient()
        data = client.search_applications(job_id)

        applications = data.get("data", [])
        items = [map_application(app, job_id) for app in applications]

        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"items": items})
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": f"Failed to fetch applications: {str(e)}"})
        }
