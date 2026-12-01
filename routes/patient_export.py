"""Patient data download: the signed-in patient's own mood history and journal as CSV files (attached to the patient blueprint).

Only the session user's rows are read. Cells that start with a spreadsheet formula character are prefixed with
an apostrophe so a note typed as `=1+1` cannot run when the file is opened in Excel or Sheets.
"""
import csv
import io

from flask import Response, session

from core.decorators import login_required, patient_required
from models import JournalEntry, MoodLog
from routes.patient import patient_bp

_FORMULA_START = ('=', '+', '-', '@', '\t', '\r')


def _safe_cell(value):
    text = '' if value is None else str(value)
    return "'" + text if text.startswith(_FORMULA_START) else text


@patient_bp.route('/export/mood.csv')
@login_required
@patient_required
def export_mood_csv():
    rows = (MoodLog.query.filter_by(user_id=session['user_id'])
            .order_by(MoodLog.created_at.asc(), MoodLog.id.asc()).all())
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(['date_utc', 'mood_1_to_10', 'note'])
    for m in rows:
        writer.writerow([m.created_at.strftime('%Y-%m-%d %H:%M') if m.created_at else '', m.mood_score, _safe_cell(m.notes)])
    return Response(buf.getvalue(), mimetype='text/csv; charset=utf-8',
                    headers={'Content-Disposition': 'attachment; filename="my-mood-history.csv"',
                             'Cache-Control': 'no-store'})


@patient_bp.route('/export/journal.csv')
@login_required
@patient_required
def export_journal_csv():
    rows = (JournalEntry.query.filter_by(user_id=session['user_id'])
            .order_by(JournalEntry.created_at.asc(), JournalEntry.id.asc()).all())
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(['date_utc', 'title', 'entry'])
    for j in rows:
        writer.writerow([j.created_at.strftime('%Y-%m-%d %H:%M') if j.created_at else '', _safe_cell(j.title), _safe_cell(j.content)])
    return Response(buf.getvalue(), mimetype='text/csv; charset=utf-8',
                    headers={'Content-Disposition': 'attachment; filename="my-journal.csv"',
                             'Cache-Control': 'no-store'})
