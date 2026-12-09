import re
from dataclasses import dataclass, field

# {LABEL:key} inserts ctx[key] as an entity, {key} as plain text; a Rendered value keeps its own entities
PLACEHOLDER = re.compile(r'\{(?:([A-Z_]+):)?(\w+)\}')


@dataclass
class Rendered:
    text: str
    spans: list[tuple[int, int, str]] = field(default_factory=list)


def render(template: str, **ctx) -> Rendered:
    parts, spans, pos, last = [], [], 0, 0
    for m in PLACEHOLDER.finditer(template):
        literal = template[last : m.start()]
        label, key = m.groups()
        value = ctx[key]
        parts.append(literal)
        pos += len(literal)
        if isinstance(value, Rendered):
            text = value.text
            spans += [(s + pos, e + pos, lab) for s, e, lab in value.spans]
        else:
            text = str(value)
            if label:
                spans.append((pos, pos + len(text), label))
        parts.append(text)
        pos += len(text)
        last = m.end()
    parts.append(template[last:])
    return Rendered(''.join(parts), spans)
