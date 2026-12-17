"""Private, advisory global commerce review. Authorization stays external."""


def evaluate(request):
    from .engine import evaluate as run
    return run(request)


def compare(previous, current):
    from .engine import compare as run
    return run(previous, current)


def replay(request, saved, *, expected_digest=None):
    from .engine import replay as run
    return run(request, saved, expected_digest=expected_digest)
