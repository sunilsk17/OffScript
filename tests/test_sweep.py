"""Every idea in every language, on the pretend voice."""

from offscript.budget import Budget
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
from offscript.sweep import CARDS, ENDINGS, SIZES, Sweep, number, wrong_digits

FEW = ["hi-IN", "ta-IN", "te-IN"]


def run(tmp_path, bugs, languages, seed=1, **more):
    seen = []
    lab = Lab(FakeSarvam(bugs, seed, often=0.85), voices(), Budget(1e9), tmp_path)
    agent = Sweep(lab, languages[0], "payment", seed, tell=lambda kind, **data: seen.append((kind, data)), **more)
    agent.mix(languages)
    return agent, agent.run(), seen


def states(agent):
    return {(card, language): state for card, language, _, _, state in agent.grid()["cells"]}


def test_explored_and_proof_amounts_never_overlap():
    for ending in ENDINGS:
        for size in SIZES:
            made = [number(ending, size, n) for n in range(6)]
            assert not set(made[:2]) & set(made[2:])


def test_mistakes_are_told_apart_by_the_places_that_came_out_wrong():
    assert wrong_digits("4170", "4100") == "tens"
    assert wrong_digits("9905", "9950") == "units+tens"
    assert wrong_digits("4170", "417") == "length"


def test_a_clean_voice_fills_the_grid_and_never_calls_a_square_safe(tmp_path):
    agent, why, _ = run(tmp_path, (), FEW)
    assert why == "looked everywhere" and not agent.memory
    assert len(states(agent)) == len(CARDS) * len(FEW)
    assert set(states(agent).values()) == {"passed once"}


def test_a_fault_in_one_language_is_found_explained_and_proven(tmp_path):
    agent, _, seen = run(tmp_path, ("ninety",), FEW)
    assert (agent.memory[0]["says"], agent.memory[0]["held"]) == ("It happens with an amount ending in 90, in Telugu", True)
    assert states(agent)["ends90", "te-IN"] == "failed" and states(agent)["ends90", "ta-IN"].startswith("passed")
    assert any(kind == "grid" for kind, _ in seen)


def test_a_small_limit_goes_to_the_grid_and_not_to_a_proof_it_cannot_pay_for(tmp_path):
    agent, _, _ = run(tmp_path, (), FEW, max_clips=20)
    assert agent.made == 20
    assert "to test" in states(agent).values()
