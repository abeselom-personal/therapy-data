# scrapers/therapyfinder.py
import asyncio
from typing import Dict, List

import requests

from core.models import Address, Endpoint, Identifier, Provider, Taxonomy
from helpers.get_npi_record import get_npi_record
from helpers.save_to_json import save_to_json
from scrapers.base import BaseScraper


class TherapyFinderScraper(BaseScraper):
    def __init__(self):
        super().__init__(max_concurrent=10)
        self.api_url = "https://therapyfinder.com/api/clinicians"
        self.rate_limit_delay = 0.1  # 100ms between requests

    async def get_all_states(self):
        """Get all available states"""
        url = "https://therapyfinder.com/api/browse-states"
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            data = response.json()

            all_states = []
            for item in data["data"]:
                states_list = item["attributes"].get("states", [])
                all_states.extend(states_list)

            # Remove duplicates while preserving order
            unique_states = list(dict.fromkeys(all_states))
            print(f"Found {len(unique_states)} unique states")
            return unique_states

        except Exception as e:
            print(f"Failed to fetch states: {e}")
            return []

    async def get_cities_for_state(self, state_name):
        """Get cities for a specific state"""
        state_param = state_name.lower()
        url = f"https://therapyfinder.com/api/browse-cities?filter[state]={state_param}"

        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            data = response.json()

            all_cities = []
            for item in data["data"]:
                cities_list = item["attributes"].get("cities", [])
                all_cities.extend(cities_list)

            unique_cities = list(dict.fromkeys(all_cities))
            print(f"Found {len(unique_cities)} cities in {state_name}")
            return unique_cities

        except Exception as e:
            print(f"Failed to fetch cities for {state_name}: {e}")
            return []

    async def scrape(self) -> List[Provider]:
        """Main scraping method"""
        await self.setup()

        try:
            # Get all states
            states = await self.get_all_states()
            save_to_json(
                [state for state in states],
                "./logs/therapyfinder/therapyfinder_states.json",
            )
            if not states:
                print("No states found to scrape")
                return []

            all_providers = []

            # Scrape each state
            for state in states[0:1]:
                print(f"\nScraping state: {state}")
                state_providers = await self.scrape_state(state)
                all_providers.extend(state_providers)
                print(
                    f"Completed {state}. Total providers so far: {len(all_providers)}"
                )

            return all_providers

        finally:
            await self.close()

    async def scrape_state(self, state: str) -> List[Provider]:
        """Scrape all providers in a state"""
        cities = await self.get_cities_for_state(state)

        if not cities:
            return []

        save_to_json(
            [citie for citie in cities],
            "./logs/therapyfinder/therapyfinder_cities.json",
        )
        state_providers = []

        # Process cities with concurrency control
        semaphore = asyncio.Semaphore(self.max_concurrent)

        async def scrape_city_with_semaphore(city):
            async with semaphore:
                return await self.scrape_city(city, state)

        tasks = [scrape_city_with_semaphore(city) for city in cities[:1]]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Collect successful results
        for result in results:
            if isinstance(result, Exception):
                print(f"City scraping error: {result}")
            elif isinstance(result, list):
                state_providers.extend(result)

        return state_providers

    async def scrape_city(self, city: str, state: str) -> List[Provider]:
        """Scrape all providers in a city"""
        city_name, state_code = map(str.strip, city.split(","))
        city_param = (
            f"{city_name.lower().replace(' ', '-')}-{state_code.lower()}"
        )

        print(f"Scraping city: {city_name}, {state}")
        providers = []
        page = 1
        has_more_pages = True

        while has_more_pages:
            # Rate limiting
            await asyncio.sleep(self.rate_limit_delay)

            # API parameters
            params = {
                "featureFlags[featureUseActiveLocationList]": "true",
                "featureFlags[featureUseStatewideTelehealth]": "true",
                "filter[directoryPageUrl]": city_param,
                "include": "specialties,insuranceCarriers,clinicianProfessionalLicenses.globalLicenseType,offices,availabilities,practice",
                "page[size]": 20,
                "page[number]": page,
            }

            data = await self.fetch_api_page(params)
            if not data or not data.get("data"):
                print(f"No data found for {city_name} page {page}")
                break
            # Process clinicians on this page
            for clinician in data["data"][:1]:

                save_to_json(
                    [clinician],
                    "./logs/therapyfinder/therapyfinder_clinician.json",
                )
                provider = self.parse_clinician(clinician, state, city_name)
                if provider:
                    providers.append(provider)

            print(
                f"Page {page} for {city_name}: {len(data['data'])} clinicians"
            )

            save_to_json(
                [provider for provider in providers],
                "./logs/therapyfinder/therapyfinder_providers.json",
            )
            # Check for next page
            if "next" not in data.get("links", {}):
                has_more_pages = False
            else:
                page += 1

        print(f"Completed {city_name}: {len(providers)} providers")
        return providers

    async def fetch_api_page(self, params: Dict) -> Dict:
        """Fetch a single API page"""
        try:
            async with self.session.get(
                self.api_url, params=params
            ) as response:
                response.raise_for_status()
                return await response.json()
        except Exception as e:
            print(f"API request failed: {e}")
            return None

    def parse_clinician(
        self, clinician: Dict, state: str, city: str
    ) -> Provider:
        """Parse clinician data into Provider model and enrich with NPI data"""
        try:
            attributes = clinician["attributes"]

            provider = Provider(
                id=attributes.get("id", ""),
                sr_no=None,
                url=f"https://therapyfinder.com/therapist/{attributes.get("slug")}",
                name=attributes.get("displayName", ""),
                first_name=attributes.get("firstName", ""),
                last_name=attributes.get("lastName", ""),
                middle_name=attributes.get("middleName", ""),
                name_prefix="",
                name_suffix=attributes.get("suffix", ""),
                credential=attributes.get("title", ""),
                profession=attributes.get("globalProfessionName", ""),
                clinic_name="",
                bio=attributes.get("bio", ""),
                additional_focus=[],
                treatment_approaches=[
                    t.get("name") for t in attributes.get("allServices", [])
                ],
                appointment_types=[],
                communities=[
                    c.get("name") for c in attributes.get("communities", [])
                ],
                age_groups=[
                    a.get("name") for a in attributes.get("ageGroups", [])
                ],
                languages=[
                    l.get("name") for l in attributes.get("languages", [])
                ],
                highlights=[],
                gender=(
                    [g.get("name") for g in attributes.get("gender", [])][0]
                    if attributes.get("gender")
                    else ""
                ),
                pronouns=(
                    [p.get("name") for p in attributes.get("pronouns", [])][0]
                    if attributes.get("pronouns")
                    else ""
                ),
                race_ethnicity=[
                    r.get("name") for r in attributes.get("raceEthnicities", [])
                ],
                licenses=[],
                locations=[],
                education=[
                    e.get("name")
                    for e in attributes.get("clinicalEducations", [])
                ],
                faiths=[f.get("name") for f in attributes.get("faiths", [])],
                min_session_price=(
                    float(attributes.get("fees", [{}])[0].get("min_fee", 0))
                    if attributes.get("fees")
                    else None
                ),
                max_session_price=(
                    float(attributes.get("fees", [{}])[0].get("max_fee", 0))
                    if attributes.get("fees")
                    else None
                ),
                pay_out_of_pocket="",
                individual_services=[],
                general_payment_options=[],
                availability="",
                booking_summary="",
                booking_url=attributes.get("links", {}).get("self", ""),
                listed_in_states=[],
                states=[],
                listed_in_websites=[],
                urls=[attributes.get("links", {}).get("self", "")],
                connect_facebook=attributes.get("facebookUrl", ""),
                connect_instagram=attributes.get("instagramUrl", ""),
                connect_linkedin=attributes.get("linkedinUrl", ""),
                connect_twitter=attributes.get("twitterUrl", ""),
                connect_website="",
                main_specialties=[
                    s.get("name") for s in attributes.get("allSpecialties", [])
                ],
                accepted_ips=[
                    i.get("name")
                    for i in attributes.get("allInsuranceCarriers", [])
                ],
                city=city or "",
                npi_number=attributes.get("npiNumber", ""),
            )

            # Fetch NPI record
            npi_data = get_npi_record(
                npi_number=provider.npi_number,
                firstName=provider.first_name,
                lastName=provider.last_name,
                city=city,
                state=state,
            )

            if npi_data:
                # Map relevant NPI fields
                basic_info = npi_data.get("basic", {})
                addresses = npi_data.get("addresses", [])
                provider.npi_number = npi_data.get(
                    "number", provider.npi_number
                )
                provider.enumeration_date = npi_data.get("enumeration_date")
                provider.last_updated = npi_data.get("last_updated")
                provider.status = npi_data.get("status")
                provider.city = (
                    addresses[0].get("city") if addresses else provider.city
                )
                provider.state = (
                    addresses[0].get("state") if addresses else state
                )

                # Addresses
                provider.addresses = [
                    Address(
                        address_purpose=a.get("address_purpose", ""),
                        address_type=a.get("address_type", ""),
                        address_1=a.get("address_1", ""),
                        address_2=a.get("address_2", ""),
                        city=a.get("city", ""),
                        state=a.get("state", ""),
                        postal_code=a.get("postal_code", ""),
                        country_code=a.get("country_code", ""),
                        country_name=a.get("country_name", ""),
                        telephone_number=a.get("telephone_number", ""),
                    )
                    for a in addresses
                ]

                # Taxonomies
                provider.taxonomies = [
                    Taxonomy(
                        code=t.get("code", ""),
                        taxonomy_group=t.get("taxonomy_group", ""),
                        desc=t.get("desc", ""),
                        state=t.get("state", ""),
                        license=t.get("license", ""),
                        primary=t.get("primary", False),
                    )
                    for t in npi_data.get("taxonomies", [])
                ]

                # Identifiers
                provider.identifiers = [
                    Identifier(
                        code=i.get("code", ""),
                        desc=i.get("desc", ""),
                        issuer=i.get("issuer"),
                        identifier=i.get("identifier", ""),
                        state=i.get("state", ""),
                    )
                    for i in npi_data.get("identifiers", [])
                ]

                # Endpoints
                provider.endpoints = [
                    Endpoint(
                        endpoint_type=e.get("endpoint_type", ""),
                        endpoint_type_description=e.get(
                            "endpoint_type_description", ""
                        ),
                        endpoint=e.get("endpoint", ""),
                        affiliation=e.get("affiliation", ""),
                        use=e.get("use", ""),
                        use_description=e.get("use_description", ""),
                        content_type_description=e.get(
                            "content_type_description", ""
                        ),
                        country_code=e.get("country_code", ""),
                        country_name=e.get("country_name", ""),
                        address_type=e.get("address_type", ""),
                        address_1=e.get("address_1", ""),
                        address_2=e.get("address_2", ""),
                        city=e.get("city", ""),
                        state=e.get("state", ""),
                        postal_code=e.get("postal_code", ""),
                    )
                    for e in npi_data.get("endpoints", [])
                ]

            return provider

        except Exception as e:
            print(
                f"Error parsing clinician {clinician.get('id', 'unknown')}: {e}"
            )
            return None

    def extract_relationship_names(
        self, clinician: Dict, relationship: str
    ) -> List[str]:
        """Extract names from relationships"""
        try:
            # This would need to be enhanced based on actual API response structure
            # For now, return empty list - you'd need to implement based on included data
            return []
        except Exception:
            return []
