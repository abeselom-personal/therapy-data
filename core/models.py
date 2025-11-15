from dataclasses import asdict, dataclass, field
from typing import List, Optional


@dataclass
class Address:
    address_purpose: str = ""
    address_type: str = ""
    address_1: str = ""
    address_2: str = ""
    city: str = ""
    state: str = ""
    postal_code: str = ""
    country_code: str = ""
    country_name: str = ""
    telephone_number: str = ""


@dataclass
class Taxonomy:
    code: str = ""
    taxonomy_group: str = ""
    desc: str = ""
    state: str = ""
    license: str = ""
    primary: bool = False


@dataclass
class Identifier:
    code: str = ""
    desc: str = ""
    issuer: Optional[str] = None
    identifier: str = ""
    state: str = ""


@dataclass
class Endpoint:
    endpoint_type: str = ""
    endpoint_type_description: str = ""
    endpoint: str = ""
    affiliation: str = ""
    use: str = ""
    use_description: str = ""
    content_type_description: str = ""
    country_code: str = ""
    country_name: str = ""
    address_type: str = ""
    address_1: str = ""
    address_2: str = ""
    city: str = ""
    state: str = ""
    postal_code: str = ""


@dataclass
class Provider:
    id: str = ""
    sr_no: Optional[int] = None
    name: str = ""
    url: str = ""
    first_name: str = ""
    last_name: str = ""
    middle_name: str = ""
    name_prefix: str = ""
    name_suffix: str = ""
    credential: str = ""
    profession: str = ""
    clinic_name: str = ""
    bio: str = ""
    additional_focus: List[str] = field(default_factory=list)
    treatment_approaches: List[str] = field(default_factory=list)
    appointment_types: List[str] = field(default_factory=list)
    communities: List[str] = field(default_factory=list)
    age_groups: List[str] = field(default_factory=list)
    languages: List[str] = field(default_factory=list)
    highlights: List[str] = field(default_factory=list)
    gender: str = ""
    pronouns: str = ""
    race_ethnicity: List[str] = field(default_factory=list)
    licenses: List[str] = field(default_factory=list)
    locations: List[str] = field(default_factory=list)
    education: List[str] = field(default_factory=list)
    faiths: List[str] = field(default_factory=list)
    min_session_price: Optional[float] = None
    max_session_price: Optional[float] = None
    pay_out_of_pocket: str = ""
    individual_services: List[str] = field(default_factory=list)
    general_payment_options: List[str] = field(default_factory=list)
    availability: str = ""
    booking_summary: str = ""
    booking_url: str = ""
    listed_in_states: List[str] = field(default_factory=list)
    states: List[str] = field(default_factory=list)
    listed_in_websites: List[str] = field(default_factory=list)
    urls: List[str] = field(default_factory=list)
    connect_facebook: str = ""
    connect_instagram: str = ""
    connect_linkedin: str = ""
    connect_twitter: str = ""
    connect_website: str = ""
    main_specialties: List[str] = field(default_factory=list)
    accepted_ips: List[str] = field(default_factory=list)
    city: str = ""
    state: str = ""
    npi_number: str = ""
    sole_proprietor: str = ""
    enumeration_date: str = ""
    last_updated: str = ""
    certification_date: str = ""
    status: str = ""
    addresses: List[Address] = field(default_factory=list)
    taxonomies: List[Taxonomy] = field(default_factory=list)
    identifiers: List[Identifier] = field(default_factory=list)
    endpoints: List[Endpoint] = field(default_factory=list)

    def to_json(self):
        return asdict(self)
