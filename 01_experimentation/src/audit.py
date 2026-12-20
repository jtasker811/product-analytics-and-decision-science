"""Check Finora's fixed allocation against its planned customer ID ranges."""
from run_case import BLOCKS, ROOT


def audit(db):
    db.execute('CREATE TEMP TABLE IF NOT EXISTS roster_ranges(stratum, first_id, last_id)')
    db.execute('DELETE FROM roster_ranges')
    start = 1
    for segment, size in enumerate(BLOCKS):
        db.execute('INSERT INTO roster_ranges VALUES (?, ?, ?)',
                   (segment, start, start + 2*size - 1))
        start += 2*size
    rows = db.execute((ROOT / 'sql/assignment_audit.sql').read_text()).fetchall()
    total = db.execute('SELECT COUNT(*) FROM assignment').fetchone()[0]
    if total != start-1 or len(rows) != len(BLOCKS):
        raise ValueError('Roster size mismatch')
    for segment, expected, standard, trial, unique, records in rows:
        if standard != expected or trial != expected or unique != records or unique != 2*expected:
            raise ValueError(f'Check roster and allocation for segment {segment}')
    return rows
