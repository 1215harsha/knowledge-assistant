import notes from './notes.json' with {type:'json'}
const ignored=new Set('a an and are as at be by can compare describe difference between do does explain for from how i in is it of on or should tell the to vs what when where which why with you me example examples tradeoff tradeoffs downsides disadvantages risks limitations give show its this that work about'.split(' '))
function tokens(text){
  return [...new Set((text.toLowerCase().match(/[a-z0-9]+/g)||[])
    .filter(word=>!ignored.has(word))
    .map(word=>word.replace(/ies$/,'y').replace(/s$/,'').replace(/ing$/,'')))]
}
const library=notes.map(note=>({...note,heading:tokens(note.title),terms:tokens([note.title,note.body,note.example,note.tradeoff].join(' '))}))
const weights=new Map(library.flatMap(note=>note.terms).map(word=>[
  word,Math.log(1+(library.length+1)/(library.filter(note=>note.terms.includes(word)).length+1))
]))
export default function handler(req,res){
  if(req.method==='GET')return res.json(notes)
  const {question,context=[]}=req.body||{}
  if(req.method!=='POST'||typeof question!=='string'||!question.trim()||question.length>500||!Array.isArray(context))
    return res.status(400).json({error:'Enter a question up to 500 characters.'})
  const words=tokens(question)
  const intent=/example|scenario|use case/i.test(question)?'example':
    /trade.?off|risk|disadvantage|downside|limitation|drawback/i.test(question)?'tradeoff':'body'
  const ranked=library.map(note=>{
    let score=0
    for(const word of words){
      if(note.terms.includes(word))score+=weights.get(word)*(note.heading.includes(word)?5:1)
    }
    if(note.heading.every(word=>words.includes(word)))score+=12
    return {note,score}
  }).sort((a,b)=>b.score-a.score)
  const named=ranked.filter(({note})=>note.heading.every(word=>words.includes(word)))
  const relevant=named.length?named:ranked.filter(item=>item.score>1&&item.score>=ranked[0].score*0.65)
  let sources=relevant.slice(0,3).map(item=>item.note)
  if(context.length && !named.length && (intent!=='body'||/^(what about it|tell me more|how does it work)/i.test(question)) && ranked[0].score<5)
    sources=library.filter(note=>context.slice(0,3).includes(note.title))
  const answer=sources.map((note,i)=>note[intent]+' ['+(i+1)+']').join('\n\n')
  return res.json({answer:answer||'No supporting passage found. Try a topic from the library.',intent,
    sources:sources.map(note=>note.title)})
}
