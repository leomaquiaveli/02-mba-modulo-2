"""Executar: OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python analise_vitaliza.py upload saida"""
from pathlib import Path
import sys, json, re, unicodedata, zipfile
import numpy as np
import pandas as pd
import duckdb
from PIL import Image
from scipy.stats import norm
from sklearn.cluster import KMeans
from sklearn.metrics import (silhouette_score, adjusted_rand_score, roc_auc_score, average_precision_score,
                             brier_score_loss, precision_score, recall_score)
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.pipeline import make_pipeline

P=Path(sys.argv[1])
OUT=Path(sys.argv[2])
OUT.mkdir(parents=True,exist_ok=True)
D={}
cut=pd.Timestamp('2026-09-30')
def read(name): return pd.read_csv(P/f'{name}.csv',low_memory=False)
def local(s):
    z=s.str.endswith('Z',na=False)
    t=pd.to_datetime(s.str.replace('T',' ',regex=False).str.rstrip('Z'),format='mixed',errors='coerce')
    return t-pd.to_timedelta(z.astype(int)*3,unit='h')
def ascii_text(x):
    return ''.join(c for c in unicodedata.normalize('NFKD',str(x).lower()) if not unicodedata.combining(c))
def inject_info(f):
    print(f,flush=True)
u=read('usuarios').set_index('user_id')
ids=u.index[~u.email.str.endswith('@vitaliza.com.br',na=False)]
s=read('assinaturas')
s[['start','end']]=s[['inicio','data_fim']].apply(pd.to_datetime)
e=read('eventos_assinatura')
e['day']=local(e.data_hora).dt.normalize()
e=e[e.user_id.isin(ids)].sort_values('day',kind='stable')
e['time']=local(e.data_hora)
e=e.sort_values('time',kind='stable')
opening=e[e.evento.isin(['assinatura_iniciada','renovacao'])]
expiry=e[e.evento.eq('assinatura_expirada')]
state=e[e.evento.isin(['assinatura_iniciada','renovacao','assinatura_expirada'])]
seed=s[s.start.lt('2024-07-01') & (s.end.ge('2024-07-01')|s.end.isna()) & s.user_id.isin(ids)]
seed=seed.assign(day=pd.Timestamp('2024-06-30'),time=pd.Timestamp('2024-06-30'),evento='assinatura_iniciada',plano=seed.plano_atual)
state=pd.concat([seed[state.columns.intersection(seed.columns)],state],ignore_index=True).sort_values('time',kind='stable')
signals=e[e.evento.isin(['assinatura_iniciada','renovacao_automatica_desligada','renovacao_automatica_religada','cancelamento_web'])]
pays=read('pagamentos')
paykey=['user_id','data_hora','valor_fmt','metodo','status','tentativa']
pays['time']=local(pays.data_hora)
pays['valor_fmt']=pays.valor.astype(str).str.replace(r'^R\$\s*','',regex=True).str.replace(',','.').astype(float)
paydup=pays.duplicated(paykey)
pays=pays[~paydup]
social=read('amizades'); social['day']=pd.to_datetime(social.desde)
on=read('onboarding'); on['day']=pd.to_datetime(on.respondido_em)
post=read('feed_posts'); post['day']=local(post.data_hora).dt.normalize()
ticket=read('tickets_suporte'); ticket['day']=local(ticket.aberto_em).dt.normalize()
usage=read('uso_mensal')
exitq=read('pesquisa_saida')
campaign=read('campanha_ago26')
def snap(day,hour=None):
    bound=day+pd.Timedelta(days=1) if hour is None else day+pd.Timedelta(hours=hour)
    a=state[state.time.lt(bound)].drop_duplicates('user_id',keep='last')
    return a[a.evento.ne('assinatura_expirada')].set_index('user_id')
def exits(active,start,end):
    return active.index.isin(expiry.loc[expiry.day.gt(start)&expiry.day.le(end),'user_id']).astype(int)
monthly=[]
for start in pd.date_range('2025-01-01','2026-09-01',freq='MS'):
    end=start+pd.offsets.MonthEnd()
    a=snap(start,hour=0)
    ex=expiry[expiry.day.between(start,end)]
    lost=a.index.isin(ex.user_id)
    monthly.append(dict(mes=str(start.date())[:7],ativos=len(a),perdas=int(lost.sum()),churn=float(lost.mean()),
                        grupos={str(k):{'n':len(v),'perdas':int(v.index.isin(ex.user_id).sum())}
                                for k,v in a.groupby(['plano','canal_cobranca'])}))
D['monthly']=monthly
main=snap(cut)
snapshot=s[s.status_atual.eq('ativa')&s.user_id.isin(ids)].set_index('user_id')
D['audit']={'u':len(u),'test':len(u)-len(ids),'events':len(e),'seed':len(seed),'snap':len(main),'snapshot':len(snapshot),
            'same':len(main.index.intersection(snapshot.index)),'only_log':len(main.index.difference(snapshot.index)),'only_table':len(snapshot.index.difference(main.index)),
            'payments_dups':int(paydup.sum()),'payments_fmt':int(pays.valor.astype(str).str.startswith('R$').sum()),
            'birth_invalid':int((u.data_nascimento.eq('1900-01-01')|u.data_nascimento.gt(str(cut.date()))).sum()),
            'posts_postcut':int(post.day.gt(cut).sum()),'social_postcut':int(social.day.gt(cut).sum()),
            'event_postcut':int(e.day.gt(cut).sum()),'campaign':len(campaign),'usage':len(usage),
            'survey':len(exitq),'survey_distinct':exitq.user_id.nunique(),'onboarding':len(on),'posts':len(post),'tickets':len(ticket),'friends':len(social),
            'subscriptions':len(s),'payments_clean':len(pays),'payments_postcut':int(pays.time.dt.normalize().gt(cut).sum()),
            'event_rows_raw':len(read('eventos_assinatura'))}
exj=expiry[expiry.day.between('2026-06-01',cut)]
D['survey']={'finishes':len(exj),'channels':exj.canal_cobranca.value_counts().to_dict(),
             'responders_linked':int(exj.user_id.isin(exitq.user_id).sum()),
             'linked_distinct':int(exj[exj.user_id.isin(exitq.user_id)].user_id.nunique())}
print('audit',D['audit'],flush=True)
acts=duckdb.read_parquet(str(P/'atividades.parquet')).df()
acts['time']=pd.to_datetime(acts.inicio,format='mixed')-pd.to_timedelta(acts.origem.eq('garmin').astype(int)*3,unit='h')
acts['day']=acts.time.dt.normalize()
acts['kind']=acts.tipo.map(ascii_text).str.strip()
print('tipos',acts.kind.value_counts().to_dict(),flush=True)
acts['kind']=acts.kind.replace({'run':'corrida','walk':'caminhada','ride':'pedal','strength':'forca'})
acts['out']=acts.kind.isin(['corrida','caminhada','pedal'])
acts['watch']=acts.origem.isin(['garmin','apple_health'])
acts['buddy']=acts.treino_com.notna()
acts['app']=acts.origem.eq('app')
acts['one']=1
D['act']={'n':len(acts),'origins':acts.origem.value_counts().to_dict(),'dups':int(acts.atividade_id.duplicated().sum()),
          'raw_oct':int(acts.inicio.ge('2026-10-01').sum()),'clean_oct':int(acts.day.gt(cut).sum()),
          'kind':acts.kind.value_counts().to_dict()}
acts=acts.drop_duplicates('atividade_id')
sepa=acts[acts.user_id.isin(main.index)&acts.day.between('2026-09-01',cut)]
D['september']={'all':len(sepa),'app':int(sepa.app.sum()),'watch':int(sepa.watch.sum()),
                'monthly_file':int(usage.loc[usage.mes.eq('2026-09')&usage.user_id.isin(main.index),'atividades'].sum()),
                'four_plus_all':int(sepa.groupby('user_id').size().ge(5).sum()),
                'four_plus_app':int(sepa[sepa.app].groupby('user_id').size().ge(5).sum())}
lex={
 'consistencia':r'consisten|rotina|disciplina|habito|regularidade|motiv',
 'performance':r'pace|maratona|meia maratona|prova|performance|desempenho|\b(?:5|10|21|42)\s?km',
 'bem_estar':r'saude|bem.estar|emagrec|perder peso|qualidade de vida|condicionamento',
 'friccao':r'erro|falh|trav|sincron|cobranca|bugs?|nao carrega|nao funciona',
}
for table,col in [(on,'objetivo_texto'),(post,'texto'),(ticket,'texto_cliente')]:
    txt=table[col].fillna('').map(ascii_text)
    for k,pat in lex.items(): table[k]=txt.str.contains(pat,regex=True).astype(int)
def windows(a,day):
    start=day-pd.Timedelta(days=55)
    recent=day-pd.Timedelta(days=27)
    w=acts[acts.day.between(start,day)&acts.user_id.isin(a.index)]
    ag=w.groupby('user_id').agg(tr=('one','sum'),dur=('duracao_min','sum'),out=('out','sum'),
                                watch=('watch','sum'),buddy=('buddy','sum'),last=('day','max'),days=('day','nunique'))
    result=a[['plano','canal_cobranca']].copy()
    result=result.join(ag)
    result['recency']=(day-result.pop('last')).dt.days.fillna(56)
    result['recent']=w.loc[w.day.ge(recent)].groupby('user_id').size()
    result['previous']=w.loc[w.day.lt(recent)].groupby('user_id').size()
    for col in ['tr','dur','out','watch','buddy','days','recent','previous']:
        result[col]=result[col].fillna(0)
    result['drop']=np.log1p(result.recent)-np.log1p(result.previous)
    result['outside']=result.out/result.tr.replace(0,1)
    result['companions']=result.buddy/result.tr.replace(0,1)
    result['watch_pct']=result.watch/result.tr.replace(0,1)
    result['pace']=result.dur/result.tr.replace(0,1)
    result['annual']=result.plano.eq('anual').astype(int)
    result['store']=result.canal_cobranca.isin(['app_store','google_play']).astype(int)
    result['fee']=result.canal_cobranca.map(dict(app_store=.15,google_play=.15,web_cartao=.035,web_pix=.0099))
    result['margin']=np.where(result.annual.eq(1),299.90/12,39.90)*(1-result.fee)-4.20
    result['tenure']=(day-opening.loc[opening.day.le(day)&opening.evento.eq('assinatura_iniciada')].groupby('user_id').day.max()).dt.days
    result['tenure']=result.tenure.fillna((day-seed.groupby('user_id').start.min()).dt.days).fillna(-1)
    result['declared_watch']=u.relogio_conectado.reindex(result.index).ne('nenhum').astype(int)
    result['acquisition']=u.canal_aquisicao.reindex(result.index)
    auto=signals[signals.day.le(day)].drop_duplicates('user_id',keep='last').set_index('user_id')
    result['off']=auto.evento.reindex(result.index).isin(['renovacao_automatica_desligada','cancelamento_web']).astype(int)
    result['declines']=pays.loc[pays.time.dt.normalize().between(recent,day)&pays.status.eq('recusado')].groupby('user_id').size().reindex(result.index,fill_value=0)
    result['follows']=social[social.day.le(day)].groupby('seguidor_id').size().reindex(result.index,fill_value=0)
    for table,prefix in [(on,'on'),(post,'post'),(ticket,'ticket')]:
        m=table.day.le(day) if prefix=='on' else table.day.between(start,day)
        group=table[m].groupby('user_id')
        result[prefix+'_count']=group.size().reindex(result.index,fill_value=0)
        for k in lex:
            result[prefix+'_'+k]=group[k].max().reindex(result.index,fill_value=0)
    return result

frames={}
for d in ['2026-02-28','2026-04-30','2026-07-31','2026-09-30']:
    day=pd.Timestamp(d); a=snap(day); f=windows(a,day)
    if day!=cut:
        f['y']=exits(a,day,day+pd.Timedelta(days=60))
    frames[d]=f
    inject_info(f'{d}: n={len(f)}')
sept=frames['2026-09-30']
D['active']={'plan':sept.plano.value_counts().to_dict(),'channel':sept.canal_cobranca.value_counts().to_dict(),
             'off':int(sept.off.sum()),'watch':int(sept.declared_watch.sum()),'margin_avg':sept.margin.mean(),
             'matched_off_snapshot':int(snapshot.renovacao_automatica.eq('nao').sum())}
D['eda']={k:sept[k].quantile([.05,.25,.5,.75,.95,.99]).round(3).to_list() for k in ['tr','recency','days','outside','tenure','recent','previous','watch']}
D['eda_off']={k:{str(gr):{'n':len(x),'off':float(x.off.mean())} for gr,x in sept.groupby(col,observed=True)}
              for k,col in [('plan','plano'),('channel','canal_cobranca'),('watch','declared_watch')]}
D['eda_off']['treinos56']={str(k):{'n':len(g),'off':float(g.off.mean())}
 for k,g in sept.groupby(pd.cut(sept.tr,[-1,0,4,12,24,np.inf]),observed=True)}
def cluster_data(f):
    x=f[['tr','recency','outside','pace']].copy()
    for c in ['tr','pace']: x[c]=np.log1p(x[c])
    return x
cx=cluster_data(sept)
cap=cx.quantile(.99)
cx=cx.clip(upper=cap,axis=1)
scaler=StandardScaler().fit(cx)
X=scaler.transform(cx)
scores=[]
models={}
rng=np.random.default_rng(42)
idx=rng.choice(len(X),3500,replace=False)
for k in range(2,9):
    m=KMeans(k,n_init=20,random_state=42).fit(X)
    samples=[KMeans(k,n_init=10,random_state=i).fit(X[rng.choice(len(X),int(.8*len(X)),replace=False)]).predict(X)
             for i in [7,19,81]]
    scores.append({'k':k,'inertia':m.inertia_,'silhouette':silhouette_score(X[idx],m.labels_[idx]),
                   'ari':float(np.mean([adjusted_rand_score(m.labels_,j) for j in samples])),
                   'min_pct':float(pd.Series(m.labels_).value_counts(normalize=True).min())})
    models[k]=m
kc=4
km=models[kc]
profile=pd.DataFrame(km.cluster_centers_,columns=cx.columns)
D['clustering']={'scores':scores,'selected':kc,'center_z':profile.to_dict(orient='records')}
sept['cluster']=km.labels_
jul=frames['2026-07-31']
jul['cluster_projection']=km.predict(scaler.transform(cluster_data(jul).clip(upper=cap,axis=1)))
# To describe observed historical churn, fit an independent July segmentation on July alone.
js=cluster_data(jul); jx=StandardScaler().fit_transform(js.clip(upper=js.quantile(.99),axis=1))
jm=KMeans(kc,n_init=20,random_state=42).fit(jx)
from scipy.optimize import linear_sum_assignment
cost=np.array([[np.linalg.norm(l-r) for r in profile.to_numpy()] for l in jm.cluster_centers_])
ji,si=linear_sum_assignment(cost); match=dict(zip(ji,si))
jul['cluster_blind']=[match[i] for i in jm.labels_]
D['july_cluster_stability']=adjusted_rand_score(jul.cluster_blind,jul.cluster_projection)

basic=['tr','dur','days','recency','recent','previous','drop','outside','companions','watch_pct','annual','store','tenure','off','declines','follows']
texts=[k for k in sept.columns if k.startswith(('on_','post_','ticket_'))]
def measures(y,p):
    return {'auc':roc_auc_score(y,p),'ap':average_precision_score(y,p),'brier':brier_score_loss(y,p)}
def base_model():
    return make_pipeline(StandardScaler(),LogisticRegression(max_iter=500,random_state=42))
def candidates():
    return {'logistica':base_model(),
            'arvore':DecisionTreeClassifier(max_depth=5,min_samples_leaf=150,random_state=42),
            'bagging':RandomForestClassifier(n_estimators=120,min_samples_leaf=40,max_features=.8,n_jobs=3,random_state=42),
            'boosting':HistGradientBoostingClassifier(max_iter=110,max_leaf_nodes=15,min_samples_leaf=80,l2_regularization=3,random_state=42)}
tr=frames['2026-02-28']; va=frames['2026-04-30']
mod=candidates()
pred={}
D['models']={}
for name,m in mod.items():
    m.fit(tr[basic],tr.y)
    p=m.predict_proba(va[basic])[:,1]
    q=m.predict_proba(jul[basic])[:,1]
    pred[name]=(p,q)
    D['models'][name]={'validation':measures(va.y,p),'test':measures(jul.y,q)}
winner=min(mod,key=lambda n: D['models'][n]['validation']['brier'])
vpred,jpred=pred[winner]
D['winner']=winner
D['time']={k:{'n':len(x),'losses':int(x.y.sum()) if 'y' in x else None} for k,x in frames.items()}
cands=[]
for t in np.arange(.05,.55,.01):
    h=vpred>=t
    if h.sum():
        pp=precision_score(va.y,h); rr=recall_score(va.y,h)
        cands.append((2*pp*rr/(pp+rr) if pp+rr else 0,float(t),int(h.sum()),pp,rr))
_,threshold,*_=max(cands)
D['threshold']=threshold
def eval_thr(y,p):
    h=p>=threshold
    yy=np.array(y).astype(bool)
    return {'n':int(h.sum()),'precision':precision_score(y,h,zero_division=0),'recall':recall_score(y,h,zero_division=0),
            'tp':int((h&yy).sum()),'fp':int((h&~yy).sum()),'fn':int((~h&yy).sum()),'tn':int((~h&~yy).sum())}
D['threshold_metrics']={'validation':eval_thr(va.y,vpred),'test':eval_thr(jul.y,jpred)}
bins=pd.qcut(jpred,5,duplicates='drop')
D['calibration']=[{'n':len(g),'pred':g.p.mean(),'obs':g.y.mean()} for _,g in pd.DataFrame({'p':jpred,'y':jul.y.to_numpy(),'bin':bins}).groupby('bin',observed=True)]
z=base_model().fit(tr[basic+texts],tr.y)
D['text_gain']={'base':D['models']['logistica']['test'],'text':measures(jul.y,z.predict_proba(jul[basic+texts])[:,1]),
                'coverage':{c:int(sept[c].sum()) for c in texts if c.endswith('_consistencia') or c.endswith('_friccao')}}
sept['risk']=mod[winner].predict_proba(sept[basic])[:,1]
sept['above']=sept.risk.ge(threshold)
short_features=[c for c in basic if c not in ['off','declines']]
no_off=candidates()['boosting'].fit(tr[short_features],tr.y)
D['early_only']=measures(jul.y,no_off.predict_proba(jul[short_features])[:,1])
jmask=(jpred>=threshold)&jul.recent.gt(0)&jul.off.eq(0)
D['pilot_test']={'n':int(jmask.sum()),'loss':int(jul.loc[jmask,'y'].sum()),
    'baseline':float(jul.loc[jmask,'y'].mean()),'recalled':float(jul.loc[jmask,'y'].sum()/jul.y.sum())}
D['candidate_sensitivity']={str(t):int((sept.risk.ge(t)&sept.recent.gt(0)&sept.off.eq(0)).sum())
                            for t in [.12,.18,.24,.30,threshold]}
D['deployment']={'above':int(sept.above.sum()),'expected_loss':float(sept.risk.sum()),
                 'high_no_28d':int((sept.above&sept.recent.eq(0)).sum())}
D['profiles']=[]
for k,g in sept.groupby('cluster'):
    j=jul[jul.cluster_blind.eq(k)]
    D['profiles'].append({'id':int(k),'n':len(g),'tr':g.tr.mean(),'recency':g.recency.mean(),'out':g.outside.mean(),
                         'avg_dur':g.pace.mean(),'watch':g.declared_watch.mean(),'watch_training':g.watch_pct.mean(),
                         'annual':g.annual.mean(),'store':g.store.mean(),'tenure':g.tenure.median(),
                         'acquisition':g.acquisition.mode().iat[0], 'acq_share':g.acquisition.value_counts(normalize=True).iat[0],
                         'goal_performance':g.on_performance.mean(),'goal_consistency':g.on_consistencia.mean(),
                         'goal_wellbeing':g.on_bem_estar.mean(),'on_coverage':g.on_count.gt(0).mean(),
                         'off':g.off.mean(),'risk':g.risk.mean(),'at_risk_margin':float((g.risk*g.margin*2).sum()),
                         'margin':g.margin.mean(),'july_n':len(j),'july_y':j.y.mean(),'above':int(g.above.sum()),
                         'eligible':int((g.above&g.recent.gt(0)&g.off.eq(0)).sum()),'monthly_equiv':g.margin.sum()})

# ITT da campanha. Exposição planejada às 10h para tratamento e controle.
a=snap(pd.Timestamp('2026-08-10'),hour=10)
c=campaign.set_index('user_id').join(a[['plano','canal_cobranca']],how='left')
g=windows(a,pd.Timestamp('2026-08-09'))
c=c.join(g[['recent','previous','off','margin']])
y=expiry[expiry.time.between('2026-08-10 10:00','2026-09-29 10:00',inclusive='right')]
c['loss']=c.index.isin(y.user_id).astype(int)
c['quiet']=c.recent.eq(0)
c['scope']=np.select([c.recent.eq(0),c.recent.lt(c.previous*.75)],['sem_treino','queda'],default='demais')
def cmp(df):
    out={}
    control=df[df.grupo.eq('controle')]
    for arm,ar in df.groupby('grupo'):
        p1=ar.loss.mean(); p0=control.loss.mean()
        diff=p0-p1
        b=1.96*np.sqrt(p1*(1-p1)/max(len(ar),1)+p0*(1-p0)/max(len(control),1))
        out[arm]={'n':len(ar),'loss':int(ar.loss.sum()),'rate':p1,'uplift':diff,'lo':diff-b,'hi':diff+b,'lo_adj':diff-b*2.394/1.96,'hi_adj':diff+b*2.394/1.96,
                  'click':int(ar.clicou.astype(str).str.lower().isin(['1','true','sim']).sum()),
                  'monthly':float(ar.plano.eq('mensal').mean()),
                  'margin':float(ar.margin.mean())}
    return out
D['campaign']={'all':cmp(c),'scopes':{k:cmp(x) for k,x in c.groupby('scope')},
               'missing_active':int(c.plano.isna().sum()),'plans':{k:cmp(x) for k,x in c.groupby('plano')},
               'sites':{k:cmp(x) for k,x in c.groupby(c.canal_cobranca.str.startswith('web',na=False))}}
from scipy.stats import chisquare
short=expiry[expiry.time.between('2026-08-10 10:00','2026-09-09 10:00',inclusive='right')]
D['campaign']['30d']=cmp(c.assign(loss=c.index.isin(short.user_id).astype(int)))
D['campaign']['srm_p']=chisquare(c.grupo.value_counts().to_numpy()).pvalue

# Teste de ablação exploratório por conta, no único snapshot de imagem com desfecho maduro.
def heat(z):
    rows=[]
    with zipfile.ZipFile(z) as f:
        for name in f.namelist():
            if not re.fullmatch(r'u_[0-9a-f]+\.png',Path(name).name): continue
            with Image.open(f.open(name)) as im:
                arr=np.array(im.convert('RGB'))
            r,g,b=np.moveaxis(arr,-1,0).astype('int16')
            hot=(r>=225)&(g<=205)&(b<=155)&((r-g)>=27)
            red=hot&(g<=145)
            rows.append((Path(name).stem,hot.mean(),red.mean()))
    return pd.DataFrame(rows,columns=['user_id','hot','red']).set_index('user_id')
heatres={}
for d,ff in [('2026-07-31',jul),('2026-09-30',sept)]:
    h=heat(P/f'heatmaps_{d}.zip')
    heatres[d]={'n':len(h),'linked':len(h.index.intersection(ff.index)),'duplicates':int(h.index.duplicated().sum()),
                'median_hot':h.hot.median(),'median_red':h.red.median()}
    if d=='2026-07-31':
        zf=ff.join(h[~h.index.duplicated()])
        zf['image_available']=zf.hot.notna().astype(int)
        zf[['hot','red']]=zf[['hot','red']].fillna(0)
        f1,f2=train_test_split(zf,test_size=.40,random_state=42,stratify=zf.y)
        for tag,features in [('base',basic),('with_image',basic+['image_available','hot','red'])]:
            m=base_model().fit(f1[features],f1.y)
            heatres['model_'+tag]=measures(f2.y,m.predict_proba(f2[features])[:,1])
        heatres['same_date_train_test']=[len(f1),len(f2)]
D['heat']=heatres

# Três casos da base real, sem divulgar identificador, texto livre ou dados pessoais.
joined=s[['user_id']].assign(line=np.arange(2,len(s)+2)).groupby('user_id').line.max()
cases=[]
for g in [sept[sept.above&sept.recent.gt(0)&sept.off.eq(0)],sept[sept.above&sept.recent.eq(0)],sept[~sept.above&sept.recent.gt(0)]]:
    i=(g.risk-(threshold+.03)).abs().sort_values().index[0] if len(g) else None
    if i:
        x=g.loc[i]
        cases.append({'line':int(joined.loc[i]),'cluster':int(x.cluster),'score':x.risk,'off':int(x.off),
                      'recent':int(x.recent),'above':bool(x.above),'plan':x.plano})
D['cases']=cases
D['candidates_pilot']={}
for k,g in sept.groupby('cluster'):
    eligible=g[g.above&g.recent.gt(0)&g.off.eq(0)]
    D['candidates_pilot'][str(k)]={'n':len(eligible),'margin':eligible.margin.mean() if len(eligible) else None,
                                   'down':int((eligible.recent.lt(eligible.previous*.75)).sum())}
gymfiles=list(P.glob('gym_churn*.csv'))
if gymfiles:
    gym=pd.read_csv(gymfiles[0])
    D['gym']={'n':len(gym),'churn':float(gym.Churn.mean()),
              'contract':{'n':int(((gym.Lifetime<=1)&gym.Contract_period.eq(1)).sum()),
                          'churn':float(gym.loc[(gym.Lifetime<=1)&gym.Contract_period.eq(1),'Churn'].mean())}}
def jsonable(o):
    if isinstance(o,np.generic):return o.item()
    raise TypeError(type(o).__name__)
(OUT/'resultados.json').write_text(json.dumps(D,default=jsonable,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
pd.DataFrame(monthly).drop(columns='grupos').to_csv(OUT/'churn_mensal.csv',index=False)
inject_info('Concluído')
