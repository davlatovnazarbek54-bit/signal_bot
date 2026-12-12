import json,os,time,urllib.parse as up,urllib.request as ur
OK=["BTCUSDT","ETHUSDT","SOLUSDT"]
S=OK+["BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","AVAXUSDT","LINKUSDT","DOTUSDT","LTCUSDT","TRXUSDT","NEARUSDT"]
TK=os.getenv("TG_TOKEN","").strip();CH=os.getenv("TG_CHAT_ID","").strip()
MAN=os.getenv("GITHUB_EVENT_NAME")=="workflow_dispatch"
def get(s):
    err=None
    for b in("https://data-api.binance.vision","https://api.binance.com"):
        try:return json.load(ur.urlopen(f"{b}/api/v3/klines?symbol={s}&interval=4h&limit=300",timeout=20))
        except Exception as e:err=e
    raise err
def ema(v,n):
    k=2/(n+1);o=[v[0]]
    for x in v[1:]:o.append(x*k+o[-1]*(1-k))
    return o
def check(k):
    k=k[:-1]
    h=[float(x[2])for x in k];l=[float(x[3])for x in k];c=[float(x[4])for x in k]
    t=[max(h[i]-l[i],abs(h[i]-c[i-1]),abs(l[i]-c[i-1]))for i in range(1,len(c))]
    a=ema(t,14)[-1];u=ema(c,200)[-1];p=c[-1]
    hh=max(h[-21:-1]);ll=min(l[-21:-1]);age=(time.time()*1000-k[-1][6])/36e5
    s=None
    if p>hh and p>u:s=1
    elif p<ll and p<u:s=-1
    return s,p,a,age,k[-1][6]
def tg(t,html=False):
    print(t)
    if TK and CH:
        q={"chat_id":CH,"text":t}
        if html:q["parse_mode"]="HTML"
        d=up.urlencode(q).encode()
        ur.urlopen(f"https://api.telegram.org/bot{TK}/sendMessage",data=d,timeout=20)
def fmt(p):
    return f"{p:.2f}" if p>=1 else f"{p:.5f}"
def card(n,sym,p,sl,tp,ct):
    e="\U0001F7E2" if n=="BUY" else "\U0001F534"
    how=("Sotib olish (LONG). Stop-loss'ga tushsa chiqing." if n=="BUY" else "Sotish (SHORT, faqat futures'da). Spot'da bu signalni o'tkazib yuboring.")
    wr="" if sym in OK else "\U0001F9EA Bu koinda strategiya hali sinalmagan, ehtiyot bo'ling\n"
    tm=time.strftime("%Y-%m-%d %H:%M",time.gmtime(ct/1000+18000))
    return (f"{e} <b>{n} \u00b7 {sym}</b>\n"
        "\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\n"
        f"\u23f1 Vaqt oralig'i: <b>4h</b>\n"
        f"\U0001F4CD Kirish: <b>{fmt(p)}</b>\n"
        f"\U0001F6D1 Stop-loss: <b>{fmt(sl)}</b> ({(sl-p)/p*100:+.1f}%)\n"
        f"\U0001F3AF Take-profit: <b>{fmt(tp)}</b> ({(tp-p)/p*100:+.1f}%)\n"
        f"\u2696\ufe0f Risk : Foyda = <b>1 : 3</b>\n"
        f"\U0001F449 {how}\n"
        f"{wr}"
        f"\U0001F4B0 Bitta savdoda kapitalning 1% dan ko'p xavf qilmang\n"
        f"\U0001F4CA Strategiya: 20 shamlik Breakout + EMA200\n"
        f"\U0001F552 Sham yopildi: {tm} (Toshkent)\n"
        "\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\n"
        "\u26a0\ufe0f Moliyaviy maslahat emas. Foyda kafolatlanmaydi.")
def main():
    st=[]
    for s in S:
        try:x,p,a,age,ct=check(get(s))
        except Exception as e:st.append(f"{s}: xato {e}");continue
        st.append(f"{s}: signal yoq" if not x else f"{s}: signal")
        if x and age<4.5:
            n="BUY" if x>0 else "SELL"
            tg(card(n,s,p,p-x*2*a,p+x*6*a,ct),True)
    print("\n".join(st))
    if MAN:tg("Bot ishlayapti.\n"+"\n".join(st))
main()
