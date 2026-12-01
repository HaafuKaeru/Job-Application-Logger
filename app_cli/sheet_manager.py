import requests
import os
import dotenv


dotenv.load_dotenv("../.env")
SHEETY_API_BEARER_TOKEN = os.getenv("sheety_job_applications_api_bearer_token")
SHEETY_API_URL = os.getenv("sheety_job_applications_api_url")


class SheetManager:
    """
    Class to manage the Google sheet (Sheety API)
    """
    def __init__(self):
        self.bearer_token = SHEETY_API_BEARER_TOKEN
        self.url = SHEETY_API_URL
        self._check_env_vars()

    def _api_header(self):
        auth_header = {
            "Authorization": f"Bearer {self.bearer_token}",
        }
        return auth_header

    def add_row(self, company_name, location, position_name, date, link, site):
        post_params = {
            "companiesList": {
                "company": company_name,
                "role": position_name,
                "link": link,
                "location": location,
                "date": date,
                "site": site,
                "cvStage": "",  # updated manually
                "interviewStage": "",  # updated manually
            }
        }
        rsp = requests.post(
            url=self.url,
            json=post_params,
            headers=self._api_header(),
        )
        rsp.raise_for_status()
        return rsp.json()

    def _check_env_vars(self):
        if not all((self.url, self.bearer_token)):
            raise EnvironmentError("Environmental variables are not properly loaded. Check the .env file.")