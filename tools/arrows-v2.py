import pickle,math,json,collections
T={99:(2.7657,86.8503,281.1704),101:(2.7655,86.9298,281.2709),100:(2.7654,86.9458,-1306.0014),102:(2.7654,86.9455,-1306.0546)}
SM=(61045-60553)*4.4
for pg in T:
    K,ox,oy=T[pg]; o=[]; cols=collections.Counter()
    for g in pickle.load(open(f'nd{pg}.pkl','rb')):
        if g['type'] not in('fs','f') or not g.get('fill') or len(g['items'])!=3: continue
        P=[]
        for it in g['items']:
            if it[0]!='l': P=[];break
            for q in(it[1],it[2]):
                w=((q.x-ox)/K*4.4,(q.y-oy)/K*4.4)
                if not any(abs(w[0]-a)+abs(w[1]-b)<.6 for a,b in P): P.append(w)
        if len(P)!=3: continue
        d=math.dist; i=min(range(3),key=lambda i:d(P[(i+1)%3],P[(i+2)%3])); t=P[i]; m=[(P[(i+1)%3][k]+P[(i+2)%3][k])/2 for k in(0,1)]; L=d(t,m)
        if L<6 or L>30: continue
        cy=(t[1]+m[1])/2
        if (cy<SM)!=(pg in(99,101)): continue
        c=tuple(round(x,2) for x in g['fill']); cols[c]+=1
        o.append([round((t[0]+m[0])/2,1),round(cy,1),round((t[0]-m[0])/L,3),round((t[1]-m[1])/L,3),c])
    pickle.dump(o,open(f'out/ar{pg}.pkl','wb')); print(pg,len(o),cols.most_common(6))
