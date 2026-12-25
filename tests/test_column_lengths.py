"""Every value a CHECK constraint allows must fit its column.

SQLite ignores VARCHAR lengths, so an oversized value passes the test suite and then fails on PostgreSQL.
"""
import re

import sqlalchemy as sa


def test_allowed_values_fit_their_columns(app):
    from core.extensions import db

    too_long = []
    for table in db.metadata.tables.values():
        checks = [str(c.sqltext) for c in table.constraints if isinstance(c, sa.CheckConstraint)]
        for column in table.columns:
            limit = getattr(column.type, 'length', None)
            if not limit:
                continue
            pattern = rf"\b{column.name}\b\s+(?:IS NULL OR \w+ )?(?:IN\s*\(([^)]*)\)|=\s*('[^']*'))"
            for sql in checks:
                for match in re.finditer(pattern, sql):
                    for value in re.findall(r"'([^']*)'", match.group(1) or match.group(2)):
                        if len(value) > limit:
                            too_long.append(f'{table.name}.{column.name} String({limit}) cannot hold {value!r}')
    assert not too_long, '\n'.join(sorted(too_long))
