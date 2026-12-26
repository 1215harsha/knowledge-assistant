const select=selector=>document.querySelector(selector)
const input=select('textarea')
const output=select('#answer')
let library=[]
let context=[]
let history=[]
let latest=0
try{history=JSON.parse(localStorage.getItem('questions')||'[]')}catch{}
function element(tag,text){
  const node=document.createElement(tag)
  node.textContent=text
  return node
}
function button(label,action){
  const node=element('button',label)
  node.onclick=action
  return node
}
function recent(){
  const area=select('#recent')
  area.replaceChildren()
  if(!history.length)return
  area.append(element('small','RECENT ON THIS DEVICE'))
  const row=element('div','')
  row.className='row'
  for(const item of history)row.append(button(item.question,()=>ask(item.question,item.context)))
  row.append(button('Clear history',()=>{
    history=[]
    try{localStorage.removeItem('questions')}catch{}
    recent()
  }))
  area.append(row)
}
function topics(){
  const query=select('input').value.toLowerCase()
  const results=library.filter(note=>note.title.toLowerCase().includes(query))
  select('nav').replaceChildren(...results.map(note=>button(note.title,()=>ask(note.title,[]))))
  if(!results.length)select('nav').textContent='No topics found'
}
function suggestions(){
  const prompts=['Horizontal vs vertical scaling','What is consistent hashing?','How does a CDN work?']
  select('#suggestions').replaceChildren(...prompts.map(q=>button(q,()=>ask(q,[]))))
}
async function ask(question,previous=context){
  if(!question.trim())return
  const request=++latest
  output.textContent='Searching the library…'
  try{
    const response=await fetch('/api/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question,context:previous})})
    if(!response.ok)throw Error()
    const data=await response.json()
    if(request!==latest)return
    context=data.sources
    input.value=''
    input.placeholder=context.length?'Ask a follow-up or start a new topic…':'Try another question…'
    const card=element('article','')
    card.append(element('h2',question),element('p',data.answer))
    for(const [index,title] of context.entries()){
      const source=library.find(item=>item.title===title)
      if(!source)continue
      const details=element('details','')
      details.append(element('summary','['+(index+1)+'] '+title),element('p',source.body),
        element('b','Example'),element('p',source.example),element('b','Trade-off'),element('p',source.tradeoff))
      card.append(details)
    }
    if(context.length){
      const row=element('div','')
      row.className='row'
      const copy=button('Copy answer',async()=>{
        try{await navigator.clipboard.writeText(question+'\n'+data.answer+'\n'+context.join(' · '));copy.textContent='Copied'}
        catch{copy.textContent='Select text to copy'}
      })
      row.append(button('Give an example',()=>ask('Give an example')),button('Show trade-offs',()=>ask('What are the trade-offs?')),copy)
      card.append(row)
    }
    output.replaceChildren(card)
    history=[{question,context:previous},...history.filter(item=>item.question!==question)].slice(0,8)
    try{localStorage.setItem('questions',JSON.stringify(history))}catch{}
    recent()
    output.scrollIntoView({block:'nearest'})
  }catch{if(request===latest)output.textContent='Library unavailable. Please try again.'}
}
select('form').onsubmit=event=>{event.preventDefault();ask(input.value)}
input.onkeydown=event=>{
  if(event.key==='Enter'&&!event.shiftKey&&!event.isComposing){event.preventDefault();select('form').requestSubmit()}
}
select('#reset').onclick=()=>{
  latest++
  context=[]
  input.value=''
  input.placeholder='Ask a question or compare two concepts…'
  output.replaceChildren()
  input.focus()
}
select('input').oninput=topics
suggestions()
recent()
try{library=await (await fetch('/api/ask')).json();topics()}
catch{select('nav').textContent='Reload to reconnect to the library.'}
