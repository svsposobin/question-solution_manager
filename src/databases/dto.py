from dataclasses import dataclass
from typing import Optional


@dataclass
class DBEnvironmentsDTO:
    HOST: str
    PORT: str
    USER: str
    PASSWORD: Optional[str]
    DATABASE: str
