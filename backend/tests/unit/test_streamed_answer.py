"""The question agent's answer given on as it is written (features/ask.feature): only the answer of its JSON, without
the references of passages, however the JSON comes in pieces."""

import json

import pytest

from qubit_notes.domain.assistant import _answer_so_far, _Streamed

ANSWER = 'A mesh (P1) is made of "elements" [P2, P3].\nEach one 🚀 is small, \\ (see P4).'


@pytest.mark.parametrize("size", [1, 2, 3, 5, 8, 64])
def test_the_answer_is_given_on_without_references_whatever_the_pieces(size):
    written = json.dumps({"answer": ANSWER, "covered": True, "cited": ["P1"]})
    given: list[str] = []
    streamed = _Streamed(given.append)
    for i in range(0, len(written), size):
        streamed(written[i : i + size])
    assert "".join(given) == 'A mesh is made of "elements".\nEach one 🚀 is small, \\ (see P4).'


@pytest.mark.parametrize(
    ("written", "so_far"),
    [
        ('{"cov', None),
        ('{"answer": "', ""),
        ('{"answer": "a\\', "a"),
        ('{"answer": "a\\u00', "a"),
        ('{"answer": "a\\u00e9', "aé"),
        ('{"answer": "a\\ud83d', "a"),
        ('{"answer": "a\\\\', "a\\"),
        ('{"answer": "done", "covered": true', "done"),
    ],
)
def test_the_answer_so_far_stops_short_of_what_is_not_written_whole(written, so_far):
    assert _answer_so_far(written) == so_far
