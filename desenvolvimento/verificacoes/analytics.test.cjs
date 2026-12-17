const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const { test } = require("node:test");

const root = path.resolve(__dirname, "../..");
const source = fs.readFileSync(path.join(root, "desenvolvimento/assets/analytics.js"), "utf8");
const measurementId = "G-J98Q2GDFSX";

function browser(url, initialWindow = {}) {
  const location = new URL(url);
  const scripts = [];
  const window = { location, ...initialWindow };
  const document = {
    createElement(tag) { assert.equal(tag, "script"); return {}; },
    head: { appendChild(script) { scripts.push(script); } },
  };
  const context = vm.createContext({ window, document });
  return { window, scripts, run() { vm.runInContext(source, context); } };
}

test("produção carrega a tag correta e configura somente um page_view automático", () => {
  const page = browser("https://academy.ligadokodigo.com.br/cursos/airflow-academy/aulas/aula01.html");
  page.run();
  assert.equal(page.scripts.length, 1);
  assert.equal(page.scripts[0].async, true);
  assert.equal(page.scripts[0].src, "https://www.googletagmanager.com/gtag/js?id=" + measurementId);
  const commands = page.window.dataLayer.map((args) => Array.from(args));
  assert.equal(commands.length, 2);
  assert.equal(commands[0][0], "js");
  assert.equal(commands[1][0], "config");
  assert.equal(commands[1][1], measurementId);
  assert.equal(commands[1][2].send_page_view, true);
  assert.equal(commands.filter((args) => args[0] === "event").length, 0);
});

test("carregar o script novamente não duplica a tag nem o config", () => {
  const page = browser("https://academy.ligadokodigo.com.br/");
  page.run();
  page.run();
  assert.equal(page.scripts.length, 1);
  assert.equal(page.window.dataLayer.length, 2);
});

for (const url of [
  "http://localhost:8767/", "https://localhost/", "http://127.0.0.1:8767/",
  "file:///C:/curso/index.html", "https://raphavini.github.io/ligadokodigo_academy/",
  "https://ligadokodigo.com.br/", "http://academy.ligadokodigo.com.br/",
  "https://academy.ligadokodigo.com.br.exemplo.com/",
  "https://www.academy.ligadokodigo.com.br/",
]) {
  test("não inicializa nem carrega recursos externos em " + url, () => {
    const page = browser(url);
    page.run();
    assert.equal(page.scripts.length, 0);
    assert.equal(page.window.dataLayer, undefined);
    assert.equal(page.window.gtag, undefined);
    assert.equal(page.window.__ligaDoKodigoGa4Initialized, undefined);
  });
}

test("preserva comandos já enfileirados no dataLayer", () => {
  const previous = { event: "configuracao_preexistente" };
  const queue = [previous];
  const page = browser("https://academy.ligadokodigo.com.br/", { dataLayer: queue });
  page.run();
  assert.equal(page.window.dataLayer, queue);
  assert.equal(queue[0], previous);
  assert.equal(queue.length, 3);
});

test("páginas prontas incluem um loader e o livro não inclui Analytics", () => {
  for (const target of ["assets/analytics.js", "cursos/airflow-academy/assets/analytics.js"]) {
    assert.equal(fs.readFileSync(path.join(root, target), "utf8"), source);
  }
  const pages = [path.join(root, "index.html")];
  function visit(directory) {
    for (const entry of fs.readdirSync(directory, { withFileTypes: true })) {
      const full = path.join(directory, entry.name);
      if (entry.isDirectory()) visit(full);
      else if (entry.name.endsWith(".html")) pages.push(full);
    }
  }
  visit(path.join(root, "cursos"));
  let tracked = 0;
  for (const page of pages) {
    const html = fs.readFileSync(page, "utf8");
    const loaders = [...html.matchAll(/<script\b[^>]*\bsrc="([^"]*analytics\.js)"[^>]*><\/script>/g)];
    if (page.endsWith("airflow-academy-completo.html")) {
      assert.equal(loaders.length, 0);
      assert.doesNotMatch(html, /googletagmanager\.com|G-J98Q2GDFSX|__ligaDoKodigoGa4Initialized/);
    } else {
      assert.equal(loaders.length, 1, page);
      assert.match(loaders[0][0], /\bdefer\b/);
      assert.equal(fs.readFileSync(path.resolve(path.dirname(page), loaders[0][1]), "utf8"), source);
      assert.doesNotMatch(html, /googletagmanager\.com|gtag\s*\(/, page);
      tracked++;
    }
  }
  assert.equal(tracked, pages.length - 1);
});
