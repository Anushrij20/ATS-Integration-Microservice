import json
from services.ats_client import ZohoRecruitClient

def map_job(job):
    return {
        "id": str(job.get("id", "")),
        "title": job.get("Posting_Title") or job.get("Job_Opening_Name") or "",
        "location": job.get("City") or "",
        "status": "OPEN",
        "external_url": ""
    }

def get_jobs(event, context):
    try:
        client = ZohoRecruitClient()
        data = client.get_jobs()

        jobs = data.get("data", [])
        mapped_jobs = [map_job(job) for job in jobs]

        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"items": mapped_jobs})
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": f"Failed to fetch jobs: {str(e)}"})
        }
