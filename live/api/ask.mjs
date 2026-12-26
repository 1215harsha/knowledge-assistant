import notes from './notes.json' with { type: 'json' };

const common = new Set('a an and are as at be by can compare describe difference between do does explain for from how i in is it of on or should tell the to vs what when where which why with you me'.split(' '));
function terms(text) {
  return new Set((text.toLowerCase().match(/[a-z0-9]+/g)||[])
    .filter(word=>!common.has(word))
    .map(word=>word.replace(/ies$/, 'y').replace(/ing$|es$|s$/, '')));
}
const library=notes.map(note=>({...note,titleTerms:terms(note.title),bodyTerms:terms(note.body)}));
export default function handler(req,res){
  const question=req.body?.question;
  if(req.method!=='POST'||typeof question!=='string'||question.length>500)
    return res.status(400).json({error:'Enter a question up to 500 characters.'});
  const query=terms(question);
  const scores=library.map(note=>{
    let score=0;
    for(const word of query){
      const frequency=library.filter(item=>item.bodyTerms.has(word)).length;
      const weight=Math.log((library.length+1)/(frequency+1))+1;
      if(note.titleTerms.has(word)) score+=4*weight;
      else if(note.bodyTerms.has(word)) score+=weight;
    }
    return {title:note.title,body:note.body,score};
  }).sort((a,b)=>b.score-a.score);
  const sources=scores.filter(item=>item.score>0&&item.score>=scores[0].score*0.55).slice(0,3);
  const answer=sources.map((item,i)=>item.body.replace(/\s+/g,' ').trim()+' ['+(i+1)+']').join('\n\n');
  return res.json({answer:answer||'The library has no matching evidence. Try another system design question.',sources:sources.map(item=>item.title)});
}
