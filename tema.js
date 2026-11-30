/* =========================================================
   💄 The Lipstick Web: tema.js

   Mörkt läge är standard för alla besökare, oavsett skärmens
   inställning. Det här skriptet minns den som har valt ljust och
   sätter då data-theme="light" på <html>. Ljusa paletten bor under
   :root[data-theme="light"] i style.css.

   Laddas synkront i varje sidas <head>, före stilmallarna, så att
   rätt tema sitter redan vid första målningen:
     <script src="../tema.js"></script>   (rätt relativ sökväg)
   Utan JavaScript är sidan mörk, och det är i sin ordning.

   Knappen läggs in en gång per sida, överst i <body>, och stilas
   av .tema-knapp i style.css. En artefakt i en iframe följer samma
   val men får ingen egen knapp. En sida som saknar ljust läge kan
   avstå knappen med data-knapp="nej" på script-taggen.
   ========================================================= */
(function () {
  'use strict';

  var NYCKEL = 'lipstick-tema';
  var skript = document.currentScript;
  var knapp = null;

  var inbaddad = false;
  try { inbaddad = window.self !== window.top; } catch (e) { inbaddad = true; }

  function lasVal() {
    try { return window.localStorage.getItem(NYCKEL); } catch (e) { return null; }
  }

  function sparaVal(varde) {
    try { window.localStorage.setItem(NYCKEL, varde); } catch (e) { /* lagring avstängd: valet gäller bara den här sidvisningen */ }
  }

  function arLjust() {
    return document.documentElement.getAttribute('data-theme') === 'light';
  }

  function sattTema(ljust, dok) {
    var rot = (dok || document).documentElement;
    if (ljust) rot.setAttribute('data-theme', 'light');
    else rot.removeAttribute('data-theme');
  }

  function uppdateraKnapp() {
    if (!knapp) return;
    var ljust = arLjust();
    knapp.setAttribute('aria-label', ljust ? 'Byt till mörkt läge' : 'Byt till ljust läge');
    knapp.firstChild.textContent = ljust ? '☾' : '☀︎';
    knapp.lastChild.textContent = ljust ? 'Mörkt' : 'Ljust';
  }

  // 1. Före första målningen: ljust bara om besökaren själv har valt det.
  //    En inbäddad artefakt följer hellre sidan runt omkring, om den får läsa den.
  var ljust = lasVal() === 'light';
  if (inbaddad) {
    try { ljust = window.parent.document.documentElement.getAttribute('data-theme') === 'light'; } catch (e) { /* annan källa: lagringen får avgöra */ }
  }
  sattTema(ljust);

  // 2. Valet ändras i en annan flik, eller på sidan runt en inbäddad artefakt.
  window.addEventListener('storage', function (e) {
    if (e.key !== NYCKEL && e.key !== null) return;
    sattTema(lasVal() === 'light');
    uppdateraKnapp();
  });

  if (inbaddad || (skript && skript.getAttribute('data-knapp') === 'nej')) return;

  // 3. Knappen.
  function vaxla() {
    var ljust = !arLjust();
    sattTema(ljust);
    sparaVal(ljust ? 'light' : 'dark');
    // Inbäddade artefakter från samma sajt byter direkt, även om lagringen är avstängd.
    var ramar = document.getElementsByTagName('iframe');
    for (var i = 0; i < ramar.length; i++) {
      try { if (ramar[i].contentDocument) sattTema(ljust, ramar[i].contentDocument); } catch (e) { /* annan källa */ }
    }
    uppdateraKnapp();
  }

  function laggIn() {
    // Ingen <body> när en omdirigeringssida avbryter tolkningen: då ingen knapp.
    if (knapp || !document.body || document.querySelector('.tema-knapp')) return;
    knapp = document.createElement('button');
    knapp.type = 'button';
    knapp.className = 'tema-knapp';
    var ikon = document.createElement('span');
    ikon.setAttribute('aria-hidden', 'true');
    knapp.appendChild(ikon);
    knapp.appendChild(document.createElement('span'));
    knapp.addEventListener('click', vaxla);
    uppdateraKnapp();
    document.body.insertBefore(knapp, document.body.firstChild);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', laggIn);
  else laggIn();
})();
