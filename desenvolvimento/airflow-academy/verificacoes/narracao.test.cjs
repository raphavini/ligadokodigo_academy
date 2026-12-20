const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {blockAt, savedPosition, validSpec} = require('../portal/assets/narracao.js');
const spec = JSON.parse(fs.readFileSync(path.join(__dirname, '../curso/narracoes/aula01.json')));

test('sincronização seleciona o trecho correto nas transições e na retomada', () => {
  assert.ok(validSpec(spec));
  spec.blocks.forEach((block, i) => {
    assert.equal(blockAt(spec.blocks, block.start), i);
    assert.equal(blockAt(spec.blocks, (block.start + block.end) / 2), i);
  });
  assert.equal(blockAt(spec.blocks, spec.duration), spec.blocks.length - 1);
});
test('posição salva exige versão correta e tempo válido; conclusão recomeça', () => {
  const save = (extra={}) => JSON.stringify({lesson:spec.lesson, revision:spec.revision,time:12,rate:1.5,...extra});
  assert.deepEqual(savedPosition(save(), spec), {time:12,rate:1.5});
  for (const extra of [{revision:'antiga'}, {lesson:'aula02'}, {time:-1}, {time:spec.duration+1}, {time:'12'}]) {
    assert.equal(savedPosition(save(extra), spec), null);
  }
  assert.equal(savedPosition('{quebrado', spec), null);
  assert.deepEqual(savedPosition(save({time:spec.duration,rate:9}), spec), {time:0,rate:1});
});
test('mapas corrompidos não ativam o player', () => {
  assert.equal(validSpec({...spec,lesson:'aula02'}), false);
  assert.equal(validSpec({...spec,blocks:[{...spec.blocks[0],end:-1}]}), false);
  assert.equal(validSpec({...spec,duration:NaN}), false);
});
