"""Compare the catalogue's hand-set vectors with ratings collected from people.

No real ratings have been collected yet, so nothing in Omega Prime has been validated.
Meeting the criteria here is a first check, not proof: they are hand-set too.

CORRECTED 2026-12-28. The original called ``1 / (1 + |difference|)`` a "correlation". It
was not one, and it could not fall below 0.5 even for exact opposites, so neutral ratings
passed the vector criterion. It is now a closeness from 0 (opposite) to 1 (identical), and
the catalogue vector must also beat a neutral guess (0.5 on every dimension).
"""
import csv
import json
from datetime import datetime
from typing import Any, Dict, List, Optional

from .vectors import EVIDENCE, SynthiumVector

DIMENSIONS = ("v", "R", "r", "C", "S")
NEUTRAL = SynthiumVector(v=0.5, R=0.5, r=0.5, C=0.5, S=0.5)


def closeness(a: float, b: float) -> float:
    """1 when equal, 0 at opposite ends of the 0..1 scale."""
    return max(0.0, 1.0 - abs(a - b))


class SynthiumValidator:
    """Checks catalogue vectors against people's ratings"""

    # Hand-set thresholds.
    CRITERIA = {"vector_closeness": 0.7, "phase_accuracy": 0.8, "wellbeing_closeness": 0.6}

    def __init__(self, engine):
        self.engine = engine
        self.validation_results: List[Dict] = []

    async def validate_phenomenon(self, phenomenon_id: int, empirical_data: List[Dict],
                                  data_source: str = "unspecified") -> Dict:
        """Compare one catalogue entry with ratings.

        Each rating may hold ``vector`` (all five dimensions), ``phase`` and ``wellbeing``
        (0..1). ``data_source`` is stored with the result: say where the data came from,
        and say so if it is invented.
        """
        phenomenon = self.engine.db.get_phenomenon(phenomenon_id)
        if not phenomenon:
            return {"error": f"Phenomenon {phenomenon_id} not found"}

        predicted = self.engine.estimate_phenomenon_vector(phenomenon)
        ratings = self._rated_vectors(empirical_data)
        vector = self._vector_closeness(predicted, ratings)
        neutral = self._vector_closeness(NEUTRAL, ratings)
        metrics = {
            "vector_closeness": vector["overall"],
            "neutral_guess_closeness": neutral["overall"],
            "phase_accuracy": self._phase_accuracy(phenomenon, empirical_data),
            "wellbeing_closeness": self._wellbeing_closeness(predicted, empirical_data),
        }
        result = {
            "evidence": EVIDENCE,
            "data_source": data_source,
            "phenomenon_id": phenomenon_id,
            "phenomenon_name": phenomenon.term,
            "predicted_vector": predicted.to_dict(),
            "validation_metrics": {k: None if x is None else round(x, 3) for k, x in metrics.items()},
            "closeness_by_dimension": {k: None if vector[k] is None else round(vector[k], 3)
                                       for k in DIMENSIONS},
            "criteria_met": self._criteria_met(metrics),
            "timestamp": datetime.now().isoformat(),
            "sample_size": len(empirical_data),
        }
        self.validation_results.append(result)
        return result

    @staticmethod
    def _rated_vectors(empirical_data: List[Dict]) -> List[SynthiumVector]:
        """Rated vectors. A missing dimension is an error, not a silent 0.5."""
        out = []
        for entry in empirical_data:
            if "vector" not in entry:
                continue
            missing = [k for k in DIMENSIONS if k not in entry["vector"]]
            if missing:
                raise ValueError(f"rating is missing dimensions: {', '.join(missing)}")
            out.append(SynthiumVector.from_dict(entry["vector"]))
        return out

    @staticmethod
    def _vector_closeness(predicted: SynthiumVector,
                          ratings: List[SynthiumVector]) -> Dict[str, Optional[float]]:
        """Closeness to the mean rating, per dimension and averaged. None if not rated."""
        if not ratings:
            return dict.fromkeys(DIMENSIONS + ("overall",))
        out: Dict[str, Optional[float]] = {}
        for k in DIMENSIONS:
            mean = sum(getattr(x, k) for x in ratings) / len(ratings)
            out[k] = closeness(getattr(predicted, k), mean)
        out["overall"] = sum(out[k] for k in DIMENSIONS) / len(DIMENSIONS)
        return out

    @staticmethod
    def _phase_accuracy(phenomenon: Any, empirical_data: List[Dict]) -> Optional[float]:
        """Share of rated phases equal to the catalogue label. None if none were rated."""
        phases = [e["phase"] for e in empirical_data if "phase" in e]
        if not phases:
            return None
        return sum(p == phenomenon.phase for p in phases) / len(phases)

    def _wellbeing_closeness(self, predicted: SynthiumVector,
                             empirical_data: List[Dict]) -> Optional[float]:
        """Closeness to people's own wellbeing ratings. None if none were given.

        Wellbeing is not derived from the rated vectors: that would test the formula
        against itself.
        """
        scores = [e["wellbeing"] for e in empirical_data if "wellbeing" in e]
        if not scores:
            return None
        return closeness(self.engine.calculate_wellbeing(predicted), sum(scores) / len(scores))

    def _criteria_met(self, metrics: Dict[str, Optional[float]]) -> bool:
        """True only if everything was measured, clears its threshold and beats neutral."""
        if any(metrics[k] is None or metrics[k] < limit for k, limit in self.CRITERIA.items()):
            return False
        return metrics["vector_closeness"] > metrics["neutral_guess_closeness"]

    async def run_validation_study(self, phenomenon_ids: List[int],
                                   participant_data: Dict[str, List[Dict]],
                                   data_source: str = "unspecified") -> Dict:
        """Check several phenomena"""
        results = {}
        for pid in phenomenon_ids:
            ratings = [e for entries in participant_data.values() for e in entries
                       if e.get("phenomenon_id") == pid]
            results[pid] = await self.validate_phenomenon(pid, ratings, data_source)

        met = sum(1 for r in results.values() if r.get("criteria_met"))
        total = len(results)
        return {
            "evidence": EVIDENCE,
            "data_source": data_source,
            "study_id": f"study_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "summary": {
                "total_phenomena": total,
                "criteria_met": met,
                "criteria_not_met": total - met,
            },
            "detailed_results": results,
            "recommendations": self._recommendations(results),
        }

    @staticmethod
    def _recommendations(results: Dict) -> List[str]:
        far = []
        for pid, result in results.items():
            m = result.get("validation_metrics")
            if m and m["vector_closeness"] is not None and (
                    m["vector_closeness"] <= m["neutral_guess_closeness"]
                    or m["vector_closeness"] < SynthiumValidator.CRITERIA["vector_closeness"]):
                far.append(pid)
        return [f"Re-evaluate vector mappings for phenomena: {far}"] if far else []

    def export_validation_results(self, format: str = "json",
                                  filepath: Optional[str] = None) -> str:
        """Write all results so far to a JSON or CSV file"""
        if format not in ("json", "csv"):
            raise ValueError(f"Unsupported format: {format}")
        if not filepath:
            filepath = f"validation_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{format}"
        if format == "json":
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump({
                    "metadata": {
                        "generated_at": datetime.now().isoformat(),
                        "engine_version": "2.1.0",
                        "evidence": EVIDENCE,
                        "total_validations": len(self.validation_results),
                    },
                    "results": self.validation_results,
                }, f, indent=2)
        else:
            self._export_to_csv(filepath)
        return filepath

    def _export_to_csv(self, filepath: str):
        metrics = ["vector_closeness", "neutral_guess_closeness", "phase_accuracy",
                   "wellbeing_closeness"]
        plain = ["criteria_met", "sample_size", "data_source", "evidence", "timestamp"]
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["phenomenon_id", "phenomenon_name"] + metrics + plain)
            for r in self.validation_results:
                writer.writerow([r["phenomenon_id"], r["phenomenon_name"]]
                                + [r["validation_metrics"][m] for m in metrics]
                                + [r[k] for k in plain])
