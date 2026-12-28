"""How to call the validator. The ratings below are INVENTED, so the output shows only
that the code runs. It is not evidence for the framework.

    python -m synthium.legacy.omega_prime.examples.validation_example
"""
import asyncio

from synthium.legacy.omega_prime import SynthiumEngine, SynthiumValidator

SOURCE = "invented for this example"


def rating(pid, v, R, r, C, S, phase, wellbeing):
    return {"phenomenon_id": pid, "vector": {"v": v, "R": R, "r": r, "C": C, "S": S},
            "phase": phase, "wellbeing": wellbeing}


INVENTED = {
    "P001": [rating(1, 0.65, 0.25, 0.75, 0.85, 0.15, "integration", 0.85),
             rating(3, 0.15, 0.65, 0.25, 0.25, 0.55, "awakening", 0.30)],
    "P002": [rating(1, 0.72, 0.18, 0.82, 0.90, 0.12, "integration", 0.88),
             rating(3, 0.12, 0.72, 0.18, 0.20, 0.62, "awakening", 0.25)],
}


async def main():
    print("The ratings in this example are invented. This is a demo of the code, not a test.\n")
    validator = SynthiumValidator(SynthiumEngine())
    study = await validator.run_validation_study([1, 3], INVENTED, data_source=SOURCE)
    for result in study["detailed_results"].values():
        print(f"{result['phenomenon_name']} (n={result['sample_size']}, data: {result['data_source']})")
        for name, value in result["validation_metrics"].items():
            print(f"  {name}: {value}")
        print(f"  criteria met: {result['criteria_met']}")
    print("\nNothing has been validated: that needs ratings from real people.")


if __name__ == "__main__":
    asyncio.run(main())
