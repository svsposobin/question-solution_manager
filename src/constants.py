from pathlib import Path
from typing import Dict, Any

API_DOC_METADATA: Dict[str, Any] = {
    "title": "QUESTION->SOLUTION MANAGER",
    "description": "Сервис по работе вопросами -> ответами",
    "version": "1.0.0",
}

PROJECT_ROOT: Path = Path(__file__).parent.parent
