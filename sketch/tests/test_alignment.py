"""Fractional image scales must not turn a touching goal into an overlap."""
import math
from copy import deepcopy

from contracts import validate_level
from sketch.automatic import repair_level
from sketch.levels import geometry_level


def scaled_level():
    objects = [
        dict(id='goal', type='goal', x=1388, y=557, width=112, height=122),
        dict(id='spawn', type='spawn', x=156, y=584, width=98, height=129),
        dict(id='left', type='platform', x=62, y=732, width=489, height=136),
        dict(id='right', type='platform', x=1101, y=704, width=508, height=165),
        dict(id='middle', type='platform', x=594, y=705, width=464, height=163),
    ]
    return geometry_level(1672, 941, objects, 960, 540, validate=False, standard_sizes=False)


def test_goal_alignment_preserves_contact_after_fractional_scaling():
    level = scaled_level()
    before = deepcopy(level)
    result = repair_level(level)
    assert result['problem'] is None, result['problem']
    validate_level(result['level'])
    assert result['assessment']['status'] == 'reachable'
    assert not result['assessment']['verified_in_game']
    goal = next(o for o in result['level']['objects'] if o['type'] == 'goal')
    support = next(o for o in level['objects'] if o['id'] == 'right')
    assert goal['y'] + goal['height'] <= support['y']
    assert support['y'] - goal['y'] - goal['height'] <= math.ulp(support['y'])
    assert all(goal[k] == before['objects'][0][k] for k in ('x', 'width', 'height'))
    assert level == before and result['original_level'] == before
    assert all(c['kind'] == 'align_to_platform' for c in result['changes'])


def test_real_goal_overlap_is_still_rejected():
    level = scaled_level()
    level['objects'].append(dict(id='blocking', type='platform', x=750, y=350, width=180, height=10))
    result = repair_level(level)
    assert result['level'] is None
    assert result['problem'] == 'Goal must not overlap a solid platform'
