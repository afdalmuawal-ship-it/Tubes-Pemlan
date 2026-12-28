from abc import ABC, abstractmethod
from typing import Literal
from pydantic import BaseModel, Field

class GradingSummary(BaseModel):
    grade: Literal["A", "B", "C", "D"]
    similarity_score: float = Field(..., ge=0.0, le=1.0)
    notes: str

class IAIEvaluator(ABC):
    @abstractmethod
    def evaluate(self, teks: str) -> dict: pass

class MockAIEvaluator(IAIEvaluator):
    # Simulasi: menilai ulasan lapangan dari jumlah kata keluhan.
    KELUHAN = ("kecewa", "buruk", "kotor", "rusak", "lambat")
    def evaluate(self, teks):
        n = sum(k in teks.lower() for k in self.KELUHAN)
        hasil = GradingSummary(grade="ABCD"[min(n, 3)], similarity_score=round(1 - n / len(self.KELUHAN), 2),
                               notes=f"Ditemukan {n} kata keluhan.")
        return hasil.model_dump()

class EvaluationService:
    def __init__(self, evaluator: IAIEvaluator): self._evaluator = evaluator
    def nilai(self, teks): return GradingSummary.model_validate(self._evaluator.evaluate(teks))
