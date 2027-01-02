// node verifier.js demos.json [dossier]   demos.json = [{nom, metier, ville, adresse, tel, ...fiche démo}]
// Contrôle les champs, fabrique chaque maquette (sans photo) et fait une capture téléphone par style.
const {maquette, METIERS, PALETTES, VISUELS} = require('./maquette.js'), fs = require('fs'), path = require('path');
const D = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), out = process.argv[3] || path.dirname(process.argv[2]);
const entre = (s, a, b) => typeof s === 'string' && s.trim().length >= a && s.length <= b;
function fautes(d) {
  const f = [], t = (ok, m) => { if (!ok) f.push(m); };
  t(METIERS[d.metier], 'métier inconnu : ' + d.metier);
  t(PALETTES[d.palette], 'palette inconnue : ' + d.palette);
  t(Array.isArray(d.titre) && d.titre.length >= 1 && d.titre.length <= 4 && d.titre.every(x => entre(x, 1, 14)), 'titre : 1 à 4 lignes de 14 caractères au plus');
  t(Array.isArray(d.titre) && d.titre.join(' ').replace(/- /g, '-').replace(/\s+/g, ' ').toLowerCase() === String(d.nom).replace(/\s+/g, ' ').toLowerCase(), 'titre : ne redonne pas le nom exact');
  t(!d.visuel || VISUELS.includes(d.visuel), 'visuel inconnu : ' + d.visuel);
  t(entre(d.accroche, 15, 110), 'accroche : 15 à 110 caractères');
  t(entre(d.accueil, 8, 60), 'accueil : 8 à 60 caractères');
  t(entre(d.phrase, 8, 60), 'phrase : 8 à 60 caractères');
  t(entre(d.bouton2, 5, 26), 'bouton2 : 5 à 26 caractères');
  t(Array.isArray(d.prestations) && d.prestations.length >= 3 && d.prestations.length <= 6 && d.prestations.every(p => entre(p.t, 3, 32) && entre(p.d, 10, 110)), 'prestations : 3 à 6, avec t et d');
  t(Array.isArray(d.options) && d.options.length >= 3 && d.options.length <= 6 && d.options.every(o => entre(o, 4, 36)), 'options : 3 à 6');
  t(Array.isArray(d.faits) && d.faits.length && d.faits.every(x => entre(x.texte, 8, 220) && /^https:\/\//.test(x.source || '')), 'faits : au moins un, chacun avec une source https');
  t(!/\d\s?€|meilleur|n° ?1|numéro 1|leader|certifi|garanti/i.test(JSON.stringify([d.accroche, d.accueil, d.phrase, d.prestations])), 'prix, superlatif ou certification dans les textes');
  return f;
}
(async () => {
  const {chromium} = require('playwright'), b = await chromium.launch();
  await Promise.all(D.map(async (d, i) => {
    const f = fautes(d), p = await b.newPage({viewport: {width: 390, height: 844}});
    await p.setContent(maquette(d, {}, {}));
    await p.addStyleTag({content: '.in{display:none}*{animation:none!important}'});
    for (const s of [1, 2, 3]) {
      await p.click(`label:has(#s${s})`);
      const r = await p.evaluate(() => { const h = document.querySelector('h1'), g = document.createRange(); g.selectNodeContents(h); const q = [...g.getClientRects()]; return Math.max(...q.map(x => x.right)) > 390.5 || Math.min(...q.map(x => x.left)) < -.5 || document.documentElement.scrollWidth > 390; });
      if (r) f.push('ça déborde avec le style ' + s);
      await p.evaluate(() => scrollTo(0, 0));
      if (s === 1) await p.screenshot({path: path.join(out, `demo-${i}.png`), fullPage: true});
    }
    console.log(f.length ? 'À CORRIGER' : 'OK', '-', d.nom, f.length ? '\n  ' + f.join('\n  ') : '');
  }));
  await b.close();
})();
