"""Command-line tour of the engine. Every number printed is UNTESTED.

    python -m synthium.legacy.omega_prime.examples.cli_example
"""
from synthium.legacy.omega_prime import SynthiumEngine, SynthiumVector
from synthium.legacy.omega_prime.vectors import PREDEFINED_VECTORS

PROMPTS = {
    "v": "Velocity (0=stuck, 1=rushing)",
    "R": "Resistance (0=smooth, 1=blocked)",
    "r": "Resonance (0=isolated, 1=connected)",
    "C": "Capacity (0=depleted, 1=full)",
    "S": "Entropy (0=ordered, 1=chaotic)",
}


def show(engine, vector):
    a = engine.analyze_state(vector)
    print(f"Vector: {vector}   [{a['evidence']}]")
    print(f"  wellbeing {a['wellbeing_score']}, stability {a['stability']}, phase {a['phase']}")
    for p in a["similar_phenomena"][:3]:
        print(f"  near: {p['phenomenon']} ({p['similarity']})")
    for text in a["insights"] + a["recommendations"]:
        print(f"  - {text}")
    print()


def main():
    engine = SynthiumEngine()
    print("Omega Prime. Hand-set numbers, UNTESTED. Not medical advice.\n")
    show(engine, PREDEFINED_VECTORS["burnout"])

    plan = engine.create_transformation_plan(PREDEFINED_VECTORS["burnout"], "peace")
    print(f"burnout -> peace: distance {plan['distance']} ({plan['estimated_difficulty']})")
    for step in plan["steps"]:
        print(f"  {step['dimension']} {step['change']:+.3f}: {step['action']}")

    print("\nYour own vector (blank or q to quit)")
    while True:
        values = {}
        for key, prompt in PROMPTS.items():
            try:
                text = input(f"  {prompt}: ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                return
            if text.lower() in ("", "q"):
                return
            try:
                values[key] = float(text)
            except ValueError:
                print("  Please enter a number from 0 to 1.")
                break
        else:
            show(engine, SynthiumVector(**values))


if __name__ == "__main__":
    main()
