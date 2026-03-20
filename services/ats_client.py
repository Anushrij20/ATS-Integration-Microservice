import os
import requests
from dotenv import load_dotenv

load_dotenv()

ZOHO_CLIENT_ID = os.getenv("ZOHO_CLIENT_ID")
ZOHO_CLIENT_SECRET = os.getenv("ZOHO_CLIENT_SECRET")
ZOHO_REFRESH_TOKEN = os.getenv("ZOHO_REFRESH_TOKEN")
ZOHO_ACCESS_TOKEN = os.getenv("ZOHO_ACCESS_TOKEN")
ZOHO_ACCOUNTS_URL = os.getenv("ZOHO_ACCOUNTS_URL")
ZOHO_API_BASE_URL = os.getenv("ZOHO_API_BASE_URL")


class ZohoRecruitClient:
    def __init__(self):
        self.access_token = ZOHO_ACCESS_TOKEN
        self.refresh_token = ZOHO_REFRESH_TOKEN
        self.client_id = ZOHO_CLIENT_ID
        self.client_secret = ZOHO_CLIENT_SECRET
        self.accounts_url = ZOHO_ACCOUNTS_URL
        self.api_base_url = ZOHO_API_BASE_URL

    def _headers(self):
        return {
            "Authorization": f"Zoho-oauthtoken {self.access_token}"
        }

    def _refresh_access_token(self):
        url = f"{self.accounts_url}/oauth/v2/token"
        data = {
            "refresh_token": self.refresh_token,
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "grant_type": "refresh_token"
        }

        response = requests.post(url, data=data, timeout=20)
        response.raise_for_status()
        token_data = response.json()

        if "access_token" not in token_data:
            raise Exception(f"Refresh failed: {token_data}")

        self.access_token = token_data["access_token"]
        return self.access_token

    def _request(self, method, url, **kwargs):
        headers = kwargs.pop("headers", {})
        merged_headers = {**self._headers(), **headers}

        response = requests.request(method, url, headers=merged_headers, timeout=20, **kwargs)

        if response.status_code == 401:
            self._refresh_access_token()
            merged_headers = {**self._headers(), **headers}
            response = requests.request(method, url, headers=merged_headers, timeout=20, **kwargs)

        return response

    def get_jobs(self):
        url = f"{self.api_base_url}/JobOpenings"
        response = self._request("GET", url)

        if response.status_code == 204:
            return {"data": []}

        response.raise_for_status()
        return response.json()

    def create_candidate(self, payload):
        url = f"{self.api_base_url}/Candidates"
        response = self._request("POST", url, json={"data": [payload]})
        response.raise_for_status()
        return response.json()

    def associate_candidate_with_job(self, candidate_id, job_id):
        url = f"{self.api_base_url}/Candidates/actions/associate"
        payload = {
            "data": [
                {
                    "ids": [str(candidate_id)],
                    "Jobids": [str(job_id)]
                }
            ]
        }

        response = self._request("PUT", url, json=payload)

        if response.status_code >= 400:
            raise Exception(f"Associate failed: {response.text}")

        return response.json()

    def search_applications(self, job_id):
        url = f"{self.api_base_url}/Applications/search"
        params = {
            "criteria": f"(Job_Opening_Name:equals:{job_id})"
        }

        response = self._request("GET", url, params=params)

        if response.status_code == 204:
            return {"data": []}

        response.raise_for_status()
        return response.json()
