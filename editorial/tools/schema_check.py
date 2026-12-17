"""Validate the JSON Schema keywords used by this project's schema, without dependencies.

This is deliberately not a general JSON Schema implementation. New schema keywords
must be implemented here (and tested), or use a full validator when expanding it.
"""
import json
import re

SUPPORTED={'$schema','title','$defs','$ref','type','enum','anyOf','properties','required','additionalProperties','items','minItems','maxItems','uniqueItems','minLength','pattern'}

def validate_schema_keywords(schema):
    errors=[]
    def walk(node):
        errors.extend(f'Unsupported schema keyword: {k}' for k in node if k not in SUPPORTED)
        for key in ('properties','$defs'):
            for value in node.get(key,{}).values(): walk(value)
        for branch in node.get('anyOf',[]): walk(branch)
        if 'items' in node: walk(node['items'])
    walk(schema)
    return errors

def check(value, schema, root=None, path='$'):
    root=root or schema
    if '$ref' in schema:
        target=root
        for part in schema['$ref'].removeprefix('#/').split('/'): target=target[part]
        return check(value,target,root,path)
    if 'anyOf' in schema and not any(not check(value,s,root,path) for s in schema['anyOf']):
        return [f'{path}: does not match allowed types']
    types={'object':dict,'array':list,'string':str,'integer':int,'number':(int,float),'null':type(None),'boolean':bool}
    if 'type' in schema:
        kind=schema['type']
        if not isinstance(value,types[kind]) or (kind in ('integer','number') and isinstance(value,bool)):
            return [f'{path}: expected {kind}']
    errors=[]
    if 'enum' in schema and value not in schema['enum']: errors.append(f'{path}: unsupported value {value!r}')
    if isinstance(value,dict):
        for key in schema.get('required',[]):
            if key not in value: errors.append(f'{path}: missing {key}')
        props=schema.get('properties',{})
        for key,item in value.items():
            if key in props: errors+=check(item,props[key],root,f'{path}.{key}')
            elif schema.get('additionalProperties') is False: errors.append(f'{path}: unexpected {key}')
    if isinstance(value,list):
        if len(value)<schema.get('minItems',0) or len(value)>schema.get('maxItems',float('inf')): errors.append(f'{path}: invalid item count')
        if schema.get('uniqueItems') and len({json.dumps(v,sort_keys=True) for v in value})!=len(value): errors.append(f'{path}: duplicate items')
        for i,item in enumerate(value): errors+=check(item,schema.get('items',{}),root,f'{path}[{i}]')
    if isinstance(value,str):
        if len(value)<schema.get('minLength',0): errors.append(f'{path}: empty string')
        if 'pattern' in schema and re.search(schema['pattern'],value) is None: errors.append(f'{path}: invalid format')
    return errors
