// Coleta as avaliações públicas de um anúncio do Airbnb para o Raio-X.
//
// Uso: node coletar_avaliacoes.js <id_do_anuncio> <saida.json> [max_avaliacoes=60]
//
// Abre a janela de avaliações no Chromium (Playwright), rola até carregar
// as avaliações (ou atingir o limite) e grava:
//   { nota_geral, total, categorias: [{categoria, nota}],
//     avaliacoes: [{nota, data, comentario, idioma, resposta_anfitriao}] }
// O comentário vem traduzido para o português quando o original é de outro
// idioma. Nomes de hóspedes e anfitriões não são gravados; o texto do
// comentário pode citá-los e precisa ser tratado antes de ir para o PDF.
const { chromium } = require('playwright');
const fs = require('fs');

const CATEGORIAS = {
  CLEANLINESS: 'Limpeza', ACCURACY: 'Exatidão do anúncio', CHECKIN: 'Check-in',
  COMMUNICATION: 'Comunicação', LOCATION: 'Localização', VALUE: 'Custo-benefício',
};

(async () => {
  const [id, saida, maxArg] = process.argv.slice(2);
  if (!id || !saida) {
    console.error('uso: node coletar_avaliacoes.js <id> <saida.json> [max]');
    process.exit(2);
  }
  const max = parseInt(maxArg || '60', 10);
  const browser = await chromium.launch(
    process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
  const page = await browser.newPage({
    locale: 'pt-BR',
    userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36',
  });

  const porId = new Map();
  page.on('response', async (r) => {
    if (!r.url().includes('StaysPdpReviewsQuery')) return;
    try {
      const j = await r.json();
      const lista = j?.data?.presentation?.stayProductDetailPage?.reviews?.reviews || [];
      for (const rv of lista) {
        if (porId.has(rv.id)) continue;
        porId.set(rv.id, {
          nota: rv.rating,
          data: (rv.createdAt || '').slice(0, 10),
          comentario: rv.localizedReview?.comments || rv.comments || '',
          idioma: rv.language || '',
          resposta_anfitriao: rv.response || '',
        });
      }
    } catch (e) { /* resposta não JSON: ignora */ }
  });

  await page.goto(`https://www.airbnb.com.br/rooms/${id}/reviews`,
    { waitUntil: 'domcontentloaded', timeout: 60000 });
  await page.waitForTimeout(6000);

  let estavel = 0;
  let anterior = -1;
  while (porId.size < max && estavel < 3) {
    await page.evaluate(() => {
      const caixas = [...document.querySelectorAll('[role="dialog"] *')]
        .filter((el) => el.scrollHeight > el.clientHeight + 20);
      for (const el of caixas) el.scrollTop = el.scrollHeight;
    });
    await page.waitForTimeout(2500);
    estavel = porId.size === anterior ? estavel + 1 : 0;
    anterior = porId.size;
  }

  const html = await page.content();
  const categorias = [];
  const re = /"categoryType":"([A-Z_]+)"[^}]{0,200}?"localizedRating":"([^"]+)"/g;
  for (const m of html.matchAll(re)) {
    if (CATEGORIAS[m[1]] && !categorias.find((c) => c.chave === m[1])) {
      categorias.push({ chave: m[1], categoria: CATEGORIAS[m[1]], nota: m[2] });
    }
  }
  const og = (html.match(/<meta property="og:title" content="([^"]*)"/) || [])[1] || '';
  const notaGeral = (og.match(/★([0-9],[0-9]+)/) || [])[1] || '';
  const total = (html.match(/"reviewCount":(\d+)/) || html.match(/(\d+) avalia[cç][oõ]es/) || [])[1] || '';

  const avaliacoes = [...porId.values()].sort((a, b) => b.data.localeCompare(a.data));
  fs.writeFileSync(saida, JSON.stringify({
    nota_geral: notaGeral, total: total || String(avaliacoes.length),
    categorias: categorias.map(({ categoria, nota }) => ({ categoria, nota })),
    avaliacoes,
  }, null, 1));
  console.log(`avaliações coletadas: ${avaliacoes.length} | categorias: ${categorias.length} | nota: ${notaGeral}`);
  await browser.close();
})();
