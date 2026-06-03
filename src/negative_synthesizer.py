from dataclasses import dataclass
from typing import Any

from semantic_classes import *
from test_classes import *
from action_synthesizer import ActionSynthesizer
from setup_synthesizer import SetupSynthesizer


@dataclass(frozen=True)
class NegativePlan:
    name: str
    violated_requirement: Any
    violated_condition: Any
    preserved_requirements: list[Any]


class NegativeSynthesizer:
    def __init__(self) -> None:
        self.setup_synthesizer = SetupSynthesizer()
        self.action_synthesizer = ActionSynthesizer()

    def synthesize(self, objective: FunctionObjective) -> list[TestCase]:
        cases: list[TestCase] = []

        for index, negative in enumerate(objective.negative_objectives, 1):
            name = f"test_{objective.function}_negative_{index}"
            actors, setup, preconditions = self.setup_synthesizer.synthesize_context(
                objective,
                negative.preserved_requirements,
            )

            if negative.violated_condition is not None:
                preconditions.append(Assume(expr=negative.violated_condition))

            action = self.action_synthesizer.synthesize(objective)

            cases.append(
                TestCase(
                    name=name,
                    kind="negative",
                    actors=actors,
                    setup=setup,
                    preconditions=preconditions,
                    action=action,
                    expectations=[ExpectRevert()],
                )
            )

        return cases
