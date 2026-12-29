import pulp, json
def t(h,m=0,base=8): return ((h*60+m-base*60)%1440)//10
def solve(n,shift,use_closer=True):
    N=54 if shift=='fri' else 72  # fri: 08:00~17:00
    base=20 if shift=='night' else 8
    T=lambda h,m=0:t(h,m,base)
    meals=[('점심',T(11),T(13,10)),('저녁',T(16,30),T(18,10))] if shift=='day' else [('점심',T(11),T(13,10))] if shift=='fri' else [('야식',T(0,40),T(2,50))]
    close={'day':T(18),'night':T(6),'fri':T(15)}[shift]
    closer=(3 if n==4 else 2) if use_closer else None
    P=range(n); durs=[3,4,5,6]
    m=pulp.LpProblem('s',pulp.LpMaximize)
    blocks=[]  # (p,kind,start,len,var)
    for p in P:
        for mi,(name,a,b) in enumerate(meals):
            opts=[]
            for s in range(a,b+1):
                if n==4 and p==closer and name=='저녁':
                    if s!=a: continue
                    L=6
                else: L=9
                v=pulp.LpVariable(f'm{p}_{mi}_{s}',cat='Binary'); opts.append(v); blocks.append((p,name,s,L,v))
            m+=pulp.lpSum(opts)==1
            if n==4 and p==closer and name=='저녁':
                r=[]
                for s in range(T(18),N-2):
                    v=pulp.LpVariable(f'r{p}_{s}',cat='Binary'); r.append(v); blocks.append((p,'식사 보전',s,3,v))
                m+=pulp.lpSum(r)==1
        for s in range(T(base+1),N):
            for L in durs:
                if s+L<=N: blocks.append((p,'휴게',s,L,pulp.LpVariable(f'b{p}_{s}_{L}',cat='Binary')))
    cover={(p,i):pulp.lpSum(v for q,k,s,L,v in blocks if q==p and s<=i<s+L) for p in P for i in range(N)}
    # 연속 휴식 사이에는 최소 30분 근무
    for p in P:
        for i in range(N):
            m+=pulp.lpSum(v for q,k,s,L,v in blocks if q==p and s<=i<s+L+3)<=1
    for p in P:  # 마감: 30분 전부터 마감 시각까지 라인 상주
        if p==closer:
            for i in range(close-3,close+1): m+=cover[p,i]==0
    mealwin=set()
    for name,a,b in meals:
        mealwin|=set(range(a,b+9))
    single=[]
    for i in range(N):
        off=pulp.lpSum(cover[p,i] for p in P)
        if n==4: m+=off<=2
        elif i in mealwin:
            u=pulp.LpVariable(f'u{i}',cat='Binary'); single.append(u); m+=off<=1+u
        else: m+=off<=1
    tot=[pulp.lpSum(L*v for q,k,s,L,v in blocks if q==p) for p in P]
    hi=pulp.LpVariable('hi'); lo=pulp.LpVariable('lo')
    for x in tot: m+=x<=hi; m+=x>=lo
    nbreak=pulp.lpSum(v for q,k,s,L,v in blocks if k=='휴게')
    m+=100*pulp.lpSum(tot)-2000*pulp.lpSum(single)-60*(hi-lo)-5*nbreak
    m.solve(pulp.PULP_CBC_CMD(msg=0,timeLimit=60,threads=4))
    assert m.status==1,(n,shift,m.status)
    res=[[] for p in P]
    for q,k,s,L,v in blocks:
        if v.value()>0.5: res[q].append([s*10,(s+L)*10,k])
    for r in res: r.sort()
    off=[sum(any(a<=i*10<b for a,b,k in r) for r in res) for i in range(N)]
    print(n,shift,'rest',[sum(b-a for a,b,k in r) for r in res],'min on',n-max(off),'slots@1:',sum(n-o==1 for o in off)*10)
    return res
plans={f'{n}{s}':solve(n,s) for n in (4,3) for s in ('day','night','fri')}
plans.update({f'3{s}x':solve(3,s,False) for s in ('day','night','fri')})  # x: 마감 없음
json.dump(plans,open('plan.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
