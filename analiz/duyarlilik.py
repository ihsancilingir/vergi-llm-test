"""Makale 1 (revize) - Bölüm 4 örneklerinin yeniden hesaplanması ve
Bölüm 6.3 duyarlılık analizi (baskınlık, uzman uyuşmazlığı, ağırlık duyarlılığı).

Çalıştırma:  python analiz/duyarlilik.py
Gereksinim:  numpy (requirements.txt'te mevcut). Tohum sabit: 20261214; 20.000 çekiliş.
Çıktı:       analiz/duyarlilik_sonuc.json (ve ekrana JSON özet)
"""
import numpy as np, itertools, json, pathlib
OUT=pathlib.Path(__file__).resolve().parent/'duyarlilik_sonuc.json'
rng=np.random.default_rng(20261214)
def sm(z):
    z=np.array(z,float); m=np.isfinite(z); e=np.zeros_like(z); e[m]=np.exp(z[m]-z[m].max()); return e/e.sum()
def kendall(a,b):
    n=len(a); ra=np.empty(n); rb=np.empty(n); ra[a]=range(n); rb[b]=range(n); c=d=0
    for i,j in itertools.combinations(range(n),2):
        s=(ra[i]-ra[j])*(rb[i]-rb[j]); c+= s>0; d+= s<0
    return (c-d)/(c+d)
def dom(F):
    n=len(F); return [[bool(i!=j and np.all(F[i]>=F[j]) and np.any(F[i]>F[j])) for j in range(n)] for i in range(n)]
out={}; N=20000
# ---------- Örnek 4.3.4 (Çizelge 4): rubrik türevli değerler
S=np.array([4,2.5,1.5,3,2.0])
C=np.array([[1.5,.5,.5,1.0],[1.5,.25,.5,1.0],[1.5,0,.5,1.0],[-1,.5,.5,.5],[2,0,.5,1.0]])  # H,S,T,L
B=C.sum(1); z=S+B
out['c_classic']=sm(S).round(3).tolist(); out['c_B']=B.tolist(); out['c_z']=z.tolist(); out['c_legal']=sm(z).round(3).tolist()
out['c_dom']=dom(np.column_stack([S,C]))
base=np.argsort(-sm(z)); res=[]
for delta in [0.25,0.5,1.0]:
  for raters in [1,3,5]:
    top=n14=0; taus=[]
    for _ in range(N):
        R=C[None]+delta*rng.integers(-1,2,size=(raters,)+C.shape)
        p=sm(S+np.median(R,0).sum(1)); r=np.argsort(-p)
        top+=r[0]==0; n14+=p[0]>p[3]; taus.append(kendall(base,r))
    res.append(dict(delta=delta,raters=raters,top1_N1=round(top/N,3),N1_gt_N4=round(n14/N,3),tau=round(float(np.mean(taus)),3)))
out['c_mc']=res
# ölçek (kappa) duyarlılığı: B -> kappa*B
out['c_kappa']={str(k):sm(S+k*B).round(3).tolist() for k in [0,0.5,1,2]}
# ---------- Örnek 4.4.3: rubrik türevli H (düzey/5), T, A
s=np.array([.92,.88,.76,.61,.70]);T=np.array([1,0,1,.5,0]);H=np.array([.4,.4,.8,.2,.8]);A=np.array([.5,.25,.75,1,.5])
beta=np.array([1,2,1,.5]);M=np.array([0,0,0,0,-np.inf])
G=np.column_stack([s,T,H,A]); Z=G@beta+M
out['r_z']=Z[:4].round(3).tolist(); out['r_alpha']=sm(Z).round(3).tolist(); out['r_classic']=sm(s).round(3).tolist()
out['r_dom']=dom(G[:4])
cnt={'N1>N2':0,'N3>N2':0,'N4>N2':0,'top_N3':0,'top2_set_N1N3':0}
for _ in range(N):
    b=beta*rng.uniform(0.5,1.5,4); zz=G[:4]@b; o=np.argsort(-zz)
    cnt['N1>N2']+=zz[0]>zz[1]; cnt['N3>N2']+=zz[2]>zz[1]; cnt['N4>N2']+=zz[3]>zz[1]; cnt['top_N3']+=o[0]==2; cnt['top2_set_N1N3']+=set(o[:2])=={0,2}
out['r_mc']={k:round(v/N,3) for k,v in cnt.items()}
# ---------- Örnek 4.5.3
P=np.log([.45,.35,.20]); Tj=np.array([.40,.90,.55]); lam=2
zt=P+lam*Tj; out['m_z']=zt.round(3).tolist(); out['m_tel']=sm(zt).round(3).tolist()
out['m_masked']=sm(zt+np.array([0,-np.inf,0])).round(3).tolist()
pi=np.array([.95,.80,.45]); v=np.array([[0,.5,.25],[1,0,0],[.25,.5,.5]])
pen=v@pi; out['m_pen']=pen.round(4).tolist()
z1=zt[0]-pen[0]; z3=zt[2]-pen[2]; out['m_zstar']=[round(z1,3),round(z3,3)]; out['m_final']=sm([z1,z3]).round(3).tolist()
out['m_lambda_be']=round(float(((P[0]-P[2])-(pen[0]-pen[2]))/(Tj[2]-Tj[0])),2)
# ---------- Ω
w=np.array([.30,.15,.25,.20,.10]); comp=np.array([.62,.35,1-Tj[0],pen[0],0.0])
out['omega']=round(float(w@comp),4); vals=[]; c=0
for _ in range(N):
    ww=rng.dirichlet(w*20); o=ww@comp; vals.append(o); c+=(0.30<o<=0.60)
out['omega_mc']={'p_yorum':round(c/N,3),'q05':round(float(np.quantile(vals,.05)),3),'q95':round(float(np.quantile(vals,.95)),3)}
# ---------- Örnek 4.6.3
U=np.array([.72,.88,.76]); out['k_const']=sm(U+np.array([0,-np.inf,0])).round(3).tolist()
zc=[.72-.5*.25,.76-.5*0]; out['k_z']=zc; out['k_final']=sm(zc).round(3).tolist()
print(json.dumps(out,ensure_ascii=False,default=float))
json.dump(out,open(OUT,'w',encoding='utf-8'),default=float,indent=1,ensure_ascii=False)
