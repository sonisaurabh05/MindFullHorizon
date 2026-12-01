from core.extensions import db
from models import MoodLog


def _add(app, uid, score, notes=None):
    with app.app_context():
        db.session.add(MoodLog(user_id=uid, mood_score=score, notes=notes))
        db.session.commit()


def test_export_returns_only_own_rows_as_csv(app, patient_client, make_user):
    client, uid = patient_client
    other = make_user("patient")
    _add(app, uid, 7, 'good day')
    _add(app, other, 2, 'not mine')
    resp = client.get('/patient/export/mood.csv')
    assert resp.status_code == 200
    assert resp.mimetype == 'text/csv'
    assert 'attachment' in resp.headers['Content-Disposition']
    body = resp.get_data(as_text=True)
    assert body.splitlines()[0] == 'date_utc,mood_1_to_10,note'
    assert '7' in body and 'good day' in body
    assert 'not mine' not in body


def test_export_neutralises_formula_cells(app, patient_client):
    client, uid = patient_client
    _add(app, uid, 5, '=1+1')
    body = client.get('/patient/export/mood.csv').get_data(as_text=True)
    assert "'=1+1" in body


def test_export_needs_patient_login(client, provider_client):
    assert client.get('/patient/export/mood.csv').status_code in (302, 401, 403)
    assert provider_client[0].get('/patient/export/mood.csv').status_code in (302, 401, 403)


def test_journal_export_only_own_rows(app, patient_client, make_user):
    from models import JournalEntry
    client, uid = patient_client
    other = make_user("patient")
    with app.app_context():
        db.session.add(JournalEntry(user_id=uid, title='Mine', content='my text'))
        db.session.add(JournalEntry(user_id=other, title='Theirs', content='secret'))
        db.session.commit()
    resp = client.get('/patient/export/journal.csv')
    body = resp.get_data(as_text=True)
    assert resp.status_code == 200 and 'attachment' in resp.headers['Content-Disposition']
    assert 'Mine' in body and 'secret' not in body


def test_journal_export_needs_patient_login(client):
    assert client.get('/patient/export/journal.csv').status_code in (302, 401, 403)

