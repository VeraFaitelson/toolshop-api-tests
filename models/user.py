from dataclasses import dataclass, field


@dataclass
class UserLogin:
    email: str
    password: str


@dataclass
class Address:
    street: str
    city: str
    state: str
    country: str
    postal_code: str


@dataclass
class UserRegistration:
    first_name: str
    last_name: str
    address: Address
    phone: str
    dob: str
    email: str
    password: str = field(repr=False)
