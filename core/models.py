# core/models.py
from dataclasses import asdict, dataclass, field
from typing import List, Optional


@dataclass
class Provider:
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

    def to_json(self):
        return asdict(self)
