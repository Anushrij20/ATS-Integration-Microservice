import json
from services.ats_client import ZohoRecruitClient

def create_candidate(event, context):
    try:
        body = json.loads(event.get("body") or "{}")

        required = ["name", "email", "phone", "resume_url", "job_id"]
        missing = [field for field in required if not body.get(field)]

        if missing:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": f"Missing fields: {', '.join(missing)}"})
            }

        client = ZohoRecruitClient()

        name_parts = body["name"].split()
        first_name = name_parts[0] if name_parts else body["name"]
        last_name = " ".join(name_parts[1:]) if len(name_parts) > 1 else "Candidate"

        candidate_payload = {
            "First_Name": first_name,
            "Last_Name": last_name,
            "Email": body["email"],
            "Phone": body["phone"]
        }

        created = client.create_candidate(candidate_payload)

        created_items = created.get("data", [])
        if not created_items:
            return {
                "statusCode": 500,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Zoho did not return created candidate data"})
            }

        details = created_items[0].get("details", {})
        candidate_id = details.get("id")

        if not candidate_id:
            return {
                "statusCode": 500,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Candidate created but no candidate ID returned"})
            }

        association = client.associate_candidate_with_job(candidate_id, body["job_id"])

        return {
            "statusCode": 201,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({
                "message": "Candidate created and associated with job successfully",
                "candidate_id": candidate_id,
                "association_result": association
            })
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": f"Failed to create candidate: {str(e)}"})
        }
