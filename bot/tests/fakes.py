"""Подделка AsyncAnthropic: настоящий Claude API в тестах не вызывается."""
from types import SimpleNamespace


class FakeMessages:
    def __init__(self, text=None, exc=None, stop="end_turn"):
        self.text, self.exc, self.stop, self.calls = text, exc, stop, []

    async def create(self, **kw):
        self.calls.append(kw)
        if self.exc:
            raise self.exc
        return SimpleNamespace(stop_reason=self.stop, content=[SimpleNamespace(type="text", text=self.text)])


def fake(**kw):
    return SimpleNamespace(messages=FakeMessages(**kw))


ALMOND = '{"is_face": true, "eye_shape": "almond", "confidence": 0.84}'
