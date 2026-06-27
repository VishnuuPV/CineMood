# Arc Design

## Aftertaste Compatibility

```python
AFTERTASTE_COMPAT = {
    "warm": ["warm", "joyful", "contemplative"],
    "bittersweet": ["contemplative", "bittersweet", "warm"],
    "aching": ["contemplative", "bittersweet", "aching"],
    "joyful": ["joyful", "warm", "contemplative"],
    "contemplative": ["contemplative", "bittersweet", "aching", "warm"],
    "tense": ["resolved", "contemplative", "warm"],
    "resolved": ["warm", "joyful", "contemplative"],
    "unsettled": ["contemplative", "bittersweet"],
}
```

## Planner

`backend/core/sequencer.py` uses beam search, not greedy slot fill.

Scoring:

- Slot target fit: weight 40%, pacing 30%, tone 30%
- Compatible aftertaste transition bonus
- Runtime budget pruning
- Duplicate-film pruning
- Contrast rhythm allows mismatch and flags it

## Arc Targets

Implemented:

- Classic evening
- Escalation
- Contrast rhythm
- Emotional recovery
- Cultural bridge
- Thematic deep dive

Director retrospective and genre journey can be routed through candidate generation plus the same beam surface until stronger director/genre-specific planning prompts are added.

