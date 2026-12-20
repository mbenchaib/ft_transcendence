from dataclasses import dataclass
from functools import reduce
from operator import and_, or_
from typing import Callable

from django.db.models import Q

from apps.company.permissions import permission_codes


# global search sections, filled by each app in AppConfig.ready() with register()


@dataclass(frozen=True)
class Section:
    name: str
    permission: str
    search: Callable
    describe: Callable


_sections: dict[str, Section] = {}


def register(name, permission, search, describe):
    _sections[name] = Section(name, permission, search, describe)


# every word of `query` must be in at least one of `fields`, like `?search=` on list endpoints
def match_all_terms(queryset, fields, query):
    terms = query.split()
    per_term = [reduce(or_, (Q(**{f'{field}__icontains': term}) for field in fields)) for term in terms]
    return queryset.filter(reduce(and_, per_term)).distinct()


def search_all(user, query, limit):
    codes = permission_codes(user) or set()
    results = {}
    for section in _sections.values():
        if section.permission not in codes:
            continue
        found = list(section.search(query)[:limit + 1])
        results[section.name] = {
            'results': [section.describe(obj) for obj in found[:limit]],
            'has_more': len(found) > limit,
        }
    return results
