// Coleta, como o hóspede vê, os campos do anúncio que só aparecem depois que a
// página carrega ou dentro de modais.
//
// Uso: node coletar_anuncio.js <id_do_anuncio> <saida.json>
//
// Grava:
//   localizacao: texto completo do "Mostrar mais" de "Onde você estará"
//                (campos Vizinhança e Como se locomover do editor)
//   comodidades: { incluidas: [...], nao_incluidas: [...], total_anunciado }
//                lista completa do modal "Mostrar todas as N comodidades"
//   o_que_saber: linhas de check-in, checkout e método de check-in
//   regras:      texto completo do modal de Regras da Casa
//   seguranca:   linha de Segurança e propriedade
//   cancelamento: texto visível (sem datas o Airbnb costuma não mostrar)
//   anfitriao:   taxa e tempo de resposta
// Nomes de pessoas (coanfitriões) não são gravados.
const { chromium } = require('playwright');
const fs = require('fs');

async function textoDoModal(page) {
  await page.waitForTimeout(1500);
  return page.evaluate(() => {
    const d = [...document.querySelectorAll('[role="dialog"]')].pop();
    return d ? d.innerText : '';
  });
}

async function fecharModal(page) {
  await page.keyboard.press('Escape');
  await page.waitForTimeout(800);
}

(async () => {
  const [id, saida] = process.argv.slice(2);
  if (!id || !saida) {
    console.error('uso: node coletar_anuncio.js <id> <saida.json>');
    process.exit(2);
  }
  const browser = await chromium.launch(
    process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
  const page = await browser.newPage({
    locale: 'pt-BR', viewport: { width: 1280, height: 900 },
    userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36',
  });
  await page.goto(`https://www.airbnb.com.br/rooms/${id}`, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await page.waitForTimeout(5000);
  for (let i = 0; i < 14; i++) { await page.mouse.wheel(0, 900); await page.waitForTimeout(600); }
  await page.waitForTimeout(2500);

  const out = { id };
  const corpo = await page.evaluate(() => document.body.innerText);

  // O que você deve saber: check-in, checkout, segurança, cancelamento
  const bloco = (corpo.split('O que você deve saber')[1] || '');
  const linhas = bloco.split('\n').map((l) => l.trim()).filter(Boolean);
  out.o_que_saber = linhas.filter((l) => /^(Check-in|Checkout|Self check-in)/i.test(l));
  const iSeg = linhas.indexOf('Segurança e propriedade');
  out.seguranca = iSeg >= 0 ? linhas[iSeg + 1] : '';
  const iCanc = linhas.indexOf('Política de cancelamento');
  out.cancelamento = iCanc >= 0 ? linhas[iCanc + 1] : '';
  const taxa = corpo.match(/Taxa de resposta:\s*([^\n]+)/);
  const tempo = corpo.match(/Responde em ([^\n]+)/);
  out.anfitriao = { taxa_resposta: taxa ? taxa[1].trim() : '', tempo_resposta: tempo ? tempo[1].trim() : '' };

  // Localização: botão "Mostrar mais" logo depois de "Onde você estará"
  out.localizacao = '';
  try {
    const sec = page.locator('div:has(> div h2:text("Onde você estará")), section:has(h2:text("Onde você estará"))').first();
    let btn = sec.getByRole('button', { name: /Mostrar mais/i }).first();
    if (!(await btn.count())) {
      btn = page.locator('xpath=//h2[contains(., "Onde você estará")]/following::button[contains(., "Mostrar mais")][1]');
    }
    await btn.scrollIntoViewIfNeeded();
    await btn.click();
    out.localizacao = await textoDoModal(page);
    await fecharModal(page);
  } catch (e) {
    const m = corpo.match(/Destaques do bairro\n([\s\S]*?)\nMostrar mais/);
    out.localizacao = m ? m[1] : '';
  }

  // Comodidades: modal completo
  out.comodidades = { incluidas: [], nao_incluidas: [], total_anunciado: '' };
  try {
    const btn = page.getByRole('button', { name: /Mostrar todas as \d+ comodidades/i }).first();
    const rotulo = await btn.innerText();
    out.comodidades.total_anunciado = (rotulo.match(/\d+/) || [''])[0];
    await btn.scrollIntoViewIfNeeded();
    await btn.click();
    await page.waitForTimeout(1500);
    const titulos = await page.evaluate(() => {
      const d = [...document.querySelectorAll('[role="dialog"]')].pop();
      return d ? [...d.querySelectorAll('[id$="-row-title"]')].map((e) => e.innerText.trim()) : [];
    });
    for (const t of titulos) {
      if (/^Indisponível:/i.test(t)) {
        out.comodidades.nao_incluidas.push(t.split('\n').pop().trim());
      } else if (t) {
        out.comodidades.incluidas.push(t.split('\n')[0].trim());
      }
    }
    await fecharModal(page);
  } catch (e) { out.comodidades.erro = String(e).slice(0, 200); }

  // Regras da casa: modal "Ver mais" do bloco de regras
  out.regras = '';
  try {
    const btn = page.locator('xpath=//*[normalize-space(text())="Regras da Casa"]/following::button[contains(., "Ver mais")][1]');
    await btn.scrollIntoViewIfNeeded();
    await btn.click();
    out.regras = await textoDoModal(page);
    await fecharModal(page);
  } catch (e) { out.regras_erro = String(e).slice(0, 200); }

  fs.writeFileSync(saida, JSON.stringify(out, null, 1));
  console.log(`ok: o_que_saber=${out.o_que_saber.length} localizacao=${out.localizacao.length}c `
    + `comodidades=${out.comodidades.incluidas.length}+${out.comodidades.nao_incluidas.length} `
    + `regras=${out.regras.length}c`);
  await browser.close();
})();
