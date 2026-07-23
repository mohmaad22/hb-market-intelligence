<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>HB Market Intelligence</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;500;600&family=Space+Grotesk:wght@600;700&display=swap" rel="stylesheet">
<style>
  :root{
    --bg:#0b0e14; --panel:#131822; --border:#232a38; --text:#e7ebf3;
    --muted:#8b93a7; --dim:#565e70; --gold:#d4af37; --green:#37d4a7; --red:#e35d6a;
  }
  *{box-sizing:border-box;}
  body{margin:0;background:var(--bg);color:var(--text);font-family:'Inter',system-ui,sans-serif;}
  .mono{font-family:'IBM Plex Mono',ui-monospace,monospace;}
  .display{font-family:'Space Grotesk',sans-serif;}
  header{position:sticky;top:0;background:#0e1219ee;backdrop-filter:blur(8px);border-bottom:1px solid #1c2230;padding:12px 16px;z-index:10;}
  .row{display:flex;align-items:center;gap:12px;flex-wrap:wrap;max-width:1000px;margin:0 auto;}
  .logo{width:34px;height:34px;border-radius:8px;background:var(--gold);color:var(--bg);display:flex;align-items:center;justify-content:center;font-weight:700;font-size:13px;}
  .brand-sub{font-size:10px;color:var(--dim);}
  input#tickerInput{flex:1;min-width:140px;max-width:260px;background:var(--panel);border:1px solid var(--border);border-radius:8px;padding:9px 12px;color:var(--text);font-family:'IBM Plex Mono',monospace;outline:none;}
  input#tickerInput:focus{border-color:var(--gold);}
  button{cursor:pointer;border:none;border-radius:8px;font-weight:600;}
  #goBtn{background:var(--gold);color:var(--bg);padding:9px 18px;font-size:14px;}
  .watchlist{max-width:1000px;margin:8px auto 0;display:flex;gap:6px;overflow-x:auto;padding-bottom:2px;}
  .wchip{flex-shrink:0;background:var(--panel);color:var(--muted);border:1px solid var(--border);border-radius:6px;padding:5px 10px;font-size:11px;font-family:'IBM Plex Mono',monospace;}
  .wchip.active{background:var(--gold);color:var(--bg);border-color:var(--gold);}
  main{max-width:1000px;margin:0 auto;padding:20px 16px 40px;}
  .card{background:var(--panel);border:1px solid var(--border);border-radius:12px;padding:18px;margin-bottom:18px;}
  .badge{display:inline-flex;align-items:center;gap:4px;border-radius:999px;padding:4px 10px;font-size:11px;border:1px solid;}
  .badge.live{color:var(--green);background:#37d4a71a;border-color:#37d4a74d;}
  .badge.sim{color:#f1c453;background:#f1c4531a;border-color:#f1c4534d;}
  .grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px;}
  @media(max-width:640px){.grid2{grid-template-columns:1fr;}}
  .stat-label{font-size:11px;color:var(--dim);display:block;}
  .stat-val{font-family:'IBM Plex Mono',monospace;font-size:15px;font-weight:600;}
  .statgrid{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin-top:14px;}
  @media(min-width:480px){.statgrid{grid-template-columns:repeat(4,1fr);}}
  h1{font-family:'Space Grotesk',sans-serif;font-size:26px;margin:0;}
  .price{font-family:'IBM Plex Mono',monospace;font-size:30px;font-weight:700;}
  .up{color:var(--green);} .down{color:var(--red);}
  .panel-title{display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;}
  .panel-title h3{font-size:13px;color:#c7cede;margin:0;}
  .news-item{border-bottom:1px solid #1c2230;padding:8px 0;font-size:14px;}
  .news-item:last-child{border-bottom:none;}
  .news-src{font-size:10px;color:var(--dim);}
  #status{text-align:center;color:var(--dim);padding:40px 0;font-size:14px;}
  #errorBox{display:none;background:#e35d6a1a;border:1px solid #e35d6a4d;color:#f4a5ab;border-radius:10px;padding:14px;margin-bottom:16px;font-size:13px;}
  footer{text-align:center;color:var(--dim);font-size:11px;padding:20px 0;}
  a{color:var(--gold);}
</style>
</head>
<body>

<header>
  <div class="row">
    <div class="logo">HB</div>
    <div>
      <div class="display" style="font-size:14px;font-weight:600;">HB Market Intelligence</div>
      <div class="brand-sub">مدعوم ببيانات Finnhub الحية</div>
    </div>
    <div style="flex:1;"></div>
    <input id="tickerInput" class="mono" value="AAPL" placeholder="AAPL, TSLA, NVDA...">
    <button id="goBtn">تحديث</button>
  </div>
  <div class="watchlist" id="watchlist"></div>
</header>

<main>
  <div id="errorBox"></div>
  <div id="status">جاري تحميل البيانات...</div>
  <div id="content" style="display:none;"></div>
</main>

<footer>الأقسام الموسومة "حقيقي" من Finnhub مباشرة. الأقسام الموسومة "تقديري" تعني أن هذه البيانات (RSI/الخيارات/النشاط غير المعتاد) تحتاج اشتراك مدفوع لم يُفعّل بعد. القرار النهائي يبقى للمستخدم.</footer>

<script>
const WATCHLIST = ["AAPL","NVDA","TSLA","META","AMZN","MSFT","GOOGL","AMD"];
const wl = document.getElementById('watchlist');
WATCHLIST.forEach(t=>{
  const b = document.createElement('button');
  b.className='wchip'; b.textContent=t; b.onclick=()=>{document.getElementById('tickerInput').value=t; load(t);};
  wl.appendChild(b);
});

function fmt(n,d=2){ if(n===null||n===undefined) return '—'; return Number(n).toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d}); }
function badge(live){ return live ? '<span class="badge live">● حقيقي</span>' : '<span class="badge sim">○ تقديري</span>'; }

async function load(tk){
  const status=document.getElementById('status'), content=document.getElementById('content'), err=document.getElementById('errorBox');
  err.style.display='none'; content.style.display='none'; status.style.display='block'; status.textContent='جاري تحميل البيانات...';
  document.querySelectorAll('.wchip').forEach(c=>c.classList.toggle('active', c.textContent===tk));
  try{
    const res = await fetch('/api/report/'+encodeURIComponent(tk));
    if(!res.ok){ const j=await res.json().catch(()=>({detail:'خطأ غير معروف'})); throw new Error(j.detail||('خطأ '+res.status)); }
    const d = await res.json();
    render(d);
    status.style.display='none'; content.style.display='block';
  }catch(e){
    status.style.display='none';
    err.style.display='block';
    err.textContent = 'تعذر جلب البيانات: '+e.message;
  }
}

function buildSummary(d){
  const q = d.quote||{}, rec = d.recommendation, target = d.priceTarget, earnings = d.earnings;
  const price = q.c;
  const points = [];
  let leanColor = '#8b93a7', leanLabel = 'محايد';

  if(rec){
    const buy = (rec.buy||0)+(rec.strongBuy||0), sell=(rec.sell||0)+(rec.strongSell||0), hold=rec.hold||0;
    const total = buy+sell+hold;
    if(total>0){
      const buyPct = Math.round(buy/total*100);
      if(buyPct>=60){ leanColor='var(--green)'; leanLabel='إيجابي من المحللين'; }
      else if(buyPct<=35){ leanColor='var(--red)'; leanLabel='سلبي من المحللين'; }
      else { leanColor='#f1c453'; leanLabel='منقسم بين المحللين'; }
      points.push(`${buyPct}% من ${total} محلل يوصون بالشراء حالياً.`);
    }
  } else {
    points.push('لا تتوفر بيانات كافية عن توصيات المحللين لهذا الرمز.');
  }

  if(target && target.targetMean && price){
    const upside = ((target.targetMean - price)/price*100);
    const dir = upside>=0 ? 'أعلى' : 'أقل';
    points.push(`متوسط هدف المحللين (${fmt(target.targetMean)}$) ${dir} من السعر الحالي بنسبة ${fmt(Math.abs(upside),1)}%.`);
  }

  if(earnings && earnings.date){
    const days = Math.round((new Date(earnings.date) - new Date())/86400000);
    if(days>=0 && days<=21){
      points.push(`تبقى ${days} يوم على إعلان الأرباح القادم (${earnings.date}) — توقع تقلب أعلى من المعتاد قرب هذا التاريخ.`);
    }
  }

  if(q.h!=null && q.l!=null && price!=null && q.h>q.l){
    const pos = (price-q.l)/(q.h-q.l)*100;
    if(pos>=80) points.push('السعر الحالي قريب من أعلى نطاق تداول اليوم.');
    else if(pos<=20) points.push('السعر الحالي قريب من أدنى نطاق تداول اليوم.');
  }

  if(points.length===0) points.push('البيانات المتاحة لهذا الرمز غير كافية لإعطاء خلاصة واضحة.');

  return `<div class="card" style="border-color:${leanColor}66;">
    <div class="panel-title">
      <h3>الخلاصة</h3>
      <span class="badge" style="color:${leanColor};background:${leanColor}1a;border-color:${leanColor}4d;">${leanLabel}</span>
    </div>
    <ul style="margin:0;padding-inline-start:18px;font-size:14px;line-height:1.9;color:#c7cede;">
      ${points.map(p=>`<li>${p}</li>`).join('')}
    </ul>
    <div style="margin-top:12px;font-size:11px;color:var(--dim);">
      هذه خلاصة آلية مبنية على بيانات المحللين والسعر الحالي فقط — ليست توصية استثمارية ولا تحليلاً فنياً، والقرار النهائي يبقى لك.
    </div>
  </div>`;
}

function render(d){
  const q = d.quote||{}, p = d.profile||{}, t = d.technicals||{};
  const up = (q.dp||0) >= 0;
  let html = '';

  html += `<div class="card">
    <div class="badge live" style="margin-bottom:10px;">● بيانات حقيقية</div>
    <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px;align-items:flex-start;">
      <div><h1>${d.ticker}</h1><div style="color:var(--muted);font-size:13px;margin-top:4px;">${p.name||'—'}</div></div>
      <div style="text-align:left;">
        <div class="price">$${fmt(q.c)}</div>
        <div class="mono ${up?'up':'down'}" style="font-size:14px;">${up?'▲':'▼'} ${fmt(Math.abs(q.dp||0))}%</div>
      </div>
    </div>
    <div class="statgrid">
      <div><span class="stat-label">أعلى اليوم</span><span class="stat-val">$${fmt(q.h)}</span></div>
      <div><span class="stat-label">أدنى اليوم</span><span class="stat-val">$${fmt(q.l)}</span></div>
      <div><span class="stat-label">إغلاق سابق</span><span class="stat-val">$${fmt(q.pc)}</span></div>
      <div><span class="stat-label">القيمة السوقية</span><span class="stat-val">${p.marketCapitalization?('$'+fmt(p.marketCapitalization/1000,1)+'B'):'—'}</span></div>
    </div>
  </div>`;

  html += buildSummary(d);

  html += `<div class="grid2">`;

  html += `<div class="card"><div class="panel-title"><h3>التحليل الفني</h3>${badge(t.available)}</div>`;
  if(t.available){
    html += `<div class="statgrid">
      <div><span class="stat-label">RSI 14</span><span class="stat-val">${fmt(t.rsi14,1)}</span></div>
      <div><span class="stat-label">EMA 20</span><span class="stat-val">${fmt(t.ema20)}</span></div>
      <div><span class="stat-label">EMA 50</span><span class="stat-val">${fmt(t.ema50)}</span></div>
      <div><span class="stat-label">EMA 200</span><span class="stat-val">${t.ema200?fmt(t.ema200):'—'}</span></div>
      <div><span class="stat-label">الدعم</span><span class="stat-val">${fmt(t.support)}</span></div>
      <div><span class="stat-label">المقاومة</span><span class="stat-val">${fmt(t.resistance)}</span></div>
    </div>`;
  } else {
    html += `<div style="color:var(--muted);font-size:13px;">بيانات الشموع (candles) لهذا الرمز تتطلب اشتراك Finnhub مدفوع — غير متاحة بالخطة المجانية حالياً.</div>`;
  }
  html += `</div>`;

  const rec = d.recommendation;
  html += `<div class="card"><div class="panel-title"><h3>المحللون</h3>${badge(!!rec || !!d.priceTarget)}</div>`;
  if(rec){
    html += `<div style="display:flex;gap:8px;margin-bottom:10px;font-size:12px;" class="mono">
      <span style="color:var(--green);">Buy ${rec.buy+rec.strongBuy}</span>
      <span style="color:#f1c453;">Hold ${rec.hold}</span>
      <span style="color:var(--red);">Sell ${rec.sell+rec.strongSell}</span>
    </div>`;
  } else { html += `<div style="color:var(--muted);font-size:13px;">لا توجد توصيات محللين لهذا الرمز</div>`; }
  if(d.priceTarget){
    html += `<div class="statgrid">
      <div><span class="stat-label">متوسط الهدف</span><span class="stat-val">$${fmt(d.priceTarget.targetMean)}</span></div>
      <div><span class="stat-label">أعلى هدف</span><span class="stat-val">$${fmt(d.priceTarget.targetHigh)}</span></div>
      <div><span class="stat-label">أقل هدف</span><span class="stat-val">$${fmt(d.priceTarget.targetLow)}</span></div>
    </div>`;
  }
  html += `</div>`;

  html += `<div class="card" style="grid-column:1/-1;"><div class="panel-title"><h3>الأرباح</h3>${badge(!!d.earnings)}</div>`;
  if(d.earnings){
    html += `<div class="statgrid">
      <div><span class="stat-label">موعد الأرباح</span><span class="stat-val">${d.earnings.date}</span></div>
      <div><span class="stat-label">EPS المتوقع</span><span class="stat-val">${d.earnings.epsEstimate!=null?('$'+fmt(d.earnings.epsEstimate)):'—'}</span></div>
      <div><span class="stat-label">الربع</span><span class="stat-val">${d.earnings.quarter||'—'}/${d.earnings.year||'—'}</span></div>
      <div><span class="stat-label">الجلسة</span><span class="stat-val">${d.earnings.hour||'—'}</span></div>
    </div>`;
  } else { html += `<div style="color:var(--muted);font-size:13px;">لا يوجد تاريخ أرباح معلن قريب</div>`; }
  html += `</div>`;

  html += `<div class="card" style="grid-column:1/-1;"><div class="panel-title"><h3>الأخبار</h3>${badge(d.news&&d.news.length>0)}</div>`;
  if(d.news && d.news.length){
    d.news.forEach(n=>{
      const dt = n.datetime ? new Date(n.datetime*1000).toLocaleDateString('ar-SA') : '';
      html += `<div class="news-item"><a href="${n.url}" target="_blank">${n.headline}</a><div class="news-src">${n.source||''} · ${dt}</div></div>`;
    });
  } else { html += `<div style="color:var(--muted);font-size:13px;">لا توجد أخبار حديثة</div>`; }
  html += `</div>`;

  html += `</div>`; // grid2
  document.getElementById('content').innerHTML = html;
}

document.getElementById('goBtn').onclick = ()=>load(document.getElementById('tickerInput').value.trim().toUpperCase());
document.getElementById('tickerInput').addEventListener('keydown', e=>{ if(e.key==='Enter') load(e.target.value.trim().toUpperCase()); });

load('AAPL');
</script>
</body>
</html>
