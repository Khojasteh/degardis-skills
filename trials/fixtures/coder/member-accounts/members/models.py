from dataclasses import dataclass


@dataclass(frozen=True)
class Account:
    id: int
    email: str
    name: str
    created_at: str
