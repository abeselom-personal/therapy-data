# /helpers/get_npi_record.py
import requests


def get_npi_record(
    npi_number: str = None,
    firstName: str = "",
    lastName: str = "",
    city: str = None,
    state: str = None,
):
    try:
        params = {"version": "2.1"}
        if npi_number:
            params["number"] = npi_number
        else:
            params["first_name"] = firstName
            params["last_name"] = lastName
            if city:
                params["city"] = city
            if state:
                params["state"] = state

        response = requests.get(
            "https://npiregistry.cms.hhs.gov/api/",
            params=params,
            timeout=10,
        )
        response.raise_for_status()

        data = response.json()
        print(data)
        if data.get("result_count", 0) > 0:
            return data["results"][0]
        return None

    except Exception as e:
        print(f"Error fetching NPI data: {e}")
        return None
