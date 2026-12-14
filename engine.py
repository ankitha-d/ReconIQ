import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest


def validate(frame, kind):
    key = 'invoice_id' if kind == 'invoice' else 'payment_id'
    required = [key, 'vendor', 'date', 'amount']
    if not set(required).issubset(frame.columns):
        raise ValueError(f'{kind}: required columns {required}')
    d = frame.copy().fillna('')
    for c in [key, 'vendor']:
        d[c] = d[c].astype(str).str.strip()
    d['date'] = pd.to_datetime(d['date'], errors='coerce')
    d['amount'] = pd.to_numeric(d['amount'], errors='coerce')
    if d[key].eq('').any() or d[key].duplicated().any() or d.vendor.eq('').any() or d.date.isna().any() or (~np.isfinite(d.amount)).any() or d.amount.le(0).any():
        raise ValueError(f'{kind}: IDs must be unique and nonempty; vendors, valid dates and positive finite amounts required')
    d['cents'] = (d.amount * 100).round().astype('int64')
    d['vendor_key'] = d.vendor.str.casefold().str.replace(r'\s+', ' ', regex=True)
    return d.reset_index(drop=True)


def reconcile(invoices, payments, days=30):
    i, p = validate(invoices, 'invoice'), validate(payments, 'payment')
    p['reference'] = p.get('reference', pd.Series('', index=p.index)).astype(str).str.strip()
    p['duplicate_candidate'] = p.duplicated(['vendor_key','cents','date'], keep=False)
    p['anomaly'] = False
    if len(p) >= 10:
        features = pd.DataFrame({'amount': np.log1p(p.amount), 'day': (p.date-p.date.min()).dt.days})
        p['anomaly'] = IsolationForest(random_state=42, contamination=0.05).fit_predict(features) == -1
    used = set(); rows = []
    # Explicit references take precedence over heuristic matching.
    for idx, pay in p.assign(has_ref=p.reference.ne('')).sort_values('has_ref', ascending=False, kind='stable').iterrows():
        candidates = i[(i.vendor_key == pay.vendor_key) & (i.cents == pay.cents) & (~i.index.isin(used)) & ((pay.date-i.date).dt.days.between(0,days))]
        if pay.reference:
            candidates = candidates[candidates.invoice_id == pay.reference]
        status = 'Unmatched'; invoice = ''
        if pay.duplicate_candidate:
            status = 'Possible duplicate'
        elif len(candidates) == 1:
            j = candidates.index[0]; used.add(j); invoice = i.loc[j,'invoice_id']; status = 'Matched'
        elif len(candidates) > 1:
            status = 'Ambiguous'
        rows.append(dict(payment_id=pay.payment_id, invoice_id=invoice, vendor=pay.vendor, amount=pay.amount, status=status, anomaly=bool(pay.anomaly)))
    for j, inv in i.iterrows():
        if j not in used:
            rows.append(dict(payment_id='', invoice_id=inv.invoice_id, vendor=inv.vendor, amount=inv.amount, status='Open invoice', anomaly=False))
    return pd.DataFrame(rows, columns=['payment_id','invoice_id','vendor','amount','status','anomaly'])
