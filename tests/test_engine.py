import pandas as pd
import pytest
from engine import reconcile

def test_demo():
    r=reconcile(pd.read_csv('data/invoices.csv'),pd.read_csv('data/payments.csv'))
    assert (r.status=='Matched').sum()==16
    assert (r.status=='Possible duplicate').sum()==2
    assert (r.status=='Open invoice').sum()==4
    assert (r.status=='Unmatched').sum()==1

def test_invalid():
    with pytest.raises(ValueError):
        reconcile(pd.DataFrame(),pd.DataFrame())

def test_no_double_match():
    i=pd.DataFrame([['I','A','2026-01-01',10]],columns=['invoice_id','vendor','date','amount'])
    p=pd.DataFrame([['P1','A','2026-01-02',10],['P2','A','2026-01-03',10]],columns=['payment_id','vendor','date','amount'])
    assert (reconcile(i,p).status=='Matched').sum()==1
