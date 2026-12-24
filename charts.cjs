// PolyProp editorial charts. node charts.cjs, with sharp installed, after the CSVs are present.
const fs = require('node:fs');
const sharp = require('sharp');
const read = name => {
  const [head,...rows] = fs.readFileSync(name+'.csv','utf8').trim().split(/\r?\n/).map(s=>s.split(','));
  return rows.map(row=>Object.fromEntries(head.map((k,i)=>[k,row[i]])));
};
const leaders=read('leaders').filter(r=>r.category==='OVERALL' && r.cutoff==='100');
const entry=read('entry_cost')[0], [all,flip]=read('favorites');
const delta = x=> +x.sse7 - x.sse1;
const pct = n=>n.toFixed(1)+'%';
const specs=[
 {file:'leaders',slug:'polymarket-leaderboard',kicker:'WEEKLY RANKINGS',title:'Who stayed in the top 100?',
  subtitle:'Polymarket wallets present at every check since June 24, 2026',
  rows:[['By volume','vol_always'],['By profit','pnl_always']].map(([label,k])=>[label,leaders.map(r=>+r[k])]),
  note:'Each list starts with its own 100 wallets. Dropping out can still mean a profit.',
  credit:'Source  /  Polymarket weekly rankings archived by smallyunet • 4 snapshots'},
 {file:'entry_cost',slug:'polymarket-copy-trading-costs',kicker:'SPORTS  /  SIMULATION',title:'What can two cents change?',
  subtitle:'Positive monthly results across 1,842 simulated sports copy portfolios',
  rows:[['Entry at +1¢',+entry.positive_1c/entry.records*100,entry.positive_1c+' of 1,842'],['Entry at +3¢',+entry.positive_3c/entry.records*100,entry.positive_3c+' of 1,842']],
  note:'201 of the 728 positive months turned negative. One more rounded to zero.',
  credit:'Source  /  OrcaLayer Research (CC BY 4.0) • PolyProp reanalysis • 184,590 simulated buys'},
 {file:'favorites',slug:'polymarket-favorite-flips',kicker:'FORECAST ACCURACY',title:'When the favorite changed',
  subtitle:'57 of 818 Polymarket contracts flipped between two price observations',
  rows:[['Share of contracts',100*flip.n/all.n],['Share of net error reduction',100*delta(flip)/delta(all)]],
  note:'The new favorite won 50 of 57. We measured squared error against the outcome.',
  credit:'Source  /  Stephen Laffey’s Polymarket sample • Approx. 7 and 1 days before the last quote'}
];
const ink='#171a17', muted='#515750', orange='#dc4509';
const str=(x,y,s,size,weight=400,color=ink,anchor='start',ls=0)=>'<text x="'+x+'" y="'+y+'" font-size="'+size+'" font-weight="'+weight+'" fill="'+color+'" text-anchor="'+anchor+'" letter-spacing="'+ls+'">'+s+'</text>';
const rect=(x,y,w,h,c,r=0)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'" rx="'+r+'"/>';
const line=(x,y,X,Y,c,n=2)=>'<path d="M'+x+' '+y+' L'+X+' '+Y+'" fill="none" stroke="'+c+'" stroke-width="'+n+'"/>';
async function chart(a,i){
 let svg='<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" font-family="Arial, sans-serif"><title>'+a.title+'</title>';
 svg+=rect(0,0,1600,900,'#f7f8f4')+rect(0,0,1600,12,'#ff591a');
 svg+='<path transform="translate(75 50) scale(1.13)" fill="'+ink+'" d="M11 3h23c6 0 9 5 5 10l-7 9a9 9 0 0 1-8 4H14l8-10h4l3-4H5zM11 16h9L7 34H1z"/>';
 svg+=str(136,86,'PolyProp',40,700,ink,'start',-2)+str(348,84,'RESEARCH    /    0'+(i+1),23,700,muted,'start',2)+str(1520,83,a.kicker,24,700,orange,'end',2);
 svg+=str(75,198,a.title,86,700,ink,'start',-3)+str(79,257,a.subtitle,37,400,muted,'start',-.5);
 svg+=rect(76,318,1448,335,'#e8ebe4',25);
 if(!i){
   const xs=[360,700,1040,1380],ys=n=>386+(100-n)*1.91;
   xs.forEach((x,j)=>{svg+=line(x,360,x,596,'#ced3ca')+str(x,628,['Jun 24','Jul 2','Jul 10','Jul 18'][j],25,700,muted,'middle')});
   a.rows.forEach(([label,vs],j)=>{
     const c=j?orange:ink;
     svg+=str(115,461+60*j,label,32,700,c);
     vs.forEach((num,k)=>{let y=ys(num),x=xs[k];if(k)svg+=line(xs[k-1],ys(vs[k-1]),x,y,c,6);
       svg+='<circle cx="'+x+'" cy="'+y+'" r="11" fill="'+c+'"/>';
       if(!j||k)svg+=str(x,y-22,num,34,700,c,'middle')});
    });
 }else{
  a.rows.forEach(([l,v,sub],j)=>{
   const y=388+145*j,c=j?ink:orange;
   svg+=str(124,y,l,36,700,ink)+str(1474,y,(sub?sub+'   /   ':'')+pct(v),37,700,c,'end');
   svg+=rect(124,y+22,1352,38,'#d2d7ce',8)+rect(124,y+22,1352*v/100,38,c,8)
  });
 }
 svg+=str(78,719,a.note,34,700,ink,'start',-.5)+line(78,757,1520,757,'#c7cdc4')+str(79,808,a.credit,28,400,muted)+str(79,854,'polyprop.app/prediction-markets/'+a.slug,27,700);
 svg+='</svg>';
 fs.writeFileSync(a.file+'.svg',svg);await sharp(Buffer.from(svg)).png().toFile(a.file+'.png');
}
Promise.all(specs.map(chart)).catch(e=>{console.error(e);process.exitCode=1});
