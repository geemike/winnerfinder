const fs=require('fs'),vm=require('vm'),path=require('path')
const html=fs.readFileSync(path.join(__dirname,'../assets/template.html'),'utf8')
const data=JSON.parse(fs.readFileSync(process.argv[2],'utf8'))
const src=html.slice(html.indexOf('var ADDON='),html.indexOf('function link(r)'))
const result=vm.runInNewContext(src+`
return {
 eligible: eligible.length,
 excluded: rows.filter(r=>r.addon).map(r=>r.p.h),
 proven: proven.map(r=>r.p.h),
 emerging: emerging.map(r=>({handle:r.p.h,rank:r.displayRank,score:+(100*r.wins/(count-1)).toFixed(1),listed:new Date(r.date).toISOString().slice(0,10)})),
 trends: demand.map(g=>({term:g.term,rank:g.rank,count:g.members.length,top:g.top,lift:g.lift})),
 gaps: gaps.map(g=>g.term),
 picks:picks.map(({item,i},k)=>({priority:k+1,source:['Proven','Emerging','Untapped'][i],key:i===2?item.term:item.p.h,products:i===2?item.members.length:1}))
}}boot(data)`,{data},{timeout:15000})
console.log(JSON.stringify(result,null,2))
