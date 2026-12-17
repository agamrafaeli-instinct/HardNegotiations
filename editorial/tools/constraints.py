"""A few machine-checkable canon constraints; prose still needs editorial review."""
from datetime import date
import json


def overlaps(a,b):
    return (a['effective_from'] or '0001-01-01') <= (b['effective_to'] or '9999-12-31') and (b['effective_from'] or '0001-01-01') <= (a['effective_to'] or '9999-12-31')


def matches(value, pattern):
    """Correction object patterns match a subset, so added detail cannot bypass them."""
    if isinstance(pattern,dict):
        return isinstance(value,dict) and all(k in value and matches(value[k],v) for k,v in pattern.items())
    return type(value)==type(pattern) and value==pattern or (type(value) in (int,float) and type(pattern) in (int,float) and value==pattern)


def validate(con):
    errors=[]
    rows=[{**dict(r),'value':json.loads(r['value'])} for r in con.execute('SELECT * FROM active_decisions')]
    for r in rows:
        value=r['value']; attr=r['attribute']; tag=r['id']
        if attr=='age_at_retreat' and (type(value)!=int or not 0<=value<=120): errors.append(f'{tag}: age_at_retreat must be an integer age')
        if attr=='protagonist' and type(value)!=bool: errors.append(f'{tag}: protagonist must be boolean')
        if attr=='birth_date':
            try:
                if not isinstance(value,str) or date.fromisoformat(value).isoformat()!=value: raise ValueError()
            except (ValueError,TypeError): errors.append(f'{tag}: birth_date must be an ISO date')
        if attr=='age_range_at_retreat' and (not isinstance(value,dict) or set(value)!={'min','max'} or any(type(x)!=int for x in value.values()) or value.get('min',0)>value.get('max',0)): errors.append(f'{tag}: invalid age range')
        if attr=='female_protagonist_fraction_minimum' and (type(value) not in (int,float) or not 0<=value<=1): errors.append(f'{tag}: fraction must be between 0 and 1')
        if attr=='career_sectors' and (not isinstance(value,list) or not all(isinstance(s,str) for s in value)): errors.append(f'{tag}: career_sectors must be a list of strings')
    if errors: return errors
    ranges=[r for r in rows if r['subject']=='husbands' and r['attribute']=='age_range_at_retreat']
    sectors=[r for r in rows if r['subject']=='husbands' and r['attribute']=='career_sectors']
    for r in rows:
        if not r['subject'].startswith('M0'): continue
        for limit in ranges:
            if r['attribute']=='age_at_retreat' and overlaps(r,limit) and not limit['value']['min']<=r['value']<=limit['value']['max']:
                errors.append(f'{r["id"]}: age contradicts {limit["id"]}')
        for limit in sectors:
            if r['attribute']=='career_sector' and overlaps(r,limit) and r['value'] not in limit['value']:
                errors.append(f'{r["id"]}: career sector contradicts {limit["id"]}')
    # Test every point where the committed protagonist set or quota can change.
    flags=[r for r in rows if r['attribute']=='protagonist' and r['subject'][:1] in ('M','F')]
    quotas=[r for r in rows if r['subject']=='book' and r['attribute']=='female_protagonist_fraction_minimum']
    points={'0001-01-01'}
    for r in flags+quotas:
        if r['effective_from']: points.add(r['effective_from'])
        if r['effective_to'] and r['effective_to']<'9999-12-31': points.add(date.fromordinal(date.fromisoformat(r['effective_to']).toordinal()+1).isoformat())
    for point in sorted(points):
        at=lambda r: (r['effective_from'] or '0001-01-01')<=point<=(r['effective_to'] or '9999-12-31')
        present={r['subject']:r['value'] for r in flags if at(r)}
        # Unknown women could still become protagonists; unknown men need not.
        # Reject only when even this best possible completion cannot meet the quota.
        possible_women=sum(present.get(f'F{i:02}',True) for i in range(1,9))
        known_men=sum(present.get(f'M{i:02}',False) for i in range(1,9))
        possible_total=possible_women+known_men
        for quota in quotas:
            if at(quota) and possible_total and possible_women/possible_total<quota['value']:
                errors.append(f'Protagonist balance contradicts {quota["id"]} at {point}')
    return errors
