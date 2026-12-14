import streamlit as st
import pandas as pd
from pathlib import Path
from engine import reconcile
st.set_page_config(page_title='ReconIQ', page_icon='📊', layout='wide')
st.title('ReconIQ | Financial reconciliation')
st.caption('Review transaction matches, exceptions and statistical anomalies. Demo only — not a financial audit.')
base=Path(__file__).parent/'data'
with st.sidebar:
    st.header('Data sources')
    demo=st.checkbox('Use synthetic demo data',value=True)
    inv=st.file_uploader('Invoices (CSV or XLSX)',type=['csv','xlsx'])
    pay=st.file_uploader('Payments (CSV or XLSX)',type=['csv','xlsx'])
    days=st.slider('Maximum payment delay (days)',0,90,30)
    st.download_button('Invoice template', (base/'invoices.csv').read_bytes(),'invoices.csv')
    st.download_button('Payment template', (base/'payments.csv').read_bytes(),'payments.csv')
def read(f):
    return pd.read_excel(f,dtype=str) if f.name.endswith('.xlsx') else pd.read_csv(f,dtype=str)
try:
    if demo:
        invoices=pd.read_csv(base/'invoices.csv',dtype=str); payments=pd.read_csv(base/'payments.csv',dtype=str)
    elif inv and pay:
        invoices, payments=read(inv),read(pay)
    else:
        st.info('Upload both files or enable demo data.'); st.stop()
    result=reconcile(invoices,payments,days)
except Exception as e:
    st.error(str(e)); st.stop()
matched=result.status.eq('Matched'); exceptions=~matched | result.anomaly
cols=st.columns(4)
cols[0].metric('Payments',len(payments)); cols[1].metric('Matched payments',int(matched.sum())); cols[2].metric('Review items',int(exceptions.sum())); cols[3].metric('Matched amount',f'{result.loc[matched,"amount"].sum():,.2f}')
a,b=st.tabs(['Overview','Exception review'])
with a:
    st.bar_chart(result.status.value_counts()); st.dataframe(result,use_container_width=True)
with b:
    review=result.loc[exceptions].copy(); review['review_status']='Pending'; review['notes']=''
    edited=st.data_editor(review,disabled=list(result.columns),column_config={'review_status':st.column_config.SelectboxColumn(options=['Pending','Investigating','Reviewed'])},hide_index=True,use_container_width=True)
    st.download_button('Export reviewed exceptions',edited.to_csv(index=False),'exceptions.csv')
st.download_button('Export reconciliation',result.to_csv(index=False),'reconciliation.csv')
