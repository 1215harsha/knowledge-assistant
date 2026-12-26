import assert from 'node:assert/strict'
import {retrieve as handler} from './api/ask.mjs'
import cases from '../eval_cases.json' with {type:'json'}

function ask(question,context=[]){
  return handler({method:'POST',body:{question,context}},{json:data=>data})
}
for(const test of cases){
  const result=ask(test.question)
  assert.equal(result.sources.length>0,test.should_answer,test.question)
  for(const keyword of test.expected_keywords){
    assert.ok(result.answer.toLowerCase().includes(keyword.toLowerCase()),test.question+' · '+keyword)
  }
}
const comparison=ask('Horizontal vs vertical scaling')
assert.equal(comparison.sources.length,2)
const followUp=ask('What are the trade-offs?',comparison.sources)
assert.deepEqual(followUp.sources,comparison.sources)
assert.equal(followUp.intent,'tradeoff')
console.log('Passed',cases.length,'questions and one contextual comparison')
