"use strict";
const assert = require("node:assert/strict");
const { test } = require("node:test");
const catalog = require("../curso/curso.json");
const { progressTools } = require("../portal/assets/app.js");
const config = {
  topics: catalog.modulos.flatMap((module) => module.topicos),
  lessons: catalog.aulas.map((lesson) => lesson.id),
};
const tools = progressTools(config);

test("importa backup v27 e preserva os 75 tópicos com IDs estáveis", () => {
  const legacy = Object.fromEntries(config.topics.map((topic) => [topic.chaveAntiga, true]));
  const state = tools.fromExport({ course: "Airflow Academy", schemaVersion: 1, completedTopics: legacy });
  assert.equal(tools.summary(state).percentage, 100);
  assert.equal(Object.keys(state.completedTopics).length, 75);
  const reordered = progressTools({ ...config, topics: [...config.topics].reverse() });
  assert.deepEqual(reordered.fromExport({ course: "Airflow Academy", schemaVersion: 1, completedTopics: legacy }), state);
});

test("ignora chaves desconhecidas e valores não booleanos sem inflar a porcentagem", () => {
  const state = tools.fromExport({ course: "Airflow Academy", schemaVersion: 1, completedTopics: { "0-0": true, "0-1": "true", obsolete: true } });
  assert.equal(tools.summary(state).topics, 1);
  assert.equal(tools.summary(state).percentage, 1);
});

test("exportação atual preserva aulas, tópicos e checklists em uma importação", () => {
  const state = tools.empty();
  state.completedTopics[config.topics[0].id] = true;
  state.completedLessons.aula01 = true;
  state.checklists["aula01:abcd-0"] = true;
  const roundtrip = JSON.parse(JSON.stringify({ course: "Airflow Academy", schemaVersion: 2, ...state }));
  assert.deepEqual(tools.fromExport(roundtrip), state);
  assert.equal(tools.summary(state).lessons, 1);
});

test("rejeita backups inválidos sem modificar o progresso válido", () => {
  const state = tools.empty();
  state.completedLessons.aula01 = true;
  const before = JSON.stringify(state);
  for (const payload of [null, [], {}, { course: "Outro", schemaVersion: 2 }, { course: "Airflow Academy", schemaVersion: 99 }, { course: "Airflow Academy", schemaVersion: 1, completedTopics: null }]) {
    assert.throws(() => tools.fromExport(payload));
  }
  assert.equal(JSON.stringify(state), before);
});

test("conclusões desconhecidas não contam como aulas estudadas", () => {
  const state = tools.fromExport({ course: "Airflow Academy", schemaVersion: 2, completedTopics: {}, completedLessons: { aula01: true, aula999: true } });
  assert.equal(tools.summary(state).lessons, 1);
});
