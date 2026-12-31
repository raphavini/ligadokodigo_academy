const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {blockAt, savedPosition, validSpec, formatTime} = require('../portal/assets/narracao.js');
test('tempo do player flutuante permanece legível em pausas e durações longas', () => {
  assert.equal(formatTime(0), '0:00');
  assert.equal(formatTime(754.395), '12:34');
  assert.equal(formatTime(3601), '60:01');
  assert.equal(formatTime(-1), '0:00');
  assert.equal(formatTime(NaN), '0:00');
});
for (const lesson of ['aula01', 'aula02', 'aula03', 'aula04', 'aula05', 'aula06', 'aula07', 'aula08']) {
const spec = JSON.parse(fs.readFileSync(path.join(__dirname, `../curso/narracoes/${lesson}.json`)));

test(lesson + ': sincronização seleciona o trecho correto nas transições e na retomada', () => {
  assert.ok(validSpec(spec));
  spec.blocks.forEach((block, i) => {
    assert.equal(blockAt(spec.blocks, block.start), i);
    assert.equal(blockAt(spec.blocks, (block.start + block.end) / 2), i);
  });
  assert.equal(blockAt(spec.blocks, spec.duration), spec.blocks.length - 1);
});
test(lesson + ': posição salva exige aula, versão e tempo corretos; conclusão recomeça', () => {
  const save = (extra={}) => JSON.stringify({lesson:spec.lesson, revision:spec.revision,time:12,rate:1.5,...extra});
  assert.deepEqual(savedPosition(save(), spec), {time:12,rate:1.5});
  for (const extra of [{revision:'antiga'}, {lesson:lesson === 'aula01' ? 'aula02' : 'aula01'}, {time:-1}, {time:spec.duration+1}, {time:'12'}]) {
    assert.equal(savedPosition(save(extra), spec), null);
  }
  assert.equal(savedPosition('{quebrado', spec), null);
  assert.deepEqual(savedPosition(save({time:spec.duration,rate:9}), spec), {time:0,rate:1});
});
test(lesson + ': mapas corrompidos e IDs de outra aula não ativam o player', () => {
  assert.equal(validSpec({...spec,lesson:'aula99'}), false);
  assert.equal(validSpec({...spec,blocks:[{...spec.blocks[0],id:'aula99-voz-001'}]}), false);
  assert.equal(validSpec({...spec,blocks:[{...spec.blocks[0],end:-1}]}), false);
  assert.equal(validSpec({...spec,duration:NaN}), false);
});
}
