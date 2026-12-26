"""Template da pagina. Separado do monitor para o HTML nao ficar preso no meio
da logica.

Leitura principal por dia: faixa de datas no topo, cartao do dia escolhido e do
dia seguinte (missa, horarios, tempo, atencao, mapa). Tudo o que e consulta de
fundo (grade windguru, Caltrans, avisos completos, El Nino, Kilauea,
climatologia e decisoes) fica recolhido por regiao no fim da pagina."""

import html as _h
import json as _j
import re as _re
from datetime import date

# Favicon: Bixby Bridge ao pôr do sol, escolhido pelo usuário em 13/09/2026 (opção G
# de sete). Fica em data URI url-encoded; o monitor faz unquote para publicar favicon.svg.
_FAVICON_SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'>"
    '<defs>'
    "<clipPath id='c'>"
    "<rect width='64' height='64' rx='14'/>"
    '</clipPath>'
    "<linearGradient id='g' x1='0' y1='0' x2='0' y2='1'>"
    "<stop offset='0' stop-color='#F7B24A'/>"
    "<stop offset='1' stop-color='#E8730F'/>"
    '</linearGradient>'
    '</defs>'
    "<g clip-path='url(#c)'>"
    "<rect width='64' height='64' fill='url(#g)'/>"
    "<circle cx='32' cy='16' r='8' fill='#FFE3A1'/>"
    "<rect y='56' width='64' height='8' fill='#166C8F'/>"
    "<line x1='15' y1='33' x2='15' y2='52.5' stroke='#0B3B54' stroke-width='2.6'/>"
    "<line x1='21' y1='33' x2='21' y2='45.8' stroke='#0B3B54' stroke-width='2.6'/>"
    "<line x1='43' y1='33' x2='43' y2='45.8' stroke='#0B3B54' stroke-width='2.6'/>"
    "<line x1='49' y1='33' x2='49' y2='52.5' stroke='#0B3B54' stroke-width='2.6'/>"
    "<path d='M8 64 Q32 18 56 64' fill='none' stroke='#0B3B54' stroke-width='5'/>"
    "<rect x='0' y='29' width='64' height='5' fill='#0B3B54'/>"
    '</g>'
    '</svg>')
FAVICON = "data:image/svg+xml;utf8," + (_FAVICON_SVG.replace("%", "%25").replace("<", "%3C")
                                        .replace(">", "%3E").replace("#", "%23"))

CSS = r"""
*{box-sizing:border-box}
:root{
  --fundo:#F7F5F0; --cartao:#FFFFFF; --tinta:#1C2A30; --tinta2:#57656B;
  --linha:#E2DCD1; --linha2:#EEE9E1;
  --azul:#0B3B54; --azul2:#15678A; --sobre-azul:#FFFFFF; --laranja:#B9590B;
  --r-go:#5E8C3A; --r-ca:#D08A2E; --r-oahu:#2F89B5; --r-bi:#B4543F;
  --ok:#4F7440; --ok-bg:rgba(85,122,69,.13);
  --at:#8F540F; --at-bg:rgba(226,150,40,.18);
  --ru:#B23A28; --ru-bg:rgba(200,70,50,.13);
  --es:#57656B; --es-bg:rgba(90,103,109,.13);
}
@media (prefers-color-scheme:dark){:root:not([data-tema="claro"]){
  --fundo:#0E1820; --cartao:#15232E; --tinta:#E9E3D9; --tinta2:#A0ABB2;
  --linha:#2A3A45; --linha2:#1E2C36;
  --azul:#8CC8E6; --azul2:#7BBEE0; --sobre-azul:#0E1820; --laranja:#F3A155;
  --r-go:#8DBB63; --r-ca:#E3A451; --r-oahu:#63B2DA; --r-bi:#DA7F66;
  --ok:#A5C08F; --ok-bg:rgba(157,172,136,.16);
  --at:#F2BE6A; --at-bg:rgba(245,187,92,.14);
  --ru:#EE8672; --ru-bg:rgba(232,107,84,.16);
  --es:#A0ABB2; --es-bg:rgba(160,171,178,.14);
}}
:root[data-tema="escuro"]{
  --fundo:#0E1820; --cartao:#15232E; --tinta:#E9E3D9; --tinta2:#A0ABB2;
  --linha:#2A3A45; --linha2:#1E2C36;
  --azul:#8CC8E6; --azul2:#7BBEE0; --sobre-azul:#0E1820; --laranja:#F3A155;
  --r-go:#8DBB63; --r-ca:#E3A451; --r-oahu:#63B2DA; --r-bi:#DA7F66;
  --ok:#A5C08F; --ok-bg:rgba(157,172,136,.16);
  --at:#F2BE6A; --at-bg:rgba(245,187,92,.14);
  --ru:#EE8672; --ru-bg:rgba(232,107,84,.16);
  --es:#A0ABB2; --es-bg:rgba(160,171,178,.14);
}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--fundo);color:var(--tinta);
  font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
.env{max-width:1100px;margin:0 auto;padding:0 14px}
a{color:var(--azul2)}
.r-go{--rc:var(--r-go)} .r-ca{--rc:var(--r-ca)} .r-oahu{--rc:var(--r-oahu)} .r-bi{--rc:var(--r-bi)}

/* ---------- cabecalho baixo ---------- */
header.topo{border-bottom:1px solid var(--linha);background:var(--cartao)}
.topo-in{display:flex;align-items:center;justify-content:space-between;gap:12px;
  padding-top:8px;padding-bottom:8px}
.marca{min-width:0}
h1{margin:0;font-size:20px;line-height:1.2;font-weight:700;letter-spacing:-.01em;color:var(--azul)}
.meta{margin:1px 0 0;font-size:13px;color:var(--tinta2);line-height:1.35}
.linha1{display:flex;align-items:baseline;flex-wrap:wrap;gap:0 10px}
.contagem{font-size:14px;font-weight:650;color:var(--laranja);white-space:nowrap;
  font-variant-numeric:tabular-nums}
button.tema{flex:0 0 auto}
button.tema{border:1px solid var(--linha);background:transparent;color:var(--tinta2);
  border-radius:10px;min-width:44px;min-height:44px;font-size:18px;cursor:pointer;padding:0}

/* ---------- cambio (dolar e canadense, cotacao da Wise) ----------
   Cartao independente do painel de preco de celulares, decomissionado em
   26/09/2026: mesma fonte (Wise, de hora em hora) e mesma leitura (par, seta
   e variacao), so a pele muda para a linguagem desta pagina. Fica numa faixa
   fina abaixo do cabecalho, e nao dentro dele, porque a linha1 ja disputa
   espaco com o titulo e a contagem; aqui tem a largura toda para respirar. */
.cambio-faixa{background:var(--cartao);border-bottom:1px solid var(--linha)}
.relogios-faixa{background:var(--cartao);border-bottom:1px solid var(--linha)}
.kil-faixa{background:var(--cartao);border-bottom:1px solid var(--linha)}
.kilf{display:flex;flex-wrap:wrap;align-items:center;gap:4px 12px;padding:6px 0;font-size:13px;color:var(--tinta2)}
.kilf[hidden]{display:none}
.kf-n{font-weight:700;color:var(--tinta)}
.kf-st{font-weight:700;border-radius:999px;padding:1px 8px;font-size:12px}
.kf-on{background:#FDE2E4;color:#B42318}.kf-pre{background:#FFF1D6;color:#8A5A00}.kf-off{background:#EEF1F4;color:#4A5563}
.kf-ep{font-size:12px}
.kf-ch{font-size:12px;color:var(--tinta)}.kf-ch b{color:#B42318}
.kf-live{margin-left:auto;font-weight:650;color:#B42318;text-decoration:none}
.relogios{display:flex;gap:22px;flex-wrap:wrap;padding:7px 0;font-size:14px}
.relogios .rel-i{display:flex;align-items:baseline;gap:7px}
.relogios .cid{color:var(--tinta2)}
.relogios .hr{font-weight:700;font-variant-numeric:tabular-nums;letter-spacing:.3px}
.relogios .gmt{color:var(--tinta2);font-size:12px}
.relogios .dia{color:var(--tinta2);font-size:12px}
@media (max-width:560px){.relogios{gap:14px;font-size:13px}}
.cambio{display:flex;flex-wrap:wrap;align-items:center;gap:4px 14px;padding:6px 0;
  font-size:13px;color:var(--tinta2)}
.cambio .par{display:inline-flex;align-items:baseline;gap:6px}
.cambio .rot{color:var(--tinta2)}
.cambio .vl{font-weight:650;color:var(--tinta);font-variant-numeric:tabular-nums}
.cambio .var{font-size:12px;font-weight:700;white-space:nowrap}
.cambio .var.up{color:var(--ru)} .cambio .var.dn{color:var(--ok)} .cambio .var.eq{color:var(--tinta2)}
.cambio .fx{display:block;vertical-align:middle;overflow:visible}
.cambio .fx-abre{cursor:pointer;border-radius:6px;padding:2px 4px;margin:-2px -4px}
.cambio .fx-abre:hover,.cambio .fx-abre:focus-visible{background:var(--linha2);outline:none}
#fxd{border:0;padding:0;width:min(640px,100vw);max-width:100vw;max-height:100dvh;background:var(--cartao);color:var(--tinta);
  border-radius:16px;box-shadow:0 12px 40px rgba(0,0,0,.35)}
#fxd::backdrop{background:rgba(0,0,0,.45)}
#fxd .fx-in{padding:16px 16px 18px;position:relative}
#fxd .fx-x{position:absolute;top:8px;right:8px;font:700 22px/1 system-ui;background:none;border:0;color:var(--tinta2);padding:6px 10px;cursor:pointer}
#fxd .fx-k{margin:0;color:var(--tinta2);font-size:14px}
#fxd .fx-v{margin:2px 0 0;font-size:34px;font-weight:650;font-variant-numeric:tabular-nums;letter-spacing:-.01em}
#fxd .fx-d{margin:2px 0 0;font-size:14px;font-weight:650}
#fxd .fx-d.up{color:var(--ru)} #fxd .fx-d.dn{color:var(--ok)} #fxd .fx-d.eq{color:var(--tinta2)}
#fxd .fx-f{margin:2px 0 12px;color:var(--tinta2);font-size:12.5px}
#fxd .fx-ab{display:flex;gap:6px;margin:0 0 6px}
#fxd .fx-ab button{flex:1;font:600 14px system-ui;padding:7px 0;border-radius:999px;border:1px solid var(--linha);background:none;color:var(--tinta2);cursor:pointer}
#fxd .fx-ab button[aria-pressed="true"]{background:var(--tinta);color:var(--cartao);border-color:var(--tinta)}
#fxd .fx-g{position:relative;touch-action:pan-y}
#fxd .fx-g svg{display:block;width:100%;height:auto;overflow:visible}
#fxd .fx-tip{position:absolute;top:0;pointer-events:none;background:var(--tinta);color:var(--cartao);font:600 12.5px/1.25 system-ui;
  padding:5px 8px;border-radius:6px;white-space:nowrap;transform:translateX(-50%)}
#fxd .fx-tip span{font-weight:400;opacity:.8;margin-left:6px}
#fxd .fx-conv{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:8px;margin-top:12px}
#fxd .fx-conv label{min-width:0;display:flex;align-items:center;gap:6px;border:1px solid var(--linha);border-radius:10px;padding:8px 10px;color:var(--tinta2);font-size:13px}
#fxd .fx-conv input{flex:1;min-width:0;border:0;background:none;color:var(--tinta);font:600 17px system-ui;text-align:right;outline:none}
#fxd .fx-off{margin:8px 0 0;color:var(--tinta2);font-size:12.5px}
@media (max-width:560px){#fxd{width:100vw;border-radius:16px 16px 0 0;margin:auto 0 0}}
.cambio .sep{width:1px;height:14px;background:var(--linha)}
.cambio .fonte{color:var(--tinta2);font-size:12px}
.cambio .fonte a{color:inherit;text-decoration:underline;text-underline-offset:2px}
@media (max-width:560px){
  .cambio{font-size:12.5px;gap:4px 10px}
  .cambio .sep{display:none}
}

/* ---------- faixa de datas ---------- */
nav.datas{position:sticky;top:0;z-index:20;background:var(--fundo);
  border-bottom:1px solid var(--linha)}
.faixa-rola{display:flex;gap:12px;overflow-x:auto;padding:6px 14px 7px;
  max-width:1100px;margin:0 auto;scrollbar-width:none;-webkit-overflow-scrolling:touch}
.faixa-rola::-webkit-scrollbar{display:none}
.grupo{flex:0 0 auto}
.g-nome{display:block;font-size:11.5px;line-height:16px;font-weight:650;color:var(--tinta2);
  white-space:nowrap;padding-left:2px}
.g-nome:before{content:"";display:inline-block;width:8px;height:8px;border-radius:2px;
  background:var(--rc);margin-right:5px;vertical-align:0}
.g-dias{display:flex;gap:3px}
a.d{position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;
  width:46px;min-height:48px;border-radius:9px;text-decoration:none;color:var(--tinta);
  border:1px solid transparent;font-variant-numeric:tabular-nums;line-height:1.1}
a.d small{font-size:11.5px;color:var(--tinta2)}
a.d b{font-size:17px;font-weight:650}
a.d:after{content:"";position:absolute;left:9px;right:9px;bottom:4px;height:3px;border-radius:2px;
  background:linear-gradient(90deg,var(--c1) 50%,var(--c2) 50%)}
a.d.seguinte{border-color:var(--linha);background:var(--cartao)}
a.d[aria-current="date"]{background:var(--azul);color:var(--sobre-azul)}
a.d[aria-current="date"] small{color:inherit;opacity:.85}
a.d.hoje small{font-weight:700;color:var(--laranja)}
a.d[aria-current="date"].hoje small{color:inherit}

/* ---------- cartao do dia ---------- */
main{padding-top:14px}
.cartoes{display:grid;gap:14px;align-items:start}
@media (min-width:1000px){.cartoes{grid-template-columns:1fr 1fr}}
.dia{background:var(--cartao);border:1px solid var(--linha);border-radius:12px;
  padding:14px 16px 6px}
.js .dia{display:none}
.js .dia.ativo{display:block}
.dia-sup{margin:0;display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px;font-size:14px;
  color:var(--tinta2)}
.rel{font-weight:750;color:var(--laranja);text-transform:uppercase;letter-spacing:.06em;font-size:13px}
.rel:empty{display:none}
.dia-data{font-weight:600;color:var(--tinta)}
.dia-reg:before{content:"";display:inline-block;width:8px;height:8px;border-radius:2px;
  background:var(--rc);margin-right:5px}
.dia h2{margin:2px 0 0;font-size:22px;line-height:1.25;font-weight:700;letter-spacing:-.01em}
.bl{border-top:1px solid var(--linha2);margin-top:12px;padding-top:10px}
.rot-linha{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 8px;margin:0 0 4px}
h3.rot{margin:0;font-size:12px;font-weight:750;letter-spacing:.1em;text-transform:uppercase;
  color:var(--tinta2)}
.rot-linha .lit{font-size:14px;color:var(--tinta2)}
.tag{display:inline-block;font-size:12px;font-weight:650;border-radius:5px;padding:0 6px;
  line-height:20px;background:var(--es-bg);color:var(--es)}
.tag.t-prec{background:var(--at-bg);color:var(--at)}

/* missa */
.missa{display:flex;align-items:center;gap:12px}
.missa .hora{flex:0 0 auto;font-size:30px;line-height:1.1;font-weight:750;color:var(--azul);
  font-variant-numeric:tabular-nums;letter-spacing:-.02em}
.missa .onde{flex:1 1 auto;min-width:0}
.onde b,.op-n{display:block;font-size:17px;line-height:1.3;font-weight:650}
.onde span,.op-l{display:block;font-size:15px;color:var(--tinta2);line-height:1.35}
a.bt-mapa,a.bt{flex:0 0 auto;display:inline-flex;align-items:center;justify-content:center;
  min-height:44px;min-width:64px;padding:0 14px;border:1px solid var(--linha);border-radius:10px;
  font-size:15px;font-weight:650;color:var(--azul2);text-decoration:none;background:var(--cartao)}
p.sem{margin:2px 0 6px;font-size:16px}
a.ir{color:inherit;text-decoration:underline;text-decoration-color:var(--linha);text-underline-offset:3px}
.tag.t-plano{background:var(--ok-bg);color:var(--ok)}
ul.opcoes{list-style:none;margin:0;padding:0}
li.op{display:flex;align-items:center;gap:10px;padding:6px 0;border-bottom:1px solid var(--linha2)}
li.op:last-child{border-bottom:0}
.op-txt{flex:1 1 auto;min-width:0}
.op-h{display:block;font-size:17px;font-weight:750;color:var(--azul);font-variant-numeric:tabular-nums}
.op-nota{display:block;font-size:15px;color:var(--tinta);margin-top:2px}
.extra-rot{margin:10px 0 0;font-size:14px;color:var(--tinta2)}

/* detalhes recolhidos dentro do cartao */
details.mais-info{margin:4px 0 4px}
details summary{cursor:pointer;list-style:none}
details summary::-webkit-details-marker{display:none}
details.mais-info>summary{display:flex;align-items:center;min-height:44px;font-size:15px;
  font-weight:600;color:var(--azul2)}
details.mais-info>summary:before,details.sec>summary:before,details.mapa-dia>summary:before{
  content:"";flex:0 0 auto;width:7px;height:7px;margin:0 10px 0 2px;
  border-right:2px solid currentColor;border-bottom:2px solid currentColor;
  transform:rotate(-45deg)}
details[open]>summary:before{transform:rotate(45deg)}
.info{font-size:15px;color:var(--tinta);padding:0 0 8px}
.info p{margin:0 0 8px}
.info h4{margin:12px 0 2px;font-size:12px;font-weight:750;letter-spacing:.1em;
  text-transform:uppercase;color:var(--tinta2)}
.info ul{margin:0 0 8px;padding-left:18px}
.info li{margin:0 0 6px}
.info .fraco{color:var(--tinta2)}

/* o dia */
p.dia-cab2{margin:0 0 4px;font-size:14px;color:var(--tinta2)}
.opc{margin:10px 0 14px;padding:12px;border:1px solid var(--linha,#d9dde3);border-radius:14px;background:rgba(47,111,214,.05)}
.opc-t{margin:0 0 4px;font-weight:700;font-size:16px;cursor:pointer}
.opc-cred{margin:10px 0 0;font-size:11.5px;color:var(--tinta2)}
.opc-i{margin:0 0 10px;font-size:14px;color:var(--tinta2)}
.opc-g{display:grid;gap:12px;grid-template-columns:1fr}
@media(min-width:760px){.opc-g{grid-template-columns:1fr 1fr}}
.opc-c{min-width:0;padding:12px;border-radius:12px;background:var(--cartao,#fff);border:1px solid var(--linha,#d9dde3)}
.opc-com{margin-top:12px}
.opc-c h4{margin:0 0 4px;font-size:15px}
.opc-r{margin:0 0 10px;font-size:13.5px;color:var(--tinta2)}
.opc-c ol{list-style:none;margin:0;padding:0;display:grid;gap:14px}
@media(min-width:760px){.opc-com ol{grid-template-columns:1fr 1fr}}
.opc-c li{min-width:0}
.opc-f{display:block;width:100%;aspect-ratio:16/10;object-fit:cover;border-radius:10px;background:#ddd;margin-bottom:6px}
.opc-p{display:flex;gap:8px;align-items:baseline;font-size:14.5px}
.opc-p .h{font-variant-numeric:tabular-nums;color:var(--tinta2);font-size:13px}
.opc-c li p{margin:2px 0 0;font-size:13.5px;line-height:1.4;overflow-wrap:anywhere}
.opc-gp{margin:10px 0 0;font-size:13.5px}
.opc-av{margin:12px 0 0;padding-left:18px;font-size:13px;color:var(--tinta2)}
.opc-av li{margin:4px 0}
ol.horas{list-style:none;margin:0;padding:0}
ol.horas li{display:flex;gap:10px;padding:3px 0;font-size:16px;line-height:1.4}
ol.horas .h{flex:0 0 3.1em;font-weight:700;color:var(--azul);font-variant-numeric:tabular-nums}
ol.trechos{list-style:none;margin:0 0 8px;padding:0}
ol.trechos li{display:flex;gap:10px;padding:6px 0;border-bottom:1px solid var(--linha2)}
ol.trechos li:last-child{border-bottom:0}
ol.trechos .h{flex:0 0 3.1em;font-weight:700;color:var(--azul);font-variant-numeric:tabular-nums}
ol.trechos b{display:block;font-weight:650}
.tag-snk{display:inline-block;margin-left:6px;padding:0 7px;border-radius:9px;font-size:12px;font-weight:650;line-height:18px;vertical-align:1px;background:#DDF1F6;color:#0B5A6B}
@media (prefers-color-scheme:dark){.tag-snk{background:#123E48;color:#BFE9F2}}
ol.trechos .como{display:block;color:var(--tinta2)}
ol.trechos .dur{display:block;font-size:14px;color:var(--tinta2);font-variant-numeric:tabular-nums}
p.resumo{margin:0;font-size:16px}

/* tempo */
p.tempo{margin:0;display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 12px;font-size:16px;
  font-variant-numeric:tabular-nums}
p.tempo b{font-weight:700}
.selo{font-size:12px;font-weight:650;border-radius:5px;padding:0 6px;line-height:20px}
.selo.s-prev{background:var(--ok-bg);color:var(--ok)}
.selo.s-clim{background:var(--es-bg);color:var(--es)}

/* atencao */
ul.atencao{list-style:none;margin:0;padding:0}
ul.atencao li{padding:6px 0 6px 10px;border-left:3px solid var(--at);margin:0 0 6px;font-size:15px}
ul.atencao li.v-ru{border-left-color:var(--ru)}
ul.atencao li b{font-weight:650}
ul.atencao li .faixa{margin-right:6px}

/* links */
.links{display:flex;flex-wrap:wrap;gap:8px;align-items:flex-start;padding-bottom:10px}
details.mapa-dia{flex:0 0 auto}
details.mapa-dia[open]{flex:1 1 100%}
details.mapa-dia>summary{display:inline-flex;align-items:center;min-height:44px;padding:0 14px 0 10px;
  border:1px solid var(--linha);border-radius:10px;font-size:15px;font-weight:650;color:var(--azul2)}
details.mapa-dia img{display:block;width:100%;height:auto;margin:8px 0 0;border-radius:8px;
  border:1px solid var(--linha);background:var(--linha2)}

/* ---------- area secundaria ---------- */
section.detalhes{margin:28px 0 0}
section.detalhes>h2{margin:0 0 8px;font-size:13px;font-weight:750;letter-spacing:.1em;
  text-transform:uppercase;color:var(--tinta2)}
.regs{display:flex;gap:6px;margin:0 0 8px}
button.reg{flex:1 1 0;min-width:0;min-height:44px;border:1px solid var(--linha);border-radius:10px;
  background:var(--cartao);color:var(--tinta);font:inherit;font-size:15px;font-weight:650;cursor:pointer;
  padding:0 6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
button.reg:before{content:"";display:inline-block;width:8px;height:8px;border-radius:2px;
  background:var(--rc);margin-right:6px;vertical-align:1px}
button.reg[aria-selected="true"]{border-color:var(--azul);box-shadow:inset 0 0 0 1px var(--azul)}
.painel{background:var(--cartao);border:1px solid var(--linha);border-radius:12px;padding:0 14px}
details.sec{border-bottom:1px solid var(--linha2)}
details.sec:last-child{border-bottom:0}
details.sec>summary{display:flex;align-items:center;min-height:48px;font-size:16px;font-weight:650}
details.sec>summary .dica{margin-left:auto;padding-left:10px;font-size:14px;font-weight:400;flex:0 1 auto;
  color:var(--tinta2);text-align:right}
.sec-corpo{padding:0 0 14px;min-width:0}
.kil{margin-top:12px}
.kil .fatos{display:grid;gap:8px;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));margin:0 0 10px}
.kil .fato{border:1px solid var(--linha);border-left-width:3px;border-radius:8px;padding:8px 10px}
.kil .fato b{display:block;font-size:12px;text-transform:uppercase;letter-spacing:.4px;
 color:var(--tinta2);font-weight:600;margin-bottom:2px}
.kil .cams{display:flex;flex-wrap:wrap;gap:8px;margin:2px 0 10px}
.kil .cams a{border:1px solid var(--linha);border-radius:999px;padding:5px 12px;
 font-size:14px;text-decoration:none}
.kil figure{margin:0}
.kil figure img{width:100%;max-width:520px;border-radius:8px;display:block}
.kil figure img[src*='UWD-TILT']{max-width:100%;background:#fff;padding:6px}
.kil figcaption{font-size:13px;color:var(--tinta2);margin-top:4px}
.sec-corpo .leg{margin:0 0 10px;font-size:14px;color:var(--tinta2)}

.faixa{display:inline-block;border-radius:5px;padding:0 6px;font-size:12px;line-height:20px;
  font-weight:700;letter-spacing:.02em;white-space:nowrap}
.f-ok{background:var(--ok-bg);color:var(--ok)}
.f-at{background:var(--at-bg);color:var(--at)}
.f-ru{background:var(--ru-bg);color:var(--ru)}
.f-es{background:var(--es-bg);color:var(--es)}

.item{border:1px solid var(--linha);border-left-width:3px;border-radius:8px;
  padding:10px 12px;margin:0 0 8px}
.item.ok{border-left-color:var(--ok)}
.item.at{border-left-color:var(--at)}
.item.ru{border-left-color:var(--ru)}
.item.es{border-left-color:var(--linha)}
.item .cab{display:flex;justify-content:space-between;gap:8px;align-items:baseline;
  flex-wrap:wrap;margin-bottom:3px}
.item .via{font-weight:650;font-size:15px}
.item p{margin:4px 0 0;font-size:15px;color:var(--tinta)}
.item .num,.item .regra{font-size:14px;color:var(--tinta2)}
.item .txt{color:var(--tinta2)}
.item p.efeito{font-weight:600}
.vazio{margin:0;font-size:15px;color:var(--tinta2)}
img.mapa{display:block;width:100%;height:auto;margin:10px 0 4px;border-radius:8px;
  border:1px solid var(--linha);background:var(--linha2)}
a.gmaps{display:inline-flex;align-items:center;min-height:44px;font-size:15px;
  font-weight:650;color:var(--azul2);text-decoration:none}

.abas{display:flex;gap:6px;overflow-x:auto;padding:0 0 8px;scrollbar-width:thin}
.aba{flex:0 0 auto;border:1px solid var(--linha);background:var(--cartao);
  color:var(--tinta2);border-radius:999px;padding:0 14px;font-size:14px;
  cursor:pointer;min-height:44px;font-weight:600;white-space:nowrap}
.aba[aria-selected="true"]{background:var(--azul);border-color:var(--azul);color:var(--sobre-azul)}
.rolagem{overflow-x:auto;border:1px solid var(--linha);border-radius:8px;background:var(--cartao)}
table.wg{border-collapse:separate;border-spacing:0;font-size:12px;
  font-variant-numeric:tabular-nums;width:max-content;min-width:100%}
table.wg th,table.wg td{padding:3px 0;text-align:center;border-bottom:1px solid var(--linha2);
  min-width:34px;height:24px;line-height:1.1}
table.wg th.rot{position:sticky;left:0;z-index:3;background:var(--cartao);
  text-align:left;padding:3px 10px;min-width:112px;white-space:nowrap;
  font-weight:600;border-right:1px solid var(--linha);color:var(--tinta2)}
table.wg tr.dias th{background:var(--linha2);font-weight:700;border-left:1px solid var(--linha);
  color:var(--tinta);padding:6px 8px}
table.wg tr.dias th.rot{background:var(--linha2)}
table.wg tr.dias th.seu{background:var(--azul);color:var(--sobre-azul)}
table.wg tr.horas th{color:var(--tinta2);font-weight:600;background:var(--cartao)}
table.wg td.d0{border-left:1px solid var(--linha)}
table.wg td.pt{color:#1C2B31}
table.wg td.pt.branco{color:#FFF8EC}
td.seta span{display:inline-block;font-size:13px;line-height:1;color:var(--azul2)}
td.forte{font-weight:750}
.legenda{display:flex;flex-wrap:wrap;gap:10px;margin:8px 0 0;font-size:13px;color:var(--tinta2)}
.legenda i{display:inline-block;width:12px;height:12px;border-radius:3px;
  vertical-align:-1px;margin-right:4px;border:1px solid rgba(0,0,0,.08)}
.tab-rola{overflow-x:auto}
table.hist{width:100%;border-collapse:collapse;font-size:14px;font-variant-numeric:tabular-nums}
table.hist th,table.hist td{padding:7px 8px;border-bottom:1px solid var(--linha2);text-align:right;
  white-space:nowrap}
table.hist th:first-child,table.hist td:first-child{text-align:left}
table.hist thead th{font-size:12px;color:var(--tinta2);font-weight:700}

footer{margin:28px 0 0;padding:14px 0 40px;border-top:1px solid var(--linha);
  font-size:13px;color:var(--tinta2)}
footer p{margin:0 0 6px}
footer a{color:var(--tinta2)}
.nw{white-space:nowrap}

@media (max-width:560px){
  .env{padding:0 10px}
  .faixa-rola{padding-left:10px;padding-right:10px}
  .dia{padding:12px 13px 4px}
  .dia h2{font-size:20px}
  .missa .hora{font-size:27px}
  .meta .longo{display:none}
}
@media (max-width:420px){
  button.reg{font-size:14px;padding:0 4px}
  button.reg:before{display:none}
}
"""

JS = r"""
const D = DADOS;

/* Escalas de cor no espirito do windguru: o valor se le pela cor antes de se
   ler o numero. [limite, cor, textoBranco] */
const ESC_VENTO = [[3,"#E9F6FD"],[6,"#CFEAF8"],[9,"#AADFF2"],[12,"#82D2E9"],
  [15,"#84D6A6"],[18,"#BBDE6B"],[21,"#ECD84B"],[25,"#F2A93B"],[30,"#E8703A"],
  [35,"#D8402C",1],[999,"#A3228F",1]];
const ESC_TEMP = [[2,"#CFE4F5"],[6,"#BCD9EE"],[10,"#A9D9C7"],[14,"#D0E6A1"],
  [18,"#F2E58B"],[22,"#F5C066"],[26,"#EF8D4F"],[999,"#E05A3C",1]];
const ESC_CHUVA = [[0.05,""],[0.3,"#EFF7FC"],[1,"#D0E7F6"],[2.5,"#A0D1EF"],
  [5,"#65B3E1"],[10,"#2F90CD",1],[999,"#1C5FA8",1]];
const ESC_PROB = [[10,""],[30,"#F6F0DC"],[50,"#F7E3B0"],[70,"#F5CE85"],
  [85,"#F0B15C"],[999,"#E8902F"]];
const ESC_VIS = [[1,"#B794D6",1],[3,"#D6BFE9"],[8,"#EDE3F5"],[999,""]];

function cor(esc, v){
  if (v === null || v === undefined) return ["", 0];
  for (const linha of esc) if (v < linha[0]) return [linha[1], linha[2] || 0];
  return ["", 0];
}
function corNuvem(p){
  if (p === null || p === undefined) return ["", 0];
  const g = Math.round(252 - (252 - 148) * (p / 100));
  return ["rgb(" + g + "," + (g + 2) + "," + (g + 5) + ")", 0];
}

const DIAS_SEM = ["dom","seg","ter","qua","qui","sex","sáb"];
function rotuloDia(iso){
  const d = new Date(iso + "T12:00:00");
  return DIAS_SEM[d.getDay()] + " " + iso.slice(8,10) + "/" + iso.slice(5,7);
}

/* Monta a grade de um ponto: colunas de 3 em 3 horas, linhas de parametro. */
function montaGrade(p){
  const h = p.hourly;
  const idx = h.time.map(function(_, i){ return i; });
  const porDia = [];
  for (const i of idx){
    const dia = h.time[i].slice(0,10);
    if (!porDia.length || porDia[porDia.length-1].dia !== dia)
      porDia.push({dia: dia, cols: []});
    porDia[porDia.length-1].cols.push(i);
  }

  let cab = '<tr class="dias"><th class="rot">' + p.nome + "</th>";
  for (const g of porDia){
    const seu = D.dias_viagem.indexOf(g.dia) >= 0 ? " seu" : "";
    cab += '<th class="' + ("d0" + seu).trim() + '" colspan="' + g.cols.length + '">'
         + rotuloDia(g.dia) + "</th>";
  }
  cab += "</tr>";

  let horas = '<tr class="horas"><th class="rot">hora local</th>';
  porDia.forEach(function(g){
    g.cols.forEach(function(i, k){
      horas += '<th class="' + (k === 0 ? "d0" : "") + '">' + h.time[i].slice(11,13) + "</th>";
    });
  });
  horas += "</tr>";

  const linhas = [
    {rot:"vento (nós)", campo:"wind_speed_10m", esc:ESC_VENTO, dec:0},
    {rot:"rajada (nós)", campo:"wind_gusts_10m", esc:ESC_VENTO, dec:0, forte:1},
    {rot:"direção", campo:"wind_direction_10m", seta:1},
    {rot:"temperatura (°C)", campo:"temperature_2m", esc:ESC_TEMP, dec:0},
    {rot:"chuva (mm/3h)", campo:"precipitation", esc:ESC_CHUVA, dec:1, zero:1},
    {rot:"chance de chuva", campo:"precipitation_probability", esc:ESC_PROB, dec:0, pct:1},
    {rot:"nuvens", campo:"cloud_cover", nuvem:1, pct:1},
    {rot:"visibilidade (km)", campo:"visibility", esc:ESC_VIS, dec:0, km:1}
  ];

  let corpo = "";
  for (const L of linhas){
    corpo += '<tr><th class="rot">' + L.rot + "</th>";
    porDia.forEach(function(g){
      g.cols.forEach(function(i, k){
        const bruto = h[L.campo] ? h[L.campo][i] : null;
        const borda = k === 0 ? " d0" : "";
        if (bruto === null || bruto === undefined){
          corpo += '<td class="pt' + borda + '">-</td>';
          return;
        }
        if (L.seta){
          corpo += '<td class="seta' + borda + '"><span style="transform:rotate('
                 + (bruto + 180) + 'deg)">↑</span></td>';
          return;
        }
        let v = bruto;
        if (L.km) v = v / 1000;
        const par = L.nuvem ? corNuvem(v) : cor(L.esc, v);
        let txt;
        if (L.zero && v < 0.05) txt = "";
        else if (L.pct) txt = Math.round(v);
        else txt = v.toFixed(L.dec);
        if (L.km && v >= 20) txt = "20+";
        const cls = "pt" + borda + (par[1] ? " branco" : "") + (L.forte ? " forte" : "");
        const est = par[0] ? ' style="background:' + par[0] + '"' : "";
        corpo += '<td class="' + cls + '"' + est + ">" + txt + "</td>";
      });
    });
    corpo += "</tr>";
  }
  return "<table class=\"wg\"><thead>" + cab + horas + "</thead><tbody>" + corpo + "</tbody></table>";
}

function abre(id){
  const p = D.pontos.find(function(x){ return x.id === id; });
  if (!p) return;
  const alvo = document.getElementById("grade-" + p.regiao);
  if (!alvo) return;
  alvo.innerHTML = montaGrade(p);
  alvo.dataset.ponto = id;
  document.querySelectorAll('.abas[data-reg="' + p.regiao + '"] .aba').forEach(function(b){
    b.setAttribute("aria-selected", b.dataset.p === id ? "true" : "false");
  });
  try { localStorage.setItem("hm-ponto-" + p.regiao, id); } catch (e) {}
}

/* A grade so e desenhada quando alguem abre a secao. */
function iniciaGrade(reg){
  const g = document.getElementById("grade-" + reg);
  if (!g || g.dataset.ponto) return;
  let inicial = null;
  try { inicial = localStorage.getItem("hm-ponto-" + reg); } catch (e) {}
  const daRegiao = D.pontos.filter(function(x){ return x.regiao === reg; });
  if (!daRegiao.some(function(x){ return x.id === inicial; }))
    inicial = daRegiao.length ? daRegiao[0].id : null;
  if (inicial) abre(inicial);
}

const SLUGS = {"brasil": "go", "golden-coast": "ca", "oahu": "oahu", "hawaii": "bi"};
const LISTA = D.dias.map(function(x){ return x.dia; });
const INICIO = Date.parse("2026-12-12T00:00:00-03:00");
const FIM = Date.parse("2027-01-07T00:00:00-03:00");

/* Onde voces estao num instante: decide o fuso do "hoje". */
function regiaoDaData(t){
  if (t < Date.parse("2026-12-21T02:00:00-03:00")) return "go";
  if (t >= Date.parse("2027-01-04T14:00:00-10:00")) return "ca";
  if (t >= Date.parse("2026-12-28T10:00:00-10:00")) return "bi";
  if (t >= Date.parse("2026-12-24T15:18:00-08:00")) return "oahu";
  return "ca";
}
/* Antes de 21/12 voces ainda estao no Brasil ou em conexao: vale o relogio de Brasilia. */
function fusoDe(t){
  if (t < Date.parse("2026-12-21T00:00:00-03:00")) return -3;
  return regiaoDaData(t) === "ca" ? -8 : -10;
}
function hojeLocal(t){
  return new Date(t + fusoDe(t) * 3600000).toISOString().slice(0, 10);
}
function diaPadrao(t){
  if (t < INICIO) return LISTA[0];
  const iso = hojeLocal(t);
  if (iso < LISTA[0]) return LISTA[0];
  if (iso > LISTA[LISTA.length - 1]) return LISTA[LISTA.length - 1];
  if (LISTA.indexOf(iso) >= 0) return iso;
  /* dia sem roteiro no meio da viagem (18 e 19/12): vale o proximo dia do roteiro */
  return LISTA.filter(function(d){ return d > iso; })[0] || LISTA[0];
}
function hojeNaViagem(t){
  if (t < INICIO || t >= FIM) return "";
  const iso = hojeLocal(t);
  return LISTA.indexOf(iso) >= 0 ? iso : "";
}

function mostraRegiao(reg){
  document.querySelectorAll(".painel").forEach(function(el){
    el.hidden = el.dataset.reg !== reg;
  });
  document.querySelectorAll("button.reg").forEach(function(b){
    b.setAttribute("aria-selected", b.dataset.reg === reg ? "true" : "false");
  });
}

(function(){
  let t = 0, vendo = "";
  function espia(){
    t = 0;
    const nav = document.querySelector("nav.datas");
    if (!nav) return;
    const y = nav.getBoundingClientRect().bottom + 140;
    let achou = "";
    document.querySelectorAll("article.dia").forEach(function(a){
      if (!a.offsetParent) return;
      const r = a.getBoundingClientRect();
      if (r.top <= y && r.bottom > y) achou = a.dataset.dia;
    });
    if (!achou || achou === vendo) return;
    vendo = achou;
    const rola = document.getElementById("faixa");
    document.querySelectorAll("a.d").forEach(function(b){
      const on = b.dataset.dia === achou;
      b.classList.toggle("vendo", on);
      if (on && rola) rola.scrollLeft = Math.max(0, b.offsetLeft - rola.offsetLeft
        - rola.clientWidth / 2 + b.offsetWidth / 2);
    });
  }
  window.addEventListener("scroll", function(){ if (!t) t = setTimeout(espia, 120); }, {passive: true});
})();

let diaAtual = "";
function selecionaDia(dia, origem){
  const i = LISTA.indexOf(dia);
  if (i < 0) return;
  diaAtual = dia;
  const prox = i + 1 < LISTA.length ? LISTA[i + 1] : "";
  const hoje = hojeNaViagem(Date.now());
  const amanha = hoje ? LISTA[LISTA.indexOf(hoje) + 1] || "" : "";

  document.querySelectorAll("article.dia").forEach(function(a){
    const d = a.dataset.dia;
    const ativo = d === dia || d === prox;
    a.classList.toggle("ativo", ativo);
    const rel = a.querySelector(".rel");
    if (!rel) return;
    if (!ativo) { rel.textContent = ""; return; }
    if (d === hoje) rel.textContent = "Hoje";
    else if (d === amanha) rel.textContent = "Amanhã";
    else rel.textContent = "";
  });

  if (hoje && !window._horasAbertas){
    window._horasAbertas = 1;
    const hd = document.querySelector("#d-" + hoje + " details.horas-d");
    if (hd) hd.open = true;
  }
  const rola = document.getElementById("faixa");
  document.querySelectorAll("a.d").forEach(function(b){
    const d = b.dataset.dia;
    if (d === dia) b.setAttribute("aria-current", "date");
    else b.removeAttribute("aria-current");
    b.classList.toggle("seguinte", d === prox);
    b.classList.toggle("hoje", d === hoje);
    const s = b.querySelector("small");
    if (s) s.textContent = d === hoje ? "hoje" : s.dataset.sem;
    if (d === dia && rola){
      rola.scrollLeft = Math.max(0, b.offsetLeft - rola.offsetLeft - rola.clientWidth / 2 + b.offsetWidth / 2);
    }
  });

  const card = document.getElementById("d-" + dia);
  if (card) mostraRegiao(card.dataset.reg);

  if (origem === "toque"){
    try { history.replaceState(null, "", "#dia-" + dia); } catch (e) {}
    if (card){
      const topo = card.getBoundingClientRect().top + window.pageYOffset
                 - (document.querySelector("nav.datas").offsetHeight + 8);
      if (window.pageYOffset > topo) window.scrollTo(0, topo);
    }
  }
}

function diaDoEndereco(){
  const h = (location.hash || "").replace("#", "");
  if (h.indexOf("dia-") === 0 && LISTA.indexOf(h.slice(4)) >= 0) return h.slice(4);
  const reg = SLUGS[h];
  if (reg){
    const padrao = diaPadrao(Date.now());
    const x = D.dias.find(function(y){ return y.dia === padrao; });
    if (x && x.reg === reg) return padrao;
    const primeiro = D.dias.find(function(y){ return y.reg === reg; });
    return primeiro ? primeiro.dia : "";
  }
  return "";
}

function contagem(){
  const el = document.getElementById("contagem");
  if (!el) return;
  const t = Date.now();
  if (t < INICIO){
    const dias = Math.ceil((INICIO - t) / 86400000);
    el.textContent = dias === 1 ? "falta 1 dia" : "faltam " + dias + " dias";
  } else if (t < FIM){
    const i = LISTA.indexOf(hojeLocal(t));
    el.textContent = i >= 0 ? "dia " + (i + 1) + " de " + LISTA.length : "em viagem";
  } else {
    el.textContent = "viagem concluída";
  }
}

function tema(){
  const r = document.documentElement;
  const escuro = window.matchMedia("(prefers-color-scheme:dark)").matches;
  const atual = r.getAttribute("data-tema") || (escuro ? "escuro" : "claro");
  const novo = atual === "escuro" ? "claro" : "escuro";
  r.setAttribute("data-tema", novo);
  try { localStorage.setItem("cd-tema", novo); } catch (e) {}
}

/* ---------- cambio (dolar e canadense, cotacao da Wise) ----------
   Mesmo mecanismo do painel de precos que este cartao substitui (decomissionado
   em 26/09/2026): wise.json fica ao lado do index.html, mesma origem, e e
   reescrito de hora em hora pelo LaunchAgent do Mac e a cada 3h pelo workflow
   cotacao-wise, no repositorio precos-zfold8. D.wise traz o valor de quando a
   pagina foi gerada, para quem abre sem rede ou antes do primeiro fetch; dai
   pra frente quem manda e o fetch de mesma origem em buscaCambio(). Nao da pra
   ir na Wise direto do navegador: o endpoint dela responde 200 mas sem
   Access-Control-Allow-Origin. */
function fmtTaxa(v){
  return v.toLocaleString("pt-BR", {minimumFractionDigits: 4, maximumFractionDigits: 4});
}
function faixaCambio(serie){
  if (!serie || serie.length < 2) return "";
  const min = Math.min.apply(null, serie), max = Math.max.apply(null, serie);
  const w = 44, h = 16, n = serie.length, amp = (max - min) || 1;
  const pts = serie.map(function(v, i){
    const x = (i / (n - 1)) * w, y = h - ((v - min) / amp) * h;
    return x.toFixed(1) + "," + y.toFixed(1);
  }).join(" ");
  // dolar em alta e ma noticia para quem vai gastar em dolar na viagem, entao
  // sobe em vermelho (--ru) e cai em verde (--ok), a mesma convencao de bom e
  // ruim que o resto da pagina usa para tempo e estrada.
  const cor = serie[serie.length - 1] >= serie[0] ? "var(--ru)" : "var(--ok)";
  return '<svg class="fx" width="' + w + '" height="' + h + '" viewBox="0 0 ' + w + ' ' + h + '" aria-hidden="true">' +
    '<polyline points="' + pts + '" fill="none" stroke="' + cor + '" stroke-width="1.6" ' +
    'stroke-linecap="round" stroke-linejoin="round"/></svg>';
}
function pintaBRL(usd){
  window.USDBRL = usd;
  document.querySelectorAll(".g-brl").forEach(function(e){
    e.textContent = "cerca de R$ " + Math.round(+e.dataset.usd * usd).toLocaleString("pt-BR")
      + " no câmbio da Wise de hoje";
  });
  if (window.calcFolga) calcFolga();
}
function pintaCambio(w){
  if (w && w.pares && w.pares.USDBRL && w.pares.USDBRL.valor) pintaBRL(w.pares.USDBRL.valor);
  const el = document.getElementById("cambio");
  if (!el || !w) return;
  const pares = w.pares || {};
  const usd = pares.USDBRL, cad = pares.CADBRL;
  if (!usd && !cad){ el.hidden = true; return; }

  function bloco(rot, d){
    if (!d) return "";
    const serie = d.serie || [];
    // miniatura = ultimos 7 dias, de hora em hora (serie "s" do cambio_hist.json,
    // a mesma do botao 7 dias do grafico); sem ela, cai na serie curta do wise.json
    const sem = rot === "Dólar" && window.FXH && window.FXH.series && window.FXH.series.s;
    const faixa = faixaCambio(sem && sem.length > 1 ? sem.map(function(p){ return p[1]; }) : serie);
    let variacao = "";
    const base = serie.length > 1 ? serie[serie.length - 2] : d.anterior;
    if (base){
      const pct = (d.valor / base - 1) * 100;
      const cls = Math.abs(pct) < 0.005 ? "eq" : (pct > 0 ? "up" : "dn");
      const seta = cls === "eq" ? "" : (pct > 0 ? "▲" : "▼");
      variacao = ' <span class="var ' + cls + '">' + seta +
        Math.abs(pct).toLocaleString("pt-BR", {minimumFractionDigits: 2, maximumFractionDigits: 2}) +
        "%</span>";
    }
    const aviso = d.velho ? " Leitura mais recente falhou; valor anterior mantido." : "";
    return '<span class="par fx-abre" role="button" tabindex="0" title="Miniatura: últimos 7 dias. Toque para ver o gráfico do dólar.' + aviso + '">' +
      '<span class="rot">' + rot + '</span>' +
      '<span class="vl">R$ ' + fmtTaxa(d.valor) + '</span>' + variacao + faixa + '</span>';
  }

  const dt = w.atualizado ? new Date(w.atualizado) : null;
  const hora = dt ? dt.toLocaleTimeString("pt-BR", {hour: "2-digit", minute: "2-digit"}) : "";
  el.innerHTML = bloco("Dólar", usd) +
    '<span class="sep"></span>' +
    '<span class="fonte"><a href="https://wise.com/br/currency-converter/usd-to-brl-rate" ' +
    'target="_blank" rel="noopener">Wise</a>' + (hora ? " " + hora : "") + '</span>' +
    '<span class="iph" id="iph"></span>';
  el.hidden = false;
  pintaIphone();
}
/* iPhone (30/11/2026): preco do site da Apple + imposto da loja fisica da cidade do dia */
function pintaIphone(){
  const el = document.getElementById("iph"), I = D.iphone;
  if (!el || !I) return;
  const hoje = hojeViagem();
  const ponto = hoje ? pontoDoDia(hoje) : "";
  const lj = I.lojas[I.loja_do_ponto[ponto] || ""] || null;
  const alvo = lj || I.lojas[I.melhor];
  const usd = I.preco * (1 + alvo.imposto / 100);
  const brl = window.USDBRL ? " · R$ " + Math.round(usd * USDBRL).toLocaleString("pt-BR") : "";
  el.innerHTML = '<span class="rot">' + I.modelo + '</span> <a href="' + alvo.mapa + '" target="_blank" rel="noopener">'
    + (hoje && !lj ? "sem loja aqui · " : "") + alvo.nome + "</a> <b>US$ "
    + Math.round(usd).toLocaleString("pt-BR") + "</b>" + brl;
  el.title = I.fonte + " (" + I.data + "): US$ " + I.preco.toLocaleString("pt-BR") + " + imposto de "
    + alvo.imposto.toLocaleString("pt-BR") + "% em " + alvo.cidade + ". 256 GB branco (Cloud White), desbloqueado. "
    + "Dia 27, na volta de Haleʻiwa, com o carro. Conferir estoque e reservar no site para retirar na loja.";
}
/* ---------- Kilauea (o site proprio foi absorvido aqui em 26/09/2026) ----------
   O monitor do vulcao segue rodando de 5 em 5 min so para o alerta no celular,
   e publica kilauea.json ao lado deste index.html. Buscamos de mesma origem a
   cada carregamento, entao o vulcao fica fresco mesmo entre as rodadas de 2 h.
   Contrato definido por resumo_honeymoon() no monitor.py do kilauea-monitor. */
function INFO_CURVA(){
  const n = ["Chance de haver fonte de lava ativa em cada dia, de dia ou à noite (à noite o brilho é mais bonito), pelo ritmo dos episódios "
    + "(um a cada " + String(D.ritmo_dias || 15).replace(".", ",") + " dias, em média, sem contar a pausa longa "
    + "de ago-out) e pela janela de previsão do HVO. Recalculada a cada hora.",
    "Gráficos do inclinômetro UWD, no cume (USGS, atualizam sozinhos): a linha azul sobe enquanto a câmara de "
    + "magma enche e cai de uma vez quando a fonte de lava começa. Cada queda é um episódio.",
    "Faixa cinza: os dias de vocês na Big Island (28/12 a 03/01). Toque na linha para ver cada dia.",
    "Curva baixa e plana quer dizer que a previsão ainda está longe: o pico aparece quando o HVO "
    + "divulgar uma janela perto da viagem."];
  const info = {t: "Chance de erupção por dia", k: "Kīlauea · previsão", c: "#B42318", g: "curva", n: n,
    l: [["Câmera ao vivo da cratera", "https://www.youtube.com/watch?v=HggWKlZv9yk"]]};
  return JSON.stringify(info).replace(/&/g, "&amp;").replace(/"/g, "&quot;");
}
/* grafico de linha da chance por dia (SVG; uma serie, sem legenda; crosshair ao tocar) */
const CV = {W: 600, H: 260, L: 52, R: 34, T: 30, B: 40};
function cvMax(c){
  return Math.max(10, Math.ceil(Math.max.apply(null, c.map(function(x){ return x[1]; })) / 5) * 5);
}
function desenhaCurva(){
  const c = D.chance_curva || [];
  if (!c.length) return "<p>Sem dados de previsão agora.</p>";
  const W = CV.W, H = CV.H, L = CV.L, Rr = CV.R, T = CV.T, B = CV.B, max = cvMax(c);
  const x = function(i){ return L + (W - L - Rr) * i / Math.max(1, c.length - 1); };
  const y = function(v){ return T + (H - T - B) * (1 - v / max); };
  const br = function(d){ return d.slice(8, 10) + "/" + d.slice(5, 7); };
  let s = '<svg class="curva" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="Chance de erupção por dia">';
  const i0 = c.findIndex(function(p){ return p[0] >= "2026-12-28"; });
  const i1 = c.map(function(p){ return p[0] <= "2027-01-03"; }).lastIndexOf(true);
  if (i0 >= 0 && i1 >= i0){
    s += '<rect class="cv-bi" x="' + (x(i0) - 4) + '" y="' + T + '" width="' + (x(i1) - x(i0) + 8)
       + '" height="' + (H - T - B) + '" rx="4"/>'
       + '<text class="cv-lbl" x="' + ((x(i0) + x(i1)) / 2) + '" y="' + (H - B - 12) + '" text-anchor="middle">Big Island</text>';
  }
  for (let v = 0; v <= max; v += max / 2){
    s += '<line class="cv-grid" x1="' + L + '" x2="' + (W - Rr) + '" y1="' + y(v) + '" y2="' + y(v) + '"/>'
       + '<text class="cv-ax" x="' + (L - 8) + '" y="' + (y(v) + 6) + '" text-anchor="end">' + v + "%</text>";
  }
  c.forEach(function(p, i){
    if (i % 7 === 0)
      s += '<text class="cv-ax" x="' + x(i) + '" y="' + (H - B + 26) + '" text-anchor="middle">' + br(p[0]) + "</text>";
  });
  s += '<path class="cv-linha" d="' + c.map(function(p, i){
    return (i ? "L" : "M") + x(i).toFixed(1) + " " + y(p[1]).toFixed(1); }).join(" ") + '"/>';
  let im = 0;
  c.forEach(function(p, i){ if (p[1] > c[im][1]) im = i; });
  s += '<circle class="cv-pt" cx="' + x(im) + '" cy="' + y(c[im][1]) + '" r="7"/>'
     + '<text class="cv-val" x="' + Math.min(W - 80, Math.max(L + 60, x(im))) + '" y="' + (y(c[im][1]) - 14)
     + '" text-anchor="middle">' + Math.round(c[im][1]) + "% em " + br(c[im][0]) + "</text>";
  s += '<g class="cv-hover" visibility="hidden"><line class="cv-cross" y1="' + T + '" y2="' + (H - B)
     + '"/><circle class="cv-hp" r="8"/></g></svg>'
     + '<p class="cv-tip" aria-live="polite">Toque na linha para ver cada dia.</p>';
  const tsh = Math.floor(Date.now() / 3600000);
  const TILT = "https://volcanoes.usgs.gov/vsc/captures/kilauea/UWD-TILT-";
  s += '<figure class="cv-tilt"><img loading="lazy" src="' + TILT + "3month.png?t=" + tsh
     + '" alt="Inclinômetro UWD, últimos 3 meses"><figcaption>Câmara de magma, últimos 3 meses (USGS). '
     + "Cada queda brusca é um episódio; a próxima vem quando a linha voltar ao nível das anteriores.</figcaption></figure>"
     + '<figure class="cv-tilt"><img loading="lazy" src="' + TILT + "week.png?t=" + tsh
     + '" alt="Inclinômetro UWD, últimos 7 dias"><figcaption>Últimos 7 dias.</figcaption></figure>';
  return s;
}
function ligaCurva(box){
  const svg = box.querySelector("svg.curva");
  if (!svg) return;
  const c = D.chance_curva, W = CV.W, H = CV.H, L = CV.L, Rr = CV.R, T = CV.T, B = CV.B, max = cvMax(c);
  const g = svg.querySelector(".cv-hover"), ln = svg.querySelector(".cv-cross"),
        pt = svg.querySelector(".cv-hp"), tip = box.querySelector(".cv-tip");
  function mostra(ev){
    const r = svg.getBoundingClientRect();
    const cx = ((ev.touches ? ev.touches[0].clientX : ev.clientX) - r.left) * W / r.width;
    const i = Math.max(0, Math.min(c.length - 1, Math.round((cx - L) / (W - L - Rr) * (c.length - 1))));
    const px = L + (W - L - Rr) * i / Math.max(1, c.length - 1);
    const py = T + (H - T - B) * (1 - c[i][1] / max);
    ln.setAttribute("x1", px); ln.setAttribute("x2", px);
    pt.setAttribute("cx", px); pt.setAttribute("cy", py);
    g.setAttribute("visibility", "visible");
    const bi = c[i][0] >= "2026-12-28" && c[i][0] <= "2027-01-03";
    tip.textContent = c[i][0].slice(8, 10) + "/" + c[i][0].slice(5, 7) + ": "
      + c[i][1].toLocaleString("pt-BR") + "% de chance de fonte de lava nesse dia"
      + (bi ? " (vocês na Big Island)" : "");
  }
  svg.addEventListener("pointermove", mostra);
  svg.addEventListener("pointerdown", mostra);
  svg.addEventListener("touchmove", mostra, {passive: true});
}
function pintaKilFaixa(k){
  const el = document.getElementById("kilf");
  if (!el || !k || !k.fase) return;
  const esc = function(s){ const d = document.createElement("span"); d.textContent = s || ""; return d.innerHTML; };
  const ESTADO = {fonte: ["ERUPÇÃO AGORA", "kf-on"], precursor: ["Lava transbordando", "kf-pre"],
                  pausa: ["Em pausa", "kf-off"]};
  const st = ESTADO[k.fase] || [k.titulo || k.fase, "kf-off"];
  let prev = "";
  if (k.fase !== "fonte"){
    const MES = {janeiro:"jan", fevereiro:"fev", "março":"mar", abril:"abr", maio:"mai", junho:"jun",
                 julho:"jul", agosto:"ago", setembro:"set", outubro:"out", novembro:"nov", dezembro:"dez"};
    const m = (k.previsao || "").toLowerCase().match(/(?:entre|de) (\d{1,2})(?: de (janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro))? (?:e|a|até) (\d{1,2}) de (janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)/);
    if (m){
      const m1 = MES[m[2] || m[4]] || "", m2 = MES[m[4]] || "";
      prev = "Próx. " + m[1] + (m1 !== m2 ? " " + m1 : "") + "-" + m[3] + " " + m2;
    } else prev = k.previsao ? "Próx.: sem janela" : "";
  }
  const cam = (k.cameras || [])[0];
  el.innerHTML = '<span class="kf-n" data-info="' + JSON.stringify(D.mirante).replace(/&/g,"&amp;").replace(/"/g,"&quot;") + '" tabindex="0">Kīlauea ›</span><span class="kf-st ' + st[1] + '">' + esc(st[0]) + "</span>"
    + (prev ? '<span class="kf-p">' + esc(prev) + "</span>" : "")
    + (D.chance_bi != null && k.fase !== "fonte" ? '<span class="kf-ch" data-info="' + INFO_CURVA() + '" tabindex="0" title="Probabilidade de haver fonte de lava entre 28/12 e 03/01, pelo ritmo dos episódios e pela janela do HVO">Chance na Big Island: <b>' + D.chance_bi + "%</b></span>" : "")
    + (function(){
        const cn = D.chance_noites || {}, dias = Object.keys(cn).sort();
        if (!dias.length || k.fase === "fonte") return "";
        let melhor = dias[0];
        dias.forEach(function(d){ if (cn[d] > cn[melhor]) melhor = d; });
        return '<span class="kf-ep" data-info="' + INFO_CURVA() + '" tabindex="0">maior chance: <b>' + cn[melhor] + "%</b> em "
          + melhor.slice(8, 10) + "/" + melhor.slice(5, 7) + "</span>";
      })()
    + (cam ? '<a class="kf-live" href="' + esc(cam.url) + '" target="_blank" rel="noopener">▶ Ao vivo</a>' : "");
  el.hidden = false;
}
function pintaKilauea(k){
  pintaKilFaixa(k);
  const el = document.getElementById("kil");
  if (!el || !k || !k.cor) return;
  const esc = function(s){ const d = document.createElement("span"); d.textContent = s || ""; return d.innerHTML; };
  const ativo = k.fase === "fonte";
  const fatos = [];
  fatos.push(["Agora", ativo
    ? "Fonte de lava ativa. E a hora de subir ao mirante."
    : (k.fase === "precursor"
        ? "Lava transbordando (atividade precursora). A fonte costuma vir depois, de horas a dias."
        : "Sem fonte de lava. A cratera vale de dia; o brilho noturno so existe em erupcao.")]);
  if (k.episodio && k.episodio.n){
    const d = function(s){ if(!s) return ""; const p = s.split("-"); return p[2]+"/"+p[1]+"/"+p[0]; };
    const i = d(k.episodio.inicio), f = d(k.episodio.fim);
    fatos.push(["Ultimo episodio", "Episodio " + k.episodio.n
      + (i && f && i !== f ? ", de " + i + " a " + f : (i ? ", em " + i : ""))]);
  }
  /* cartao sempre presente: quando o HVO nao consegue modelar a janela, isso
     e informacao, nao ausencia dela. E ele volta a prever sem avisar. */
  fatos.push(["Proximo episodio", k.previsao
    || "O HVO nao divulgou janela no aviso mais recente."]);
  let h = '<div class="fatos">' + fatos.map(function(x){
    return '<div class="fato"><b>' + esc(x[0]) + "</b>" + esc(x[1]) + "</div>";
  }).join("") + "</div>";
  if (k.sinopse) h += "<p>" + esc(k.sinopse) + "</p>";
  if (k.cameras && k.cameras.length){
    h += '<p class="num">Camera ao vivo:</p><div class="cams">' + k.cameras.map(function(c){
      return '<a href="' + esc(c.url) + '" target="_blank" rel="noopener">' + esc(c.n) + "</a>";
    }).join("") + "</div>";
  }
  /* Inclinometro UWD, no cume. E o grafico que o HVO usa para antecipar o
     proximo episodio: sobe enquanto a camara de magma enche (inflacao) e cai
     de golpe quando a fonte de lava comeca. As imagens sao do proprio USGS e
     se atualizam sozinhas; o ?t de hora em hora evita cache velho sem
     rebaixar a imagem a cada render. */
  const tsh = Math.floor(Date.now() / 3600000);
  const TILT = "https://volcanoes.usgs.gov/vsc/captures/kilauea/UWD-TILT-";
  h += '<p class="num">Inclinometro do cume (UWD), do USGS:</p>'
     + '<figure><img loading="lazy" src="' + TILT + 'week.png?t=' + tsh + '"'
     + ' alt="Inclinacao do cume do Kilauea nos ultimos 7 dias">'
     + '<figcaption>Últimos 7 dias. A linha subindo é a câmara de magma enchendo; '
     + 'a queda brusca é o episódio começando.</figcaption></figure>'
     + '<figure><img loading="lazy" src="' + TILT + '3month.png?t=' + tsh + '"'
     + ' alt="Inclinacao do cume do Kilauea nos ultimos 3 meses">'
     + '<figcaption>Últimos 3 meses. Cada dente da serra é um episódio: dá para ver '
     + 'a que altura a inclinação costuma estar quando a fonte dispara.</figcaption></figure>';
  if (k.foto && k.foto.src){
    h += '<figure><img loading="lazy" src="' + esc(k.foto.src) + '" alt="' + esc(k.foto.cap) + '">'
       + "<figcaption>" + esc(k.foto.cap)
       + (k.foto.ep ? " &middot; episodio " + k.foto.ep : "") + " &middot; USGS</figcaption></figure>";
  }
  const L = k.links || {};
  h += '<p class="num">' + (L.usgs ? '<a href="' + esc(L.usgs) + '" target="_blank" rel="noopener">Boletim do USGS</a> &middot; ' : "")
     + (L.webcams ? '<a href="' + esc(L.webcams) + '" target="_blank" rel="noopener">Todas as webcams</a> &middot; ' : "")
     + (L.parque ? '<a href="' + esc(L.parque) + '" target="_blank" rel="noopener">Condicoes do parque</a>' : "")
     + "</p>";
  h = '<div class="bt-curva" role="button" tabindex="0" data-info="' + INFO_CURVA() + '">Ver a chance de erupção dia a dia (gráfico) ›</div>' + h;
  h = '<div class="bt-mirante" role="button" tabindex="0" data-info="' + JSON.stringify(D.mirante).replace(/&/g,"&amp;").replace(/"/g,"&quot;") + '">Onde ver a erupção: mirante de Uēkahuna no mapa ›</div>' + h;
  el.innerHTML = h;
  el.hidden = false;
}
async function buscaKilauea(){
  try{
    const r = await fetch("kilauea.json?t=" + Date.now(), {cache: "no-store"});
    if (!r.ok) return;
    pintaKilauea(await r.json());
  }catch(e){ /* HTML aberto de disco, ou rede fora: a secao fica so com a cor */ }
}
/* ---------- relogios dos tres fusos da viagem ----------
   Brasilia, Los Angeles e Honolulu. Usamos zona IANA em vez de GMT fixo: a
   California sai do horario de verao no inicio de novembro (GMT-7 vira GMT-8)
   e a viagem e em dezembro; o Havai nunca muda. O rotulo mostra o
   deslocamento real do dia, entao ele se corrige sozinho. */
const FUSOS = [["Brasília", "America/Sao_Paulo"],
               ["Los Angeles", "America/Los_Angeles"],
               ["Honolulu", "Pacific/Honolulu"]];
function gmtDe(tz, agora){
  const s = new Intl.DateTimeFormat("pt-BR", {timeZone: tz, timeZoneName: "longOffset"})
    .formatToParts(agora).find(function(p){ return p.type === "timeZoneName"; });
  return s ? s.value.replace("GMT", "GMT").replace(":00", "") : "";
}
function pintaRelogios(){
  const el = document.getElementById("relogios");
  if (!el) return;
  const agora = new Date();
  const hoje = new Intl.DateTimeFormat("pt-BR", {timeZone: "America/Sao_Paulo",
    day: "2-digit", month: "2-digit"}).format(agora);
  el.innerHTML = FUSOS.map(function(f){
    const hr = new Intl.DateTimeFormat("pt-BR", {timeZone: f[1], hour: "2-digit",
      minute: "2-digit", hour12: false}).format(agora);
    const dia = new Intl.DateTimeFormat("pt-BR", {timeZone: f[1], day: "2-digit",
      month: "2-digit"}).format(agora);
    return '<span class="rel-i"><span class="cid">' + f[0] + '</span>'
      + '<span class="hr">' + hr + '</span>'
      + (dia !== hoje ? '<span class="dia">' + dia + '</span>' : '') + '</span>';
  }).join("");
}
/* Painel do dolar (15/12/2026): toque no bloco do dolar abre o grafico com
   1 dia, 7 dias, 1 mes e 1 ano, como o do Google. Dados de cambio_hist.json,
   gerado pelo monitor a cada rodada a partir do historico da Wise; o app
   guarda a ultima copia para abrir sem internet. */
(function painelDolar(){
  const dlg = document.getElementById("fxd");
  if (!dlg) return;
  const svg = dlg.querySelector("svg"), tip = dlg.querySelector(".fx-tip"), g = dlg.querySelector(".fx-g");
  const usdIn = document.getElementById("fx-usd"), brlIn = document.getElementById("fx-brl");
  const NS = "http://www.w3.org/2000/svg";
  const NOME = {d: "nas últimas 24 horas", s: "nos últimos 7 dias", m: "no último mês", a: "no último ano"};
  let per = "m", pts = [], atual = null;
  function f4(v){ return v.toLocaleString("pt-BR", {minimumFractionDigits: 4, maximumFractionDigits: 4}); }
  function f2(v){ return v.toLocaleString("pt-BR", {minimumFractionDigits: 2, maximumFractionDigits: 2}); }
  function dtLonga(t){
    const d = new Date(t * 1000);
    return per === "d" || per === "s"
      ? d.toLocaleString("pt-BR", {weekday: "short", day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit"})
      : d.toLocaleDateString("pt-BR", {weekday: "short", day: "2-digit", month: "short", year: per === "a" ? "numeric" : undefined});
  }
  function rotX(t){
    const d = new Date(t * 1000);
    if (per === "d") return String(d.getHours()).padStart(2, "0") + "h";
    if (per === "a") return d.toLocaleDateString("pt-BR", {month: "short"}).replace(".", "");
    return d.toLocaleDateString("pt-BR", {day: "2-digit", month: "short"}).replace(".", "");
  }
  function el(n, a, txt){ const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); if (txt != null) e.textContent = txt; return e; }
  function passo(amp){
    const bruto = amp / 4, p10 = Math.pow(10, Math.floor(Math.log10(bruto))), r = bruto / p10;
    return (r <= 1 ? 1 : r <= 2 ? 2 : r <= 2.5 ? 2.5 : r <= 5 ? 5 : 10) * p10;
  }
  let W = 600; const H = 230, L = 44, R = 6, T = 12, B = 24;
  let X, Y;
  function desenha(){
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    tip.hidden = true;
    W = Math.max(280, Math.round(g.clientWidth || 600));
    svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    const H_ = window.FXH, ser = H_ && H_.series && H_.series[per];
    const off = dlg.querySelector(".fx-off");
    if (!ser || ser.length < 2){
      svg.appendChild(el("text", {x: W / 2, y: H / 2, "text-anchor": "middle", fill: "var(--tinta2)", "font-size": 14},
        navigator.onLine ? "Carregando…" : "Sem histórico guardado neste aparelho ainda."));
      return;
    }
    pts = ser;
    const vs = ser.map(p => p[1]), t0 = ser[0][0], t1 = ser[ser.length - 1][0];
    let lo = Math.min.apply(null, vs), hi = Math.max.apply(null, vs);
    const st = passo((hi - lo) || 0.01);
    lo = Math.floor(lo / st) * st; hi = Math.ceil(hi / st) * st; if (hi === lo) hi = lo + st;
    X = t => L + (t - t0) / ((t1 - t0) || 1) * (W - L - R);
    Y = v => T + (hi - v) / (hi - lo) * (H - T - B);
    for (let v = lo; v <= hi + st / 2; v += st){
      svg.appendChild(el("line", {x1: L, x2: W - R, y1: Y(v), y2: Y(v), stroke: "var(--linha)", "stroke-width": 1}));
      svg.appendChild(el("text", {x: L - 6, y: Y(v) + 4, "text-anchor": "end", fill: "var(--tinta2)", "font-size": 12},
        v.toLocaleString("pt-BR", {minimumFractionDigits: st < 0.01 ? 3 : 2, maximumFractionDigits: st < 0.01 ? 3 : 2})));
    }
    const nx = 4;
    for (let i = 0; i <= nx; i++){
      const t = t0 + (t1 - t0) * i / nx;
      svg.appendChild(el("text", {x: X(t), y: H - 6, "text-anchor": i === 0 ? "start" : i === nx ? "end" : "middle",
        fill: "var(--tinta2)", "font-size": 12}, rotX(t)));
    }
    const sobe = vs[vs.length - 1] >= vs[0];
    const cor = sobe ? "var(--ru)" : "var(--ok)";
    const d = ser.map((p, i) => (i ? "L" : "M") + X(p[0]).toFixed(1) + "," + Y(p[1]).toFixed(1)).join("");
    const gid = "fxg" + per;
    const defs = el("defs", {}), lg = el("linearGradient", {id: gid, x1: 0, y1: 0, x2: 0, y2: 1});
    lg.appendChild(el("stop", {offset: 0, "stop-color": cor, "stop-opacity": .28}));
    lg.appendChild(el("stop", {offset: 1, "stop-color": cor, "stop-opacity": 0}));
    defs.appendChild(lg); svg.appendChild(defs);
    svg.appendChild(el("path", {d: d + "L" + X(t1).toFixed(1) + "," + (H - B) + "L" + L + "," + (H - B) + "Z", fill: "url(#" + gid + ")"}));
    svg.appendChild(el("path", {d: d, fill: "none", stroke: cor, "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round"}));
    svg.appendChild(el("line", {class: "fx-cx", x1: 0, x2: 0, y1: T, y2: H - B, stroke: "var(--tinta2)", "stroke-dasharray": "3 3", visibility: "hidden"}));
    svg.appendChild(el("circle", {class: "fx-pt", r: 5, fill: cor, stroke: "var(--cartao)", "stroke-width": 2, visibility: "hidden"}));
    const ult = vs[vs.length - 1], dif = ult - vs[0], pct = dif / vs[0] * 100;
    const cls = Math.abs(pct) < 0.005 ? "eq" : (dif > 0 ? "up" : "dn");
    const fd = dlg.querySelector(".fx-d");
    fd.className = "fx-d " + cls;
    fd.textContent = (cls === "eq" ? "" : (dif > 0 ? "▲ +" : "▼ −")) + f4(Math.abs(dif)) + " (" + f2(Math.abs(pct)) + "%) " + NOME[per];
    const idade = (Date.now() / 1000 - H_.atualizado) / 3600;
    off.hidden = idade < 3;
    off.textContent = "Histórico guardado de " + new Date(H_.atualizado * 1000).toLocaleString("pt-BR",
      {day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit"}) + (navigator.onLine ? "." : ", sem internet agora.");
  }
  function cabeca(){
    const v = window.USDBRL || (pts.length ? pts[pts.length - 1][1] : null);
    atual = v;
    dlg.querySelector(".fx-v").textContent = v ? "R$ " + f4(v) : "R$ –";
    const w = (typeof D !== "undefined" && D.wise) || {};
    dlg.querySelector(".fx-f").textContent = "Cotação intermediária da Wise" +
      (w.atualizado ? " · " + new Date(w.atualizado).toLocaleString("pt-BR", {day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit"}) : "");
    conv("usd");
  }
  function conv(de){
    if (!atual) return;
    if (de === "usd"){ const u = parseFloat(usdIn.value); brlIn.value = isFinite(u) ? (u * atual).toFixed(2) : ""; }
    else { const b = parseFloat(brlIn.value); usdIn.value = isFinite(b) ? (b / atual).toFixed(2) : ""; }
  }
  usdIn.addEventListener("input", () => conv("usd"));
  brlIn.addEventListener("input", () => conv("brl"));
  function mira(ev){
    if (!pts.length || !X) return;
    const r = svg.getBoundingClientRect();
    const x = (ev.clientX - r.left) / r.width * W;
    let i = 0, best = 1e9;
    pts.forEach((p, k) => { const dx = Math.abs(X(p[0]) - x); if (dx < best){ best = dx; i = k; } });
    const p = pts[i], cx = X(p[0]), cy = Y(p[1]);
    const ln = svg.querySelector(".fx-cx"), pt = svg.querySelector(".fx-pt");
    ln.setAttribute("x1", cx); ln.setAttribute("x2", cx); ln.setAttribute("visibility", "visible");
    pt.setAttribute("cx", cx); pt.setAttribute("cy", cy); pt.setAttribute("visibility", "visible");
    tip.innerHTML = "R$ " + f4(p[1]) + "<span>" + dtLonga(p[0]) + "</span>";
    tip.hidden = false;
    const px = cx / W * r.width, half = tip.offsetWidth / 2;
    tip.style.left = Math.max(half, Math.min(r.width - half, px)) + "px";
  }
  function some(){ tip.hidden = true; const a = svg.querySelector(".fx-cx"), b = svg.querySelector(".fx-pt");
    if (a) a.setAttribute("visibility", "hidden"); if (b) b.setAttribute("visibility", "hidden"); }
  g.addEventListener("pointermove", mira);
  g.addEventListener("pointerdown", mira);
  g.addEventListener("pointerleave", some);
  dlg.querySelectorAll(".fx-ab button").forEach(b => b.addEventListener("click", function(){
    per = b.dataset.p;
    dlg.querySelectorAll(".fx-ab button").forEach(x => x.setAttribute("aria-pressed", x === b ? "true" : "false"));
    desenha(); cabeca();
  }));
  dlg.querySelector(".fx-x").addEventListener("click", () => dlg.close());
  dlg.addEventListener("click", e => { if (e.target === dlg) dlg.close(); });
  function abre(){
    if (!dlg.open) dlg.showModal();
    desenha(); cabeca();
    fetch("cambio_hist.json?t=" + Date.now()).then(r => r.ok ? r.json() : null)
      .then(h => { if (h && h.series){ window.FXH = h; desenha(); cabeca(); } }).catch(function(){});
  }
  document.addEventListener("click", function(e){
    if (e.target.closest && e.target.closest(".fx-abre")) abre();
  });
  document.addEventListener("keydown", function(e){
    if ((e.key === "Enter" || e.key === " ") && e.target.classList && e.target.classList.contains("fx-abre")){ e.preventDefault(); abre(); }
  });
})();

async function buscaCambio(){
  try{
    const r = await fetch("wise.json?t=" + Date.now(), {cache: "no-store"});
    if (!r.ok) return;
    const w = await r.json();
    if (w && w.pares) pintaCambio(w);
    fetch("cambio_hist.json?t=" + Date.now()).then(function(r){ return r.ok ? r.json() : null; })
      .then(function(h){ if (h && h.series){ window.FXH = h; pintaCambio(w); } }).catch(function(){});
  }catch(e){ /* HTML aberto de disco, ou rede fora: fica o valor embutido */ }
}

(function inicia(){
  document.querySelectorAll("a.d").forEach(function(b){
    b.addEventListener("click", function(ev){
      ev.preventDefault();
      selecionaDia(b.dataset.dia, "toque");
    });
  });
  document.querySelectorAll("button.reg").forEach(function(b){
    b.addEventListener("click", function(){ mostraRegiao(b.dataset.reg); });
  });
  document.querySelectorAll(".aba").forEach(function(b){
    b.addEventListener("click", function(){ abre(b.dataset.p); });
  });
  document.querySelectorAll("details.sec-grade").forEach(function(det){
    det.addEventListener("toggle", function(){ if (det.open) iniciaGrade(det.dataset.reg); });
  });
  /* mapa do trajeto: a imagem so e baixada quando alguem abre */
  document.querySelectorAll("details.mapa-dia").forEach(function(det){
    det.addEventListener("toggle", function(){
      const img = det.querySelector("img[data-src]");
      if (det.open && img){ img.src = img.dataset.src; img.removeAttribute("data-src"); }
    });
  });
  const bt = document.getElementById("bt-tema");
  if (bt) bt.addEventListener("click", tema);

  selecionaDia(diaDoEndereco() || diaPadrao(Date.now()), "inicio");
  window.addEventListener("hashchange", function(){
    const d = diaDoEndereco();
    if (d && d !== diaAtual) selecionaDia(d, "endereco");
  });
  /* aba reaberta de manha: sem dia escolhido na URL, volta para o dia de hoje */
  document.addEventListener("visibilitychange", function(){
    if (document.visibilityState !== "visible") return;
    contagem();
    if (!diaDoEndereco()){
      const d = diaPadrao(Date.now());
      if (d !== diaAtual) selecionaDia(d, "inicio");
    }
  });
  contagem();
  setInterval(contagem, 60000);

  pintaRelogios();
  setInterval(pintaRelogios, 1000);
  pintaCambio(D.wise);
  buscaCambio();
  pintaKilauea(D.kilauea);
  buscaKilauea();
})();
"""


VER = {
    "bom":     ("ok", "f-ok", "pode ir"),
    "atencao": ("at", "f-at", "com ressalva"),
    "ruim":    ("ru", "f-ru", "não vá"),
    "espera":  ("es", "f-es", "regra armada"),
}
DICA_VER = {"bom": ("pode ir", "podem ir"), "atencao": ("com ressalva", "com ressalva"),
            "ruim": ("não vá", "não vá"), "espera": ("regra armada", "regras armadas")}
NOME_REG = {"go": "Brasil", "ca": "Golden Coast", "oahu": "Oʻahu", "bi": "Hawaiʻi"}
SLUG_REG = {"go": "brasil", "ca": "golden-coast", "oahu": "oahu", "bi": "hawaii"}
SEMANA = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira",
          "sábado", "domingo"]
SEMANA_CURTA = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]
# Dias que so tem missa, sem etapa no roteiro: o titulo do cartao sai daqui.
TITULO_SEM_ETAPA = {"2026-12-20": "Embarque em Brasília", "2027-01-06": "Voo de volta"}

LEGENDA_VENTO = [("até 9", "#AADFF2"), ("12", "#82D2E9"), ("15", "#84D6A6"),
                 ("18", "#BBDE6B"), ("21", "#ECD84B"), ("25", "#F2A93B"),
                 ("30", "#E8703A"), ("35+", "#D8402C")]


def _e(t):
    return _h.escape(str(t))


def _br(dia):
    return dia[8:10] + "/" + dia[5:7]


def _gmaps_rota(q):
    """Abre o Google Maps tracando a rota de onde a pessoa esta ate o lugar
    (sem origin, o Maps usa a localizacao atual do celular)."""
    from urllib.parse import quote
    return "https://www.google.com/maps/dir/?api=1&destination=" + quote(q)


def _link(href, texto, cls="bt-mapa", rotulo=""):
    return ('<a class="' + cls + '" href="' + _e(href) + '" target="_blank" rel="noopener"'
            + (' aria-label="' + _e(rotulo) + '"' if rotulo else "") + ">" + texto + "</a>")


# ---------------------------------------------------------------- ficha ao tocar (30/11/2026)

import json as _json
import unicodedata as _ud
import _fotos
import _escolhas
import _itinerario

# palavra-chave no nome do lugar -> artigo da Wikipedia (em ingles) com a foto
WIKI = [
    ("el matador", "El Matador State Beach"), ("monarch butterfly", "Pismo Beach Monarch Butterfly Grove"),
    ("pismo", "Pismo Beach, California"), ("santa barbara", "Santa Barbara, California"),
    ("aquarium", "Monterey Bay Aquarium"),
    ("cannery row", "Cannery Row"), ("17-mile", "17-Mile Drive"), ("point lobos", "Point Lobos"),
    ("bixby", "Bixby Creek Bridge"), 
    ("salinas", "Salinas Valley"), ("paso robles", "Paso Robles, California"),
    ("buellton", "Buellton, California"), ("solvang", "Solvang, California"),
    ("ventura", "Ventura, California"), ("diamond head", "Diamond Head, Hawaii"),
    ("arizona", "USS Arizona Memorial"), ("hanauma", "Hanauma Bay"),
    ("makapu", "Makapuʻu Point"), ("waimanalo", "Waimānalo Beach"), ("lanikai", "Lanikai Beach"),
    ("kualoa", "Kualoa Ranch"), ("sunset beach", "Sunset Beach, Hawaii"),
    ("haleiwa", "Haleʻiwa, Hawaii"), ("waikiki", "Waikiki"),
    ("crater rim", "Halemaʻumaʻu"), ("nahuku", "Thurston Lava Tube"),
    ("chain of craters", "Chain of Craters Road"), ("parque", "Hawaiʻi Volcanoes National Park"),
    ("botanical", "Hawaii Tropical Botanical Garden"), ("bioreserve", "Hawaii Tropical Botanical Garden"),
    ("akaka", "Akaka Falls State Park"), ("waipi", "Waipiʻo Valley"), ("waimea", "Waimea, Hawaii County, Hawaii"),
    ("vis", "Onizuka Center for International Astronomy"), ("summit", "Mauna Kea Observatories"),
    ("cume", "Mauna Kea"), ("estrelas", "Mauna Kea"), ("punalu", "Punaluʻu Beach"),
    ("ka lae", "Ka Lae"), ("kona coast", "Kona District, Hawaii"),
    ("kailua-kona", "Kailua-Kona, Hawaii"), 
    ("grand central", "Grand Central Market"), 
    ("kilauea", "Kīlauea"), ("pearl harbor", "Pearl Harbor National Memorial"),
]
WIKI_IGREJA = {
    "sancarlos": "Royal Presidio Chapel", "carmel": "Mission San Carlos Borromeo de Carmelo",
    "catedralhnl": "Cathedral Basilica of Our Lady of Peace", "augustine": "St. Augustine by the Sea Church",
    "olacatedral": "Cathedral of Our Lady of the Angels",
}
ICAO = {"AA": "AAL", "UA": "UAL", "CM": "CMP", "AS": "ASA"}


def _sa(t):
    t = _ud.normalize("NFD", str(t).lower())
    return "".join(c for c in t if _ud.category(c) != "Mn").replace("ʻ", "").replace("'", "")


def _wiki_de(*textos):
    alvo = " " + _sa(" ".join(t for t in textos if t)) + " "
    for chave, titulo in WIKI:
        if (" " + chave + " ") in alvo if chave == "vis" else chave in alvo:
            return titulo
    return ""


def _info(**kw):
    """Atributo data-info: o JS abre a ficha (foto, mapa, notas, links) ao tocar."""
    d = {k: v for k, v in kw.items() if v}
    return ' data-info="' + _e(_json.dumps(d, ensure_ascii=False)) + '" tabindex="0"'


# ---------------------------------------------------------------- dias

def _dias(d):
    """Lista de dias da viagem: uniao das datas das etapas e das missas.
    'reg' e onde o dia comeca (a regiao da missa, que e o mais importante do
    dia); 'reg2' e onde ele termina, que e onde o dia seguinte comeca."""
    etapa = {e["dia"]: e for e in d["etapas"]}
    missas = {}
    for m in d["missas"]:
        missas.setdefault(m["dia"], []).append(m)
    perna = {p["dia"]: p for p in d["roteiro"]}
    out = []
    for dia in sorted(set(etapa) | set(missas)):
        ms = missas.get(dia, [])
        prim = next((m for m in ms if m.get("badge") != "opcional"), ms[0] if ms else None)
        reg = prim["regiao"] if prim else etapa[dia]["regiao"]
        out.append({"dia": dia, "reg": reg, "etapa": etapa.get(dia), "missas": ms,
                    "prim": prim, "perna": perna.get(dia)})
    for i, x in enumerate(out):
        x["reg2"] = out[i + 1]["reg"] if i + 1 < len(out) else x["reg"]
    return out


def _faixa(dias):
    grupos = []
    for x in dias:
        if not grupos or grupos[-1][0] != x["reg"]:
            grupos.append((x["reg"], []))
        grupos[-1][1].append(x)
    h = []
    for reg, xs in grupos:
        h.append('<div class="grupo r-' + reg + '"><span class="g-nome">' + _e(NOME_REG[reg])
                 + '</span><div class="g-dias">')
        for x in xs:
            wd = date.fromisoformat(x["dia"]).weekday()
            rot = (SEMANA[wd] + ", " + _br(x["dia"]) + "/" + x["dia"][:4] + ", "
                   + NOME_REG[x["reg"]]
                   + ("" if x["reg2"] == x["reg"] else " a " + NOME_REG[x["reg2"]]))
            h.append('<a class="d" href="#dia-' + x["dia"] + '" data-dia="' + x["dia"]
                     + '" style="--c1:var(--r-' + x["reg"] + ');--c2:var(--r-' + x["reg2"] + ')"'
                     + ' aria-label="' + _e(rot) + '"><small data-sem="' + SEMANA_CURTA[wd] + '">'
                     + SEMANA_CURTA[wd] + "</small><b>" + x["dia"][8:10] + "</b></a>")
        h.append("</div></div>")
    return "".join(h)


# ---------------------------------------------------------------- cartao

def _horarios_igrejas(chaves, igrejas):
    usadas = []
    for k in chaves:
        if k not in usadas:
            usadas.append(k)
    if not usadas:
        return ""
    return ("<h4>Horários de cada igreja</h4><ul>"
            + "".join("<li><b>" + _e(igrejas[k]["nome"]) + ":</b> " + _e(igrejas[k]["horarios"])
                      + '. <a href="' + _e(igrejas[k]["fonte"]) + '" target="_blank" rel="noopener">'
                      "site da paróquia</a></li>" for k in usadas)
            + "</ul>")


def _op(hora, ig, nota=""):
    return ('<li class="op"><div class="op-txt"><span class="op-h">' + _e(hora) + "</span>"
            '<span class="op-n">' + _e(ig["nome"]) + '</span><span class="op-l">' + _e(ig["lugar"])
            + "</span>" + ('<span class="op-nota">' + _e(nota) + "</span>" if nota else "")
            + "</div>" + _link(_gmaps_rota(ig["busca"]), "Rota", rotulo="Rota até " + ig["nome"])
            + "</li>")


def _bloco_missa(x, igrejas):
    m = x["prim"]
    if not m:
        return ""
    extras = [o for o in x["missas"] if o is not m]
    tags = '<span class="lit">' + _e(m["liturgia"]) + "</span>"
    if m.get("preceito"):
        tags += '<span class="tag t-prec">preceito</span>'
    if m.get("badge"):
        tags += '<span class="tag">' + _e(m["badge"]) + "</span>"
    if m.get("confirmar"):
        tags += '<span class="tag">confirmar em dezembro</span>'
    h = ['<section class="bl bl-missa"><div class="rot-linha"><h3 class="rot">Missa</h3>'
         + tags + "</div>"]
    info = []
    chaves = []

    if m.get("rec"):
        r = m["rec"]
        ig = igrejas[r["igreja"]]
        chaves.append(r["igreja"])
        h.append('<div class="missa"><span class="hora">' + _e(r["hora"]) + '</span>'
                 '<div class="onde"><b>' + _e(ig["nome"]) + "</b><span>" + _e(ig["lugar"])
                 + "</span></div>" + _link(_gmaps_rota(ig["busca"]), "Rota",
                                           rotulo="Rota até " + ig["nome"]) + "</div>")
        if m.get("aviso"):
            h.append('<p class="sem aviso-missa">' + _e(m["aviso"]) + "</p>")
        info.append("<p>" + _e(r["dist"][:1].upper() + r["dist"][1:]) + ". " + _e(r["porque"]) + "</p>")
        if m.get("sem"):
            info.append("<p>" + _e(m["sem"]) + "</p>")
        if m.get("alts"):
            info.append('<h4>Outras possíveis</h4><ul class="opcoes">'
                        + "".join(_op(a["hora"], igrejas[a["igreja"]], a["nota"]) for a in m["alts"])
                        + "</ul>")
            chaves += [a["igreja"] for a in m["alts"]]
    else:
        if m.get("sem"):
            frase = m["sem"].split(". ")[0].rstrip(".") + "."
            h.append('<p class="sem">' + _e(frase) + "</p>")
            info.append("<p>" + _e(m["sem"]) + "</p>")
        if m.get("alts"):
            h.append('<ul class="opcoes">'
                     + "".join(_op(a["hora"], igrejas[a["igreja"]]) for a in m["alts"]) + "</ul>")
            info.append("<ul>" + "".join("<li><b>" + _e(a["hora"]) + ", "
                                         + _e(igrejas[a["igreja"]]["nome"]) + ":</b> " + _e(a["nota"])
                                         + "</li>" for a in m["alts"]) + "</ul>")
            chaves += [a["igreja"] for a in m["alts"]]
    if m.get("descartadas"):
        info.append('<p class="fraco">' + _e(m["descartadas"]) + "</p>")

    for o in extras:
        rot = (o.get("badge") or "também").capitalize() + ": " + o["liturgia"]
        h.append('<p class="extra-rot">' + _e(rot) + "</p>")
        itens = ([(o["rec"]["hora"], o["rec"]["igreja"], "")] if o.get("rec") else []) \
            + [(a["hora"], a["igreja"], "") for a in o.get("alts", [])]
        h.append('<ul class="opcoes">' + "".join(_op(hr, igrejas[k]) for hr, k, _ in itens) + "</ul>")
        info.append("<h4>" + _e(rot) + "</h4>")
        if o.get("sem"):
            info.append("<p>" + _e(o["sem"]) + "</p>")
        if o.get("rec") and o["rec"].get("porque"):
            info.append("<p>" + _e(o["rec"]["porque"]) + "</p>")
        if o.get("aviso"):
            h.append('<p class="sem aviso-missa">' + _e(o["aviso"]) + "</p>")
        notas = [(a["hora"], a["igreja"], a["nota"]) for a in o.get("alts", [])]
        if notas:
            info.append("<ul>" + "".join("<li><b>" + _e(hr) + ", " + _e(igrejas[k]["nome"]) + ":</b> "
                                         + _e(n) + "</li>" for hr, k, n in notas) + "</ul>")
        chaves += [k for _, k, _ in itens]

    info.append(_horarios_igrejas(chaves, igrejas))
    resumo = ("Por que esta, e outras missas" if m.get("rec") and m.get("alts") else
              "Por que esta" if m.get("rec") else "Como escolher")
    h.append('<details class="mais-info"><summary>' + resumo + '</summary><div class="info">'
             + "".join(info) + "</div></details></section>")
    return "".join(h)


def _opc_parada(hora, nome, wiki, src, texto):
    img = ""
    if src:
        img = '<img class="opc-f" loading="lazy" alt="' + _e(nome) + '" src="' + _e(src) + '">'
    elif wiki:
        img = '<img class="opc-f" hidden alt="' + _e(nome) + '" data-w="' + _e(wiki) + '">'
    return ('<li>' + img + '<div class="opc-p"><span class="h">' + _e(hora) + "</span><b>"
            + _e(nome) + "</b></div><p>" + _e(texto) + "</p></li>")


def _opcoes(o):
    """Duas versoes do dia para o casal escolher, com foto e descricao de cada parada."""
    if not o:
        return ""
    h = ['<details class="opc"><summary class="opc-t">' + _e(o["titulo"])
         + '</summary><p class="opc-i">' + _e(o["intro"]) + '</p><div class="opc-g">']
    for c in o["lista"]:
        h.append('<article class="opc-c"><h4>' + _e(c["nome"]) + '</h4><p class="opc-r">'
                 + _e(c["resumo"]) + '</p><ol>')
        for hora, nome, wiki, texto, *src in c["paradas"]:
            h.append(_opc_parada(hora, nome, wiki, src[0] if src else "", texto))
        h.append('</ol><p class="opc-gp"><b>Ganha:</b> ' + _e(c["ganha"]) + '</p>'
                 '<p class="opc-gp"><b>Fica de fora:</b> ' + _e(c["perde"]) + "</p></article>")
    h.append('</div><article class="opc-c opc-com"><h4>' + _e(o["comum_titulo"]) + "</h4><ol>")
    for hora, nome, wiki, rest, texto in o["comum"]:
        src = rest if rest.startswith("http") else _fotos.RESTAURANTES.get(rest, "")
        h.append(_opc_parada(hora, nome, wiki, src, texto))
    h.append("</ol></article>")
    if o.get("avisos"):
        h.append('<ul class="opc-av">' + "".join("<li>" + _e(a) + "</li>" for a in o["avisos"])
                 + "</ul>")
    h.append('<p class="opc-cred">Fotos: Wikipedia e Wikimedia Commons</p></details>')
    return "".join(h)


def _bloco_o_dia(x):
    p, e = x["perna"], x["etapa"]
    if p:
        return ""          # o hora a hora subiu para _bloco_horas
    if p:
        h = ['<section class="bl bl-dia"><div class="rot-linha"><h3 class="rot">O dia</h3></div>',
             '<p class="dia-cab2">' + _e(p["cabecalho"][:1].upper() + p["cabecalho"][1:]) + "</p>",
             '<ol class="horas">']
        dest = p.get("destinos", {})
        for hora, oque, como, dur in p["trechos"]:
            info = _info(t=oque, k="Roteiro", c="#2F6FD6", h=hora, s=dur.strip(" —-"),
                         n=[como], q=dest.get(hora, ""), w=_wiki_de(oque, dest.get(hora, "")))
            if "Crater Rim" in oque or "episódio ativo" in oque:
                info = _info_mirante()
            h.append('<li class="hp"' + info + '><span class="h">' + _e(hora) + "</span><span>"
                     + _e(oque) + _snk(oque) + '</span><span class="sig">›</span></li>')
        h.append('</ol><details class="mais-info"><summary>Como ir e observações</summary>'
                 '<div class="info"><ol class="trechos">')
        for hora, oque, como, dur in p["trechos"]:
            dur_ok = dur.strip() not in ("", "—", "-")
            h.append('<li><span class="h">' + _e(hora) + "</span><div><b>" + _e(oque) + _snk(oque) + "</b>"
                     '<span class="como">' + _e(como) + "</span>"
                     + ('<span class="dur">' + _e(dur) + "</span>" if dur_ok else "") + "</div></li>")
        h.append("</ol>")
        if p.get("notas"):
            h.append("<h4>Observações</h4><ul>" + "".join("<li>" + _e(n) + "</li>" for n in p["notas"])
                     + "</ul>")
        h.append("</div></details></section>")
        return "".join(h)
    if e:
        return ('<section class="bl bl-dia"><div class="rot-linha"><h3 class="rot">O dia</h3></div>'
                '<p class="resumo">' + _e(e["resumo"]) + "</p></section>")
    return ""


def _snk(oque):
    """Etiqueta de snorkel nos trechos (25/12/2026): todo trecho de snorkel leva o selo."""
    o = oque.lower()
    return ' <span class="tag-snk">snorkel</span>' if ("snorkel" in o and not o.startswith("alugar")) else ""


def _bloco_mar(dia):
    """Aviso do mar para os snorkels do dia, avaliado na noite anterior (_mar.py)."""
    import _mar
    m = _mar.MAR.get(dia)
    if not m:
        return ""
    rot = {"bom": "Mar bom", "atencao": "Mar com atenção", "ruim": "Mar ruim"}[m["nivel"]]
    return ('<div class="mar-av mar-' + m["nivel"] + '"><b>' + rot + " para o snorkel.</b> "
            + _e(m["texto"]) + '<span class="mar-q">Previsão avaliada em ' + _e(m["avaliado"])
            + ".</span></div>")


def _bloco_horas(x):
    """Hora a hora logo abaixo do resumo (17/12/2026): antes ficava dois toques abaixo."""
    p = x["perna"]
    if not p:
        return ""
    dest = p.get("destinos", {})
    h = [_bloco_mar(x["dia"]), '<details class="dia-mais horas-d"' + (" open" if p.get("troca") else "")
         + "><summary>Hora a hora" + (" (novo)" if p.get("troca") else "") + "</summary>",
         '<p class="dia-cab2">' + _e(p["cabecalho"][:1].upper() + p["cabecalho"][1:]) + "</p>",
         '<ol class="trechos">']
    for hora, oque, como, dur in p["trechos"]:
        info = _info(t=oque, k="Roteiro", c="#2F6FD6", h=hora, s=dur.strip(" —-"),
                     n=[como], q=dest.get(hora, ""), w=_wiki_de(oque, dest.get(hora, "")))
        if "Crater Rim" in oque or "episódio ativo" in oque:
            info = _info_mirante()
        dur_ok = dur.strip() not in ("", "—", "-")
        h.append("<li" + info + '><span class="h">' + _e(hora) + "</span><div><b>" + _e(oque) + _snk(oque) + "</b>"
                 '<span class="como">' + _e(como) + "</span>"
                 + ('<span class="dur">' + _e(dur) + "</span>" if dur_ok else "") + "</div></li>")
    h.append("</ol>")
    if p.get("notas"):
        h.append('<h4>Observações</h4><ul class="obs">'
                 + "".join("<li>" + _e(n) + "</li>" for n in p["notas"]) + "</ul>")
    return "".join(h) + "</details>"


ORDEM_REF = {"Café da manhã": 0, "Café": 0, "Almoço": 1, "Lanche": 2, "Jantar": 3}


def _item_mesa(r):
    preco = ("incluído" if not r["preco"] else "cerca de US$ " + str(r["preco"]) + " para os dois")
    selos = (('<span class="sel s-res">Reservado' + (" · " + _e(r["hora"]) if r["hora"] else "")
              + "</span>") if r.get("reserva") else
             ('<span class="sel s-plano">Decidido</span>' if r["plano"] else ""))
    selos += '<span class="sel s-bom">O bom da cidade</span>' if r.get("bom") else ""
    pode, n_troca, merc, l_troca = __import__("_mercado").troca(r)
    if pode:
        selos += '<span class="sel s-troca">Pode trocar' + ((" · economia pequena" if merc.get("p") else " · mercado") if merc else "") + "</span>"
    rota = (_link(_gmaps_rota(r["busca"]), "Rota", cls="it-rota", rotulo="Rota até " + r["nome"])
            if r["preco"] else "")
    cardapio = (_link(r["menu"], "Ver cardápio" + (" com preços" if r.get("menu_preco") else ""),
                      cls="it-menu", rotulo="Cardápio de " + r["nome"]) if r.get("menu") else "")
    info = _info(t=r["nome"], k=r["ref"] + (" · reservado" if r.get("reserva") else ""),
                 c="#C2417A", h=r["hora"], s=r["onde"] + " · " + preco,
                 n=([("O que pedir: " + r["pedir"])] if r.get("pedir") else [])
                 + [x for x in (r.get("reserva"), r["nota"], r.get("preco_nota")) if x]
                 + (["O melhor da cidade sem ser caro."] if r.get("bom") else []) + n_troca,
                 q=r["busca"] if r["preco"] else "", f=_fotos.RESTAURANTES.get(r["nome"], ""),
                 v=__import__("_agenda").COMPROVANTE.get(("mesa", {"Aha ʻAina, réveillon no PIKO":
                   "PIKO, réveillon"}.get(r["nome"], r["nome"]), ""), ""),
                 l=([["Cardápio" + (" com preços" if r.get("menu_preco") else ""), r["menu"]]]
                    if r.get("menu") else [])
                 + [["Rota até " + a, _gmaps_rota(b)] for a, b in l_troca], m=merc)
    return ('<li class="ref"' + info + '><span class="ref-q">' + _e(r["ref"]) + "</span>"
            '<div class="ref-t"><b>' + _e(r["nome"]) + "</b>" + selos
            + '<span class="ref-l">' + _e(r["onde"]) + " · " + preco + "</span>"
            + ('<span class="ref-pedir"><b>O que pedir:</b> ' + _e(r["pedir"]) + "</span>"
               if r.get("pedir") else "")
            + ('<span class="ref-res">' + _e(r["reserva"]) + "</span>" if r.get("reserva") else "")
            + ('<span class="ref-n">' + _e(r["nota"]) + "</span>" if r["nota"] else "")
            + ('<span class="ref-n">' + _e(r["preco_nota"]) + "</span>" if r.get("preco_nota") else "")
            + cardapio + "</div>" + rota + "</li>")


def _bloco_mesa(x, d):
    rs = [r for r in d.get("refeicoes", []) if r["dia"] == x["dia"]]
    if not rs:
        return ""
    rs.sort(key=lambda r: ORDEM_REF.get(r["ref"], 9))
    return ('<section class="comer"><h3>Onde comer</h3><ul>'
            + "".join(_item_mesa(r) for r in rs) + "</ul></section>")


def _item_reserva(r, com_dia=True):
    para = ("para " + _br(r["dia"]) + " · " if com_dia else "")
    return ('<li class="op"><div class="op-txt"><span class="op-n">' + _e(r["nome"]) + "</span>"
            '<span class="op-l">' + para + _e(r["quando"]) + "</span>"
            '<span class="op-nota">' + _e(r["nota"]) + "</span></div>"
            + _link(r["url"], "Reservar", rotulo="Reservar " + r["nome"]) + "</li>")


def _bloco_reservar(x, d):
    """Dentro do cartao do dia: o que precisa de reserva naquele dia."""
    rs = [r for r in d.get("reservas", []) if r["dia"] == x["dia"]]
    if not rs:
        return ""
    return ('<section class="bl bl-reservar"><div class="rot-linha"><h3 class="rot">Reservar</h3>'
            '<span class="tag t-prazo">com data marcada</span></div><ul class="opcoes">'
            + "".join(_item_reserva(r, com_dia=False) for r in rs) + "</ul></section>")


def _bloco_reservas(d):
    """No alto da pagina: todas as reservas com prazo, na ordem em que vencem."""
    hoje = date.today().isoformat()
    rs = [r for r in d.get("reservas", []) if r["dia"] >= hoje]
    if not rs:
        return ""
    rs.sort(key=lambda r: (r["abre"] or "", r["dia"]))
    ja = sum(1 for r in rs if (r["abre"] or "") <= hoje)
    resumo = "Reservas com prazo (" + str(len(rs)) + ")"
    if ja:
        resumo += " · " + str(ja) + (" já pode ser feita" if ja == 1 else " já podem ser feitas")
    return ('<details class="reservas"' + (" open" if ja else "") + "><summary>" + resumo
            + '</summary><ul class="opcoes">' + "".join(_item_reserva(r) for r in rs)
            + "</ul></details>")


def _bloco_hotel(x, d):
    ht = d.get("hoteis", {}).get(x["dia"])
    if not ht:
        return ""
    nome, busca = ht
    return ('<section class="bl bl-hotel"><div class="missa"><div class="onde"><span>Hotel da noite'
            "</span><b>" + _e(nome) + "</b></div>"
            + _link(_gmaps_rota(busca), "Rota", rotulo="Rota até " + nome) + "</div></section>")


def _bloco_tempo(x, d):
    e = x["etapa"]
    if not e:
        return ""
    ponto = d["por_id"].get(e["pontos"][-1])
    pv = d["prev_por_dia"].get(x["dia"])
    if pv:
        partes = ["máx <b>" + str(round(pv["tmax"])) + "°</b>",
                  "mín " + str(round(pv["tmin"])) + "°",
                  "chuva <b>" + str(round(pv["prob"])) + "%</b>"
                  + (" (" + f'{pv["mm"]:.1f}'.replace(".", ",") + " mm)" if pv["mm"] >= 0.1 else "")]
        if pv.get("rajada") and pv["rajada"] >= 25:
            partes.append("rajada " + str(round(pv["rajada"])) + " nós")
        sol = (pv.get("sol") or "").split(" / ")[-1]
        if sol:
            partes.append("pôr do sol " + _e(sol))
        selo = '<span class="selo s-prev">previsão</span>'
    elif ponto:
        n = ponto["normal"]
        partes = ["máx <b>" + str(round(n["tmax"])) + "°</b>",
                  "mín " + str(round(n["tmin"])) + "°",
                  "chuva em " + str(n["pct"]) + "% dos dias"]
        if ponto.get("por_do_sol"):
            partes.append("pôr do sol " + _e(ponto["por_do_sol"]))
        selo = '<span class="selo s-clim">climatologia</span>'
    else:
        return ""
    lugar = ('<span class="lit">' + _e(ponto["nome"]) + "</span>") if ponto else ""
    return ('<section class="bl bl-tempo"><div class="rot-linha"><h3 class="rot">Tempo</h3>'
            + lugar + selo + '</div><p class="tempo">'
            + "".join("<span>" + p + "</span>" for p in partes) + "</p></section>")


def _bloco_atencao(x, d):
    dia = x["dia"]
    regs = {x["reg"], x["reg2"]}
    if x["etapa"]:
        regs.add(x["etapa"]["regiao"])
    itens = []
    for dec in d["decisoes"]:
        if dec["dia"] == dia and dec["veredito"] in ("ruim", "atencao"):
            cls, faixa, rotulo = VER[dec["veredito"]]
            itens.append('<li class="v-' + cls + '"><span class="faixa ' + faixa + '">' + rotulo
                         + "</span><b>" + _e(dec["titulo"]) + ".</b> " + _e(dec["motivo"]) + "</li>")
    for a in d["alertas"]:
        fim = (a.get("fim") or "")[:10]
        if not regs & set(a.get("regioes", [])) or (fim and fim < dia):
            continue
        # o mapa diz em que dias o trajeto cruza a area ("em 22/12 e 24/12"): fora deles, nao e do dia
        datas = _re.findall(r"\b\d{2}/\d{2}\b(?!/)", a.get("efeito") or "")
        if datas and _br(dia) not in datas:
            continue
        grave = a.get("severidade") in ("Severe", "Extreme")
        itens.append('<li class="v-' + ("ru" if grave else "at") + '"><span class="faixa f-'
                     + ("ru" if grave else "at") + '">aviso</span><b>' + _e(a["evento"]) + ".</b> "
                     + _e(a.get("efeito") or a.get("onde") or "") + "</li>")
    if not itens:
        return ""
    return ('<section class="bl bl-atencao"><div class="rot-linha"><h3 class="rot">Atenção</h3></div>'
            '<ul class="atencao">' + "".join(itens) + "</ul></section>")


def _bloco_links(x):
    p = x["perna"]
    if not p or not (p.get("mapa_link") or p.get("mapa_url")):
        return ""
    h = ['<div class="bl links">']
    if p.get("mapa_link"):
        h.append(_link(p["mapa_link"], "Trajeto no Google Maps", cls="bt"))
    if p.get("mapa_url"):
        h.append('<details class="mapa-dia"><summary>Mapa</summary><img data-src="' + _e(p["mapa_url"])
                 + '" alt="Mapa do trajeto de ' + _br(x["dia"]) + '" width="1200" height="900"></details>')
    h.append("</div>")
    return "".join(h)


# ---------------------------------------------------------------- layout 2 (30/11/2026)
# Pedido: "mais clean, parecida com o app Meu Agente". Cada dia vira uma faixa
# de data e uma pilha de cartoes (voo, carro, hotel, ingresso, mesa, missa);
# o que era o cartao inteiro antes fica recolhido em "Detalhes do dia".

MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
         "setembro", "outubro", "novembro", "dezembro"]

# Icones do tempo, 64x64, os mesmos no Python (faixa do dia) e no JS (widget).
_NUV = '<path d="M19 52h28a11 11 0 0 0 1-22 15 15 0 0 0-29-2 12 12 0 0 0 0 24z" fill="{c}"/>'
_SOLP = ('<g stroke="#F5B400" stroke-width="4" stroke-linecap="round">'
         '<line x1="{x}" y1="{a}" x2="{x}" y2="{b}"/><line x1="{a2}" y1="{y}" x2="{b2}" y2="{y}"/>'
         '</g><circle cx="{x}" cy="{y}" r="{r}" fill="#FFC21A"/>')
ICONES = {
    "sol": ('<svg viewBox="0 0 64 64" aria-hidden="true"><g stroke="#F5B400" stroke-width="4" '
            'stroke-linecap="round"><line x1="32" y1="5" x2="32" y2="12"/><line x1="32" y1="52" '
            'x2="32" y2="59"/><line x1="5" y1="32" x2="12" y2="32"/><line x1="52" y1="32" x2="59" '
            'y2="32"/><line x1="13" y1="13" x2="18" y2="18"/><line x1="46" y1="46" x2="51" y2="51"/>'
            '<line x1="13" y1="51" x2="18" y2="46"/><line x1="46" y1="18" x2="51" y2="13"/></g>'
            '<circle cx="32" cy="32" r="12" fill="#FFC21A"/></svg>'),
    "lua": ('<svg viewBox="0 0 64 64" aria-hidden="true"><path d="M38 9a23 23 0 1 0 17 37A19 19 0 0 1 38 9z" '
            'fill="#AFBDD8"/></svg>'),
    "parcial": ('<svg viewBox="0 0 64 64" aria-hidden="true">'
                + _SOLP.format(x=24, y=22, a=4, b=9, a2=4, b2=9, r=10)
                + _NUV.format(c="#D5DDE6") + "</svg>"),
    "parcial_noite": ('<svg viewBox="0 0 64 64" aria-hidden="true"><path d="M26 6a16 16 0 1 0 12 26'
                      'A13 13 0 0 1 26 6z" fill="#AFBDD8"/>' + _NUV.format(c="#D5DDE6") + "</svg>"),
    "nublado": ('<svg viewBox="0 0 64 64" aria-hidden="true"><g transform="translate(8 -8) scale(.8)">'
                + _NUV.format(c="#AEB9C6") + "</g>" + _NUV.format(c="#D5DDE6") + "</svg>"),
    "chuva": ('<svg viewBox="0 0 64 64" aria-hidden="true"><g transform="translate(0 -8)">'
              + _NUV.format(c="#A9B6C5") + '</g><g stroke="#2F86D6" stroke-width="3.5" '
              'stroke-linecap="round"><line x1="22" y1="50" x2="19" y2="58"/><line x1="32" y1="50" '
              'x2="29" y2="58"/><line x1="42" y1="50" x2="39" y2="58"/></g></svg>'),
}


def _icone_dia(pv):
    """Icone do dia inteiro a partir do resumo da previsao (ou da normal)."""
    prob, mm = pv.get("prob") or 0, pv.get("mm") or 0
    if mm >= 2 or prob >= 60:
        return "chuva"
    if prob >= 30:
        return "parcial"
    return "sol"


def _chip_tempo(x, d):
    e = x["etapa"]
    if not e:
        return ""
    pv = d["prev_por_dia"].get(x["dia"])
    if pv:
        ic = _icone_dia(pv)
        txt = str(round(pv["tmax"])) + "° · " + str(round(pv["prob"])) + "%"
        tit = "Previsão: máxima " + str(round(pv["tmax"])) + "°, chuva " + str(round(pv["prob"])) + "%"
    else:
        ponto = d["por_id"].get(e["pontos"][-1])
        if not ponto:
            return ""
        n = ponto["normal"]
        ic = "parcial" if n["pct"] >= 30 else "sol"
        txt = str(round(n["tmax"])) + "° média"
        tit = "Ainda sem previsão: média histórica de " + ponto["nome"]
    return ('<span class="chip-tempo" title="' + _e(tit) + '">' + ICONES[ic]
            + "<span>" + _e(txt) + "</span></span>")


_SVG_IT = {
    "voo": '<path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z"/>',
    "carro": '<path d="M5 11l1.5-4.5A2 2 0 0 1 8.4 5h7.2a2 2 0 0 1 1.9 1.5L19 11v7a1 1 0 0 1-1 1h-1a1 1 0 0 1-1-1v-1H8v1a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1zm2.2-.5h9.6l-1-3.2a.6.6 0 0 0-.6-.3H8.8a.6.6 0 0 0-.6.3zM7.5 15a1.3 1.3 0 1 0 0-2.6 1.3 1.3 0 0 0 0 2.6zm9 0a1.3 1.3 0 1 0 0-2.6 1.3 1.3 0 0 0 0 2.6z"/>',
    "hotel": '<path d="M3 18V6h2v8h6V8h7a3 3 0 0 1 3 3v7h-2v-2H5v2zm5-5a2 2 0 1 1 0-4 2 2 0 0 1 0 4z"/>',
    "ingresso": '<path d="M3 7a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v2a2 2 0 0 0 0 4v2a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-2a2 2 0 0 0 0-4zm11 0v2h1.5V7zm0 4v2h1.5v-2zm0 4v2h1.5v-2z"/>',
    "mesa": '<path d="M7 2v8a2 2 0 0 0 1.5 1.9V22h2V11.9A2 2 0 0 0 12 10V2h-1.5v6h-1V2h-1v6h-1V2zm9 0c-1.7 0-3 2.2-3 5v5h2v10h2V2z"/>',
    "missa": '<path d="M11 2h2v4h4v2h-4v3.2l6 3.3V22h-5v-4h-4v4H5v-7.5l6-3.3V8H7V6h4z"/>',
}
_COR_IT = {"voo": "#2F6FD6", "carro": "#0E8F6E", "hotel": "#7A55C7", "ingresso": "#E07A1F",
           "mesa": "#C2417A", "missa": "#8A6A2F"}


NOTAS_VOO = {
    "CM 204": ["Copa e United em localizadores diferentes: no check-in em Brasília, pedir a "
               "mala etiquetada até Los Angeles.", "Chegar ao aeroporto 3h antes (voo internacional)."],
    "UA 1031": ["Escala de 5h34 no Panamá."],
    "UA 1743": ["Conexão de 1h25 em Houston, com imigração e nova checagem da mala: ir direto."],
    "AA 143": ["Tarifa Main Plus: 1 mala despachada por pessoa incluída.", "Assentos 8D e 8E.",
               "Era às 17h43; mudou por falta de voo. Chega no Terminal 2 de Honolulu."],
    "AS 1072": ["Tarifa Main, operado pela Hawaiian: mala despachada NÃO incluída, cerca de US$ 30 "
                "por mala no balcão. Assentos 11A e 11B.",
                "Check-in obrigatório online no app Alaska ou Hawaiian (regra desde 03/10/2026); as malas "
                "vão no balcão da Hawaiian, Terminal 1 de Honolulu, até 50 min antes do voo.",
                "O PDF do bilhete, de maio, diz 14h17; o horário atual é 14h25 (app da agência em "
                "30/11 e programação pública em 06/12)."],
    "AA 58": ["Tarifa Main Plus: 1 mala despachada por pessoa incluída. Assentos 17B e 17C.",
              "O PDF do bilhete, de maio, diz 16h24; o horário atual é 16h30 (app da agência em "
              "30/11 e programação pública em 06/12).",
              "Voo sem refeição: comer antes."],
    "UA 491": ["Sair do hotel às 22h de 05/01. Chegar 3h antes (internacional).",
               "Reconferir o horário na véspera: a United reaproveita este número em outras rotas, "
               "o comprovante ligado aqui já é o bilhete atualizado."],
    "UA 1916": ["Escala de 3h18 em Houston."],
    "CM 205": ["Escala de 1h42 no Panamá, em bilhetes separados: confirmar em Los Angeles que a "
               "mala vai até Brasília."],
}


# Resumo visivel no cartao do voo, antes de abrir o bilhete (19/12/2026). Bilhetes lidos:
# internacional Copa/United 1x23 kg por pessoa; AA 143 e AA 58 Main Plus com 1 mala; AS 1072
# Main sem mala (US$ 30 a 1a mala entre ilhas). Desde 03/10/2026 o check-in entre ilhas e
# obrigatorio no app Alaska/Hawaiian e a mala tem de ser entregue ate 50 min antes.
# Cada item: (mala, situacao da mala: "ok", "comprar" ou "segue", chegada, check-in)
VOO_RESUMO = {
    "CM 204": ("2 malas de 23 kg incluídas (1 por pessoa) e mão de 10 kg", "ok",
               "Chegar às 22h de 20/12, 4h antes. Despachar as malas até Los Angeles",
               "Feito pela Dani: cartão de embarque da Copa no WhatsApp. Viagem já salva nos apps da Copa e da United"),
    "UA 1031": ("As malas seguem despachadas desde Brasília", "segue",
                "Conexão no Panamá: só trocar de portão (Terminal 2)",
                "Assentos marcados, mas a United não liberou os cartões: pedir no balcão da Copa em Brasília"),
    "UA 1743": ("As malas seguem despachadas, mas são retiradas em Houston", "segue",
                "Conexão de 1h25: imigração, retirar as malas e entregá-las na esteira de conexão",
                "Assentos marcados, mas a United não liberou os cartões: pedir no balcão da Copa em Brasília"),
    "AA 143": ("2 malas incluídas (1 por pessoa, tarifa Main Plus)", "ok",
               "Chegar por volta de 13h, 2h antes. Despachar no balcão da American",
               "Online no app da American (viagem já salva no celular) a partir de 24h antes, se a agência não mandar"),
    "AS 1072": ("Mala NÃO incluída: pagar 2 malas, US$ 30 cada", "comprar",
                "Chegar às 9h15 (devolução do carro). Entregar as malas até 50 min antes",
                "Obrigatório online no app Alaska (viagem já salva; assentos 11A Ana Cecília e 11B Rafael), 24h antes; pagar as malas no app"),
    "AA 58": ("2 malas incluídas (1 por pessoa, tarifa Main Plus)", "ok",
              "Chegar às 14h, 2h30 antes (devolução do Jeep às 13h30)",
              "Online no app da American (viagem já salva no celular) a partir de 24h antes, se a agência não mandar"),
    "UA 491": ("2 malas de 23 kg incluídas (1 por pessoa)", "ok",
               "Chegar às 22h30 de 05/01, 2h30 antes. Despachar as malas até Brasília",
               "Por vocês: online no app da United (viagem já salva) a partir de 24h antes, ou no balcão em Los Angeles"),
    "UA 1916": ("As malas seguem despachadas desde Los Angeles", "segue",
                "Conexão em Houston: só trocar de portão", "Feito em Los Angeles, com o UA 491"),
    "CM 205": ("As malas seguem despachadas até Brasília", "segue",
               "Conexão no Panamá: só trocar de portão", "Feito em Los Angeles, com o UA 491"),
}


def _voo_resumo(num):
    r = VOO_RESUMO.get(num)
    if not r:
        return ""
    mala, sit, cheg, chk = r
    cls = {"ok": "vb-ok", "comprar": "vb-comprar", "segue": "vb-segue"}[sit]
    return ('<ul class="voo-bag"><li class="' + cls + '"><b>Mala</b> ' + _e(mala) + "</li>"
            '<li><b>Aeroporto</b> ' + _e(cheg) + "</li>"
            '<li><b>Check-in</b> ' + _e(chk) + "</li></ul>")


def _ic(tipo):
    return ('<span class="ic" style="--ic:' + _COR_IT[tipo] + '"><svg viewBox="0 0 24 24" '
            'aria-hidden="true">' + _SVG_IT[tipo] + "</svg></span>")


def _it_voo(v):
    cia, num = v["num"].split()
    notas = [v["de"] + " (" + v["de_iata"] + ") às " + v["sai"] + ", chegada em " + v["para"]
             + " (" + v["para_iata"] + ") às " + v["chega"] + (" do dia seguinte" if v["mais1"] else "")
             + ", hora local. Duração " + v["dur"] + "."] + NOTAS_VOO.get(v["num"], [])
    links = [["Status do voo ao vivo", "https://www.flightaware.com/live/flight/"
              + ICAO.get(cia, cia) + num]]
    import _agenda
    info = _info(t=v["num"] + " · " + v["de"] + " → " + v["para"], k="Voo " + v["cia"],
                 c=_COR_IT["voo"], h=v["sai"], q=v["de_iata"] + " airport", n=notas, l=links,
                 v=_agenda.comprovante(v, ""))
    return ('<div class="it it-voo"' + info + '>'
            '<div class="voo-lin"><div class="voo-p"><span class="cid">' + _e(v["de"]) + "</span>"
            '<b class="iata">' + _e(v["de_iata"]) + '</b><span class="hr">' + _e(v["sai"]) + "</span></div>"
            '<div class="voo-m">' + _ic("voo") + '<span class="dur">' + _e(v["dur"]) + "</span></div>"
            '<div class="voo-p dir"><span class="cid">' + _e(v["para"]) + "</span>"
            '<b class="iata">' + _e(v["para_iata"]) + '</b><span class="hr">' + _e(v["chega"])
            + ('<sup>+1</sup>' if v["mais1"] else "") + "</span></div></div>"
            '<div class="voo-rod"><span>' + _e(v["num"]) + " · " + _e(v["cia"]) + "</span>"
            '<span class="ok">Confirmado</span></div>' + _voo_resumo(v["num"]) + "</div>")


ROT_TIPO = {"voo": "Voo", "carro": "Carro", "hotel": "Hotel", "ingresso": "Ingresso",
            "mesa": "Restaurante reservado", "missa": "Missa", "parada": "Roteiro", "ref": "Refeição"}


def _it(tipo, hora, titulo, sub="", busca="", notas=None, wiki="", links=None, foto="", comp=""):
    rota = (_link(_gmaps_rota(busca), "Rota", cls="it-rota", rotulo="Rota até " + titulo)
            if busca else "")
    info = _info(t=titulo, k=ROT_TIPO.get(tipo, ""), c=_COR_IT.get(tipo, ""), h=hora, s=sub,
                 n=notas or [], q=busca, f=foto, v=comp,
                 w=wiki or (_wiki_de(titulo, busca) if tipo in ("ingresso", "parada") else ""),
                 l=links or [])
    rota = ('<span class="tem-comp">Comprovante</span>' if comp else "") + rota
    return ('<div class="it"' + info + '>' + _ic(tipo) + '<div class="it-t">'
            + ('<span class="it-h">' + _e(hora) + "</span>" if hora else "")
            + "<b>" + _e(titulo) + "</b>"
            + ('<span class="it-s">' + _e(sub) + "</span>" if sub else "")
            + "</div>" + rota + "</div>")


def _missa_do_dia(x):
    """A missa recomendada do dia; se a principal nao tiver (24/12), a outra."""
    m = x["prim"]
    if m and not m.get("rec"):
        m = next((o for o in x["missas"] if o.get("rec")), m)
    return m


def _it_missa(x, igrejas):
    m = _missa_do_dia(x)
    if not m:
        return ""
    if m.get("rec"):
        r = m["rec"]
        ig = igrejas[r["igreja"]]
        sub = ig["lugar"] + (" · confirmar em dezembro" if m.get("confirmar") else "")
        notas = ([r["nota"]] if r.get("nota") else []) + ["Horários: " + ig["horarios"] + "."]
        notas += ["Outra opção: " + a["hora"] + ", " + igrejas[a["igreja"]]["nome"]
                  + (". " + a["nota"] if a.get("nota") else "") for a in m.get("alts", [])]
        if m.get("liturgia"):
            notas.insert(0, m["liturgia"] + (", dia de preceito." if m.get("preceito") else "."))
        return _it("missa", r["hora"], "Missa · " + ig["nome"], sub, ig["busca"], notas,
                   WIKI_IGREJA.get(r["igreja"], "_"), [["Site da paróquia", ig["fonte"]]])
    if m.get("sem"):
        return _it("missa", "", "Missa", m["sem"].split(". ")[0].rstrip(".") + ".")
    return ""


def _bloco_mudancas(x, d):
    ms = [m for m in d.get("mudancas", []) if m["dia"] == x["dia"]]
    if not ms:
        return ""
    return "".join(
        '<div class="mud m-' + m["gravidade"] + '"'
        + (_info_mirante() if m["id"].startswith(("vulcao", "parque")) else "") + '><b>'
        + {"troca": "Mudar o roteiro", "dica": "Sugestão do dia"}.get(m["gravidade"], "Ajuste") + ": " + _e(m["titulo"])
        + "</b><span>" + _e(m["motivo"]) + "</span>"
        + ('<span class="plano">' + _e(m["plano"]) + "</span>" if m["plano"] else "") + "</div>"
        for m in ms)


def _resumo_mudancas(d):
    ms = d.get("mudancas", [])
    if not ms:
        return ('<div class="mudres vazio"><b>Roteiro mantido.</b> O painel confere previsão, avisos '
                "oficiais e o vulcão a cada hora, e sugere a troca aqui e no Telegram quando algo "
                "pedir mudança. As regras de cada passeio entram em ação 16 dias antes.</div>")
    return ('<div class="mudres"><b>Mudanças sugeridas (' + str(len(ms)) + ")</b><ul>"
            + "".join('<li><a href="#dia-' + m["dia"] + '">' + _br(m["dia"]) + "</a> "
                      + _e(m["titulo"]) + '<span class="mr-mot">' + _e(m["motivo"]) + "</span></li>"
                      for m in ms) + "</ul></div>")


# Onde voces estao em cada dia, para o clima de "agora" (30/11/2026). Nos dias de
# deslocamento a cidade troca no horario do voo ou da estrada.
CIDADE_DIA = {
    "2026-12-12": [["", "bsb"]], "2026-12-13": [["", "bsb"]],
    "2026-12-14": [["", "bsb"], ["2026-12-14T12:00:00-03:00", "saojorge"]],
    "2026-12-15": [["", "saojorge"]], "2026-12-16": [["", "saojorge"]],
    "2026-12-17": [["", "saojorge"], ["2026-12-17T13:00:00-03:00", "bsb"]],
    "2026-12-20": [["", "bsb"]], "2026-12-21": [["", "lax"]],
    "2026-12-22": [["", "lax"], ["2026-12-22T11:00:00-08:00", "pg"]],
    "2026-12-23": [["", "pg"]],
    "2026-12-24": [["", "pg"], ["2026-12-24T09:30:00-08:00", "lax"], ["2026-12-24T15:18:00-08:00", "waikiki"]],
    "2026-12-25": [["", "waikiki"]], "2026-12-26": [["", "waikiki"]], "2026-12-27": [["", "waikiki"]],
    "2026-12-28": [["", "waikiki"], ["2026-12-28T14:25:00-10:00", "hilo"]],
    "2026-12-29": [["", "hilo"]], "2026-12-30": [["", "hilo"]],
    "2026-12-31": [["", "hilo"], ["2026-12-31T08:00:00-10:00", "kilauea"], ["2026-12-31T14:00:00-10:00", "kona"]],
    "2027-01-01": [["", "kona"]], "2027-01-02": [["", "kona"]], "2027-01-03": [["", "kona"]],
    "2027-01-04": [["", "kona"], ["2027-01-04T16:30:00-10:00", "lax"]],
    "2027-01-05": [["", "lax"]], "2027-01-06": [["", "lax"]],
}


# iPhone (18/12/2026): trocado do 17 Pro para o iPhone Air 256 GB Cloud White, a pedido
# do Rafael. Best Buy US$ 999,99 desbloqueado (cheio US$ 1.099,99); Apple US$ 1.099.
# Target, Walmart e Costco so vendem preso a operadora. So loja fisica; o imposto do
# Havai (4,712%) e o menor da viagem (California 8,75% a 10,25%). Big Island nao tem Best Buy.
IPHONE = {
    "modelo": "iPhone Air", "preco": 999.99, "data": "18/12/2026", "melhor": "bb_hnl",
    "fonte": "Best Buy, iPhone Air 256 GB Cloud White desbloqueado",
    "url": "https://www.bestbuy.com/product/apple-iphone-air-256gb-unlocked-cloud-white/JJGCQLRK2H",
    "lojas": {
        "bb_hnl": {"nome": "Best Buy Iwilei", "cidade": "Honolulu", "imposto": 4.712,
                   "mapa": "https://www.google.com/maps/search/?api=1&query=Best+Buy+478+Alakawa+St+Honolulu"},
        "bb_la": {"nome": "Best Buy Culver City", "cidade": "Culver City", "imposto": 10.25,
                  "mapa": "https://www.google.com/maps/search/?api=1&query=Best+Buy+Westfield+Culver+City"},
    },
    "loja_do_ponto": {"lax": "bb_la", "waikiki": "bb_hnl", "haleiwa": "bb_hnl"},
}


# Avisos em destaque no topo do roteiro, com janela de exibicao (30/11/2026).
AVISOS = [
    # Hanauma Bay 27/12: esgotou em 25/12; aviso retirado a pedido do Rafael.
]


def _info_mirante():
    import _replano
    return _info(**_replano.MIRANTE)


def _chip_snorkel(x):
    """Lembrete no topo do dia (25/12/2026): sair do hotel com máscara e snorkel."""
    p = x.get("perna") or {}
    locais = [t[1] for t in p.get("trechos", []) if _snk(t[1])]
    if not locais:
        return ""
    nomes = []
    for l in locais:
        partes = [q for q in l.split(":") if "snorkel" not in q.lower()] or [l]
        nomes.append(partes[0].replace("Snorkel em ", "").replace("Snorkel no ", "").strip())
    return ('<p class="chip-snk"><b>Levar máscara e snorkel.</b> Snorkel hoje: '
            + _e(", ".join(nomes)) + ".</p>")


def _chip_erupcao(dia, d):
    p = (d.get("chance_noites") or {}).get(dia)
    if p is None:
        return ""
    quando = ("de dia, a caminho de Kona" if dia == "2026-12-31" else
              "no dia (2h15 de Kona)" if dia >= "2027-01-01" else "no dia")
    cls = "ce-alta" if p >= 40 else ("ce-media" if p >= 20 else "ce-baixa")
    return ('<p class="chip-erup ' + cls + '"' + _info_mirante() + '>Kīlauea: <b>' + str(p) + "%</b> de chance de fonte "
            "de lava " + quando + ' <span class="sig">· onde ver ›</span></p>')


def _foto_item(i):
    if i["tipo"] == "hotel":
        return _fotos.HOTEIS.get(i["titulo"], "")
    if i["tipo"] == "mesa":
        nome = {"PIKO, réveillon": "Aha ʻAina, réveillon no PIKO"}.get(i["titulo"], i["titulo"])
        return _fotos.RESTAURANTES.get(nome, "")
    return ""


def _bloco_itinerario(x, d, ag):
    """Botao ao lado de "Detalhes do dia": o dia inteiro como rota no Google Maps."""
    dia = x["dia"]
    r = (_missa_do_dia(x) or {}).get("rec")
    ig = d["igrejas"].get(r["igreja"]) if r else None
    missa = (r["hora"], ig["nome"], ig["busca"]) if ig else None
    refs = [f for f in d.get("refeicoes", []) if f["dia"] == dia]
    ls = _itinerario.links(_itinerario.paradas(dia, x.get("perna"), ag, missa, refs,
                                               d.get("hoteis", {})))
    if not ls:
        return ""
    h = ['<div class="dia-rota">']
    for rot, url, nomes in ls:
        h.append(_link(url, _e(rot), cls="bt-rota", rotulo=rot + " de " + _br(dia))
                 + '<p class="rota-l">' + _e(" › ".join(nomes)) + "</p>")
    return "".join(h) + "</div>"


def _bloco_normas(dia, d=None):
    """Plano de vida: horario sugerido das normas do dia (a missa ja esta na linha do tempo)."""
    import _normas
    ns = ((d or {}).get("normas_troca") or {}).get(dia) or _normas.NORMAS.get(dia)
    if not ns:
        return ""
    li = "".join("<li><b>" + _e(h.replace(":", "h").replace("h00", "h")) + "</b><span><strong>" + _e(n) + "</strong>"
                 + ("<em>" + _e(o) + "</em>" if o else "") + "</span></li>" for h, n, o in ns)
    return ('<details class="dia-mais normas"><summary>Plano de vida</summary>'
            '<ul class="normas-l">' + li + "</ul></details>")


def _cartao_dia(x, d):
    import _agenda
    dia = x["dia"]
    e = x["etapa"]
    titulo = e["titulo"] if e else TITULO_SEM_ETAPA.get(dia, "")
    dt = date.fromisoformat(dia)
    regs = NOME_REG[x["reg"]] + ("" if x["reg2"] == x["reg"] else " a " + NOME_REG[x["reg2"]])
    itens = []
    missa = _it_missa(x, d["igrejas"])
    chave = lambda i: i["hora"] or ("23:00" if i["tipo"] == "hotel" else "99")
    ag = sorted(_agenda.AGENDA.get(dia, []), key=chave)
    hora_missa = ((_missa_do_dia(x) or {}).get("rec") or {}).get("hora", "")
    mh = _re.match(r"(\d{1,2})h(\d{2})?", hora_missa)
    hh = int(mh.group(1)) if mh else 99
    hh = hh + 24 if hh < 4 else hh           # missa da meia-noite fecha o dia
    hm = (str(hh).zfill(2) + ":" + (mh.group(2) or "00")) if mh else "99"
    colocou = not missa
    for i in ag:
        if not colocou and chave(i) > hm:
            itens.append(missa)
            colocou = True
        itens.append(_it_voo(i) if i["tipo"] == "voo" else
                     _it(i["tipo"], i["hora"], i["titulo"], i["sub"], i["busca"], i.get("notas"),
                         _fotos.CARROS.get((dia, i["hora"]), "") if i["tipo"] == "carro" else "",
                         foto=_foto_item(i), comp=_agenda.comprovante(i, dia)))
    if not colocou:
        itens.append(missa)
    resumo = ('<p class="dia-res">' + _e(e["resumo"]) + "</p>") if e else ""
    detalhes = (_bloco_missa(x, d["igrejas"]) + _bloco_o_dia(x) + _bloco_reservar(x, d)
                + _bloco_hotel(x, d) + _bloco_tempo(x, d)
                + _bloco_atencao(x, d) + _bloco_links(x))
    return ('<article class="dia" id="d-' + dia + '" data-dia="' + dia + '" data-reg="' + x["reg"] + '">'
            '<header class="dia-cab r-' + x["reg"] + '"><div><p class="dia-data">'
            + str(dt.day) + " de " + MESES[dt.month - 1] + '<span class="rel"></span></p>'
            '<p class="dia-sem">' + SEMANA[dt.weekday()] + " · " + _e(regs) + "</p></div>"
            + _chip_tempo(x, d) + "</header>"
            + _chip_snorkel(x) + _chip_erupcao(dia, d)
            + ('<h2 class="dia-tit">' + _e(titulo) + "</h2>" if titulo else "")
            + resumo + _bloco_mudancas(x, d)
            + _opcoes((x.get("perna") or {}).get("opcoes") or _escolhas.OPCOES.get(dia))
            + _bloco_horas(x)
            + ('<div class="tl">' + "".join(itens) + "</div>" if itens else "")
            + _bloco_mesa(x, d)
            + _bloco_itinerario(x, d, ag)
            + _bloco_normas(dia, d)
            + '<details class="dia-mais"><summary>Detalhes do dia</summary>' + detalhes
            + "</details></article>")


# ---------------------------------------------------------------- gastos (30/11/2026)

def _usd(v):
    return "US$ " + format(int(round(v)), ",").replace(",", ".")


def _aba_gastos(d):
    import _gastos
    itens = _gastos.itens(d.get("refeicoes", []))
    obrig = [i for i in itens if i["tipo"] != "opcional"]
    opc = [i for i in itens if i["tipo"] == "opcional"]
    tot = sum(i["usd"] for i in obrig)
    fech = sum(i["usd"] for i in obrig if i["tipo"] == "certo")
    tot_opc = sum(i["usd"] for i in opc)
    porcat = {}
    for i in obrig:
        porcat.setdefault(i["cat"], []).append(i)
    dias = {}
    for i in obrig:
        dias[i["dia"]] = dias.get(i["dia"], 0) + i["usd"]
    import json
    h = ['<section class="g-topo"><p class="g-rot">Gasto previsto que não dá para evitar</p>'
         '<p class="g-tot">' + _usd(tot) + '<span class="g-brl" data-usd="' + str(tot) + '"></span></p>'
         '<p class="g-sub">' + _usd(fech) + " com valor fechado (taxas, ingressos, reservas) e "
         + _usd(tot - fech) + " estimados (refeições, gasolina, transporte). Já pago pela agência "
         "não entra. Opcionais à parte: " + _usd(tot_opc) + ".</p></section>"]
    h.append('<section class="g-folga"><h3>Quanto sobra para gastar</h3>'
             '<label>Saldo na Wise hoje, em dólar <input id="g-saldo" type="number" inputmode="decimal" '
             'placeholder="ex.: 6500"></label>'
             '<label class="g-chk"><input id="g-opc" type="checkbox"> Contar também os opcionais</label>'
             '<p id="g-res" class="g-res">Digite o saldo para ver a folga, já descontado tudo o que '
             "ainda falta pagar daqui até a volta.</p></section>")
    din = sum(v for _, _, v in _gastos.DINHEIRO)
    saque = -(-din // 50) * 50
    h.append('<section class="g-din"><h3>Dinheiro vivo</h3><p class="g-din-v">Sacar no mínimo '
             '<b>US$ ' + str(saque) + '</b><span class="g-brl" data-usd="' + str(saque) + '"></span></p>'
             '<p class="g-sub">Quase tudo aceita o cartão da Wise; em espécie só vai isto. Fazer um saque '
             "só, no primeiro dia, pedindo notas de 1, 5 e 10: cada saque em caixa americano costuma "
             "ter tarifa do banco dono do caixa, e a Wise só isenta os primeiros do mês (conferir o "
             "limite no app). Já está dentro do total previsto.</p><ul>"
             + "".join('<li><span class="g-i">' + _e(n) + "<small>" + _e(c) + "</small></span><b>"
                       + _usd(v) + "</b></li>" for n, c, v in _gastos.DINHEIRO) + "</ul></section>")
    h.append('<section class="g-cats"><h3>Por categoria</h3>')
    for cat in _gastos.ORDEM_CAT:
        its = porcat.get(cat)
        if not its:
            continue
        h.append('<details class="g-cat"><summary><span>' + _e(cat) + '</span><b>'
                 + _usd(sum(i["usd"] for i in its)) + "</b></summary><ul>"
                 + "".join('<li><span class="g-d">' + _br(i["dia"]) + '</span><span class="g-i">'
                           + _e(i["item"]) + ('<small>' + _e(i["nota"]) + "</small>" if i["nota"] else "")
                           + "</span><b>" + _usd(i["usd"])
                           + ("" if i["tipo"] == "certo" else '<em>est.</em>') + "</b></li>"
                           for i in sorted(its, key=lambda x: x["dia"]))
                 + "</ul></details>")
    h.append("</section>")
    if opc:
        h.append('<section class="g-cats"><h3>Opcionais, ainda não decididos</h3><details class="g-cat">'
                 "<summary><span>Passeios e compras</span><b>" + _usd(tot_opc) + "</b></summary><ul>"
                 + "".join('<li><span class="g-d">' + _br(i["dia"]) + '</span><span class="g-i">'
                           + _e(i["item"]) + ('<small>' + _e(i["nota"]) + "</small>" if i["nota"] else "")
                           + "</span><b>" + _usd(i["usd"]) + "</b></li>" for i in opc)
                 + "</ul></details></section>")
    h.append('<section class="g-cats"><h3>Por dia</h3><p class="g-sub">Para comparar com o '
             "saldo da Wise no fim de cada dia.</p><ul class=\"g-dias\">"
             + "".join('<li><span>' + _br(k) + "</span><b>" + _usd(v) + "</b></li>"
                       for k, v in sorted(dias.items())) + "</ul></section>")
    h.append('<p class="g-sub">' + _e(_gastos.NOTA) + "</p>")
    h.append('<script>window.GASTOS=' + json.dumps(
        [{"d": i["dia"], "v": i["usd"], "o": i["tipo"] == "opcional"} for i in itens]) + ";</script>")
    return "".join(h)


# ---------------------------------------------------------------- bagagem (30/11/2026)

def _bloco_mala():
    import _mala
    def lista(chave, itens):
        return ('<ul class="mala-l">' + "".join(
            '<li><label><input type="checkbox" data-k="' + _e(chave + ":" + n) + '">'
            '<span><b>' + (_e(q) + " · " if q else "") + _e(n) + "</b>"
            + ('<small>' + _e(nota) + "</small>" if nota else "") + "</span></label></li>"
            for n, q, nota in itens) + "</ul>")
    h = ['<section class="mala" id="mala"><h2>Bagagem</h2>'
         '<p class="g-sub">Sugestão pelo clima e pelo roteiro, sem roupa demais: conta com uma '
         "lavagem no meio da viagem (Waikiki por volta de 27/12 ou Kona em 01/01). Marque o que "
         "já está na mala; fica salvo neste celular.</p>"
         '<details class="g-cat" open><summary><span>O que o clima pede</span></summary><ul>'
         + "".join('<li><span class="g-i"><b>' + _e(a) + "</b><small>" + _e(b) + "</small></span></li>"
                   for a, b in _mala.CLIMA)
         + '</ul><p class="g-sub mala-cam">' + _e(_mala.CAMADAS) + "</p></details>"]
    P = _mala.PROTETOR
    h.append('<details class="g-cat prot" open><summary><span>Protetor solar: o que comprar</span></summary>'
             '<div class="prot-c"><p class="prot-p"><b>' + _e(P["principal"][0]) + "</b>"
             + _e(P["principal"][1]) + "<small>" + _e(P["principal"][2]) + "</small></p>"
             '<p class="prot-h">Se não tiver, servem:</p><ul class="prot-l">'
             + "".join("<li><b>" + _e(n) + "</b>" + (" · " + _e(x) if x else "") + "</li>"
                       for n, x in P["alternativas"]) + "</ul>"
             '<p class="prot-h">Como conferir em 5 segundos</p><p>' + _e(P["conferir"]) + "</p>"
             '<p class="prot-h">Onde e quando</p><p>' + _e(P["onde"]) + "</p>"
             '<p class="prot-h">Para perguntar</p><p class="prot-q">“' + _e(P["pergunta"]) + "”</p>"
             "</div></details>")
    for chave, tit, itens in (("r", "Rafael", _mala.RAFAEL), ("c", "Ceci", _mala.CECI),
                              ("d", "Para os dois", _mala.DOIS), ("p", "Documentos e dinheiro", _mala.DOCUMENTOS)):
        h.append('<details class="g-cat"><summary><span>' + tit + '</span><b class="mala-n" data-g="'
                 + chave + '"></b></summary>' + lista(chave, itens) + "</details>")
    h.append("</section>")
    return "".join(h)


# ---------------------------------------------------------------- area secundaria

def _bloco_decisoes(decs):
    h = []
    for d in decs:
        cls, faixa, rotulo = VER[d["veredito"]]
        h.append('<article class="item ' + cls + '">'
                 '<div class="cab"><span class="via">'
                 + _br(d["dia"]) + " &middot; " + _e(d["titulo"]) + " &middot; " + _e(d["quando"])
                 + '</span><span class="faixa ' + faixa + '">' + rotulo + "</span></div>"
                 "<p><b>" + _e(d["motivo"]) + "</b></p>"
                 + ('<p class="num">' + _e(d["numeros"]) + "</p>" if d["numeros"] else "")
                 + '<p class="regra">Gatilho: ' + _e(d["regra"]) + "</p>"
                 '<p class="txt">' + _e(d["recomenda"]) + "</p></article>")
    return "".join(h)


def _bloco_mapa(url, link, efeito, alt):
    txt = ('<p class="efeito">' + _e(efeito) + "</p>") if efeito else ""
    if not url:
        return txt
    return (txt
            # no celular o mapa sai com ~320 px; o toque abre a imagem inteira para ampliar
            + '<a href="' + _e(url) + '" target="_blank" rel="noopener">'
            + '<img class="mapa" loading="lazy" src="' + _e(url) + '" alt="'
            + _e(alt) + '" width="1200" height="900"></a>'
            + (('<a class="gmaps" href="' + _e(link) + '" target="_blank" rel="noopener">'
                "Abrir no Google Maps</a>") if link else ""))


def _bloco_estradas(vias):
    if not vias:
        return '<p class="vazio">Boletim da Caltrans indisponível nesta rodada.</p>'
    h = []
    for v in vias:
        relevantes = [i for i in v["itens"] if i["na_rota"]]
        if not relevantes:
            h.append('<div class="item ok"><div class="cab"><span class="via">'
                     + v["rodovia"] + '</span><span class="faixa f-ok">sem restrição '
                     'no trecho da rota</span></div></div>')
            continue
        for i in relevantes:
            if i.get("livre"):
                cls, faixa = "ok", '<span class="faixa f-ok">liberada</span>'
            elif i["fechado"]:
                cls, faixa = "ru", '<span class="faixa f-ru">fechada</span>'
            else:
                cls, faixa = "at", '<span class="faixa f-at">restrição</span>'
            h.append('<div class="item ' + cls + '"><div class="cab"><span class="via">'
                     + v["rodovia"] + " &middot; " + _e(i["area"].title())
                     + "</span>" + faixa + "</div><p>" + _e(i["texto"])
                     + "</p>" + _bloco_mapa(i.get("mapa_url"), i.get("mapa_link"),
                                            i.get("efeito", ""), "Mapa: " + i["texto"][:120])
                     + "</div>")
    return "".join(h)


def _bloco_avisos(alertas):
    h = []
    for a in alertas:
        grave = a["severidade"] in ("Severe", "Extreme")
        cls = "ru" if grave else "at"
        h.append('<div class="item ' + cls + '"><div class="cab"><span class="via">'
                 + _e(a["evento"]) + " &middot; "
                 + ", ".join(NOME_REG.get(r, r) for r in a["regioes"])
                 + '</span><span class="faixa f-' + cls + '">'
                 + _e(a["severidade"] or "aviso") + "</span></div><p>"
                 + _e(a["manchete"] or a["descricao"][:300]) + "</p>"
                 '<p class="num">' + _e(a["onde"]) + "</p>"
                 + _bloco_mapa(a.get("mapa_url"), a.get("mapa_link"), a.get("efeito", ""),
                               "Mapa do aviso " + a["evento"]) + "</div>")
    return "".join(h)


def _bloco_pacifico(e, k):
    h = []
    if e is None:
        pass
    elif e.get("status"):
        h.append('<div class="item at"><div class="cab">'
                 '<span class="via">El Niño &middot; Climate Prediction Center, NOAA</span>'
                 '<span class="faixa f-at">' + _e(e["status"]) + "</span></div>"
                 "<p>" + _e(e.get("sinopse") or "") + "</p>"
                 '<p class="num">Boletim de ' + _e(e.get("emitido") or "data não lida")
                 + ". O CPC concentra o sinal de chuva acima da média na costa da "
                   "California com pico entre janeiro e março de 2027, ou seja, "
                   "depois da viagem.</p></div>")
    else:
        h.append('<p class="vazio">Boletim ENSO indisponível nesta rodada.</p>')
    if k and k.get("cor"):
        ativo = k["cor"] in ("ORANGE", "RED")
        h.append('<div class="item ' + ("ru" if k["cor"] == "RED" else ("at" if ativo else "ok"))
                 + '"><div class="cab"><span class="via">Kilauea &middot; '
                   'Hawaiian Volcano Observatory, USGS</span>'
                   '<span class="faixa f-' + ("at" if ativo else "ok") + '">'
                 + _e(k["cor"] + " / " + k["nivel"]) + "</span></div><p>"
                 + ("Fonte de lava ativa ou episódio em curso. Vale a subida noturna "
                    "ao mirante da cratera." if ativo else
                    "Sem episódio ativo agora. A cratera vale de dia; o brilho "
                    "noturno só existe em erupção.")
                 + '</p></div>')
    if k is not None:
        # O site proprio do Kilauea foi absorvido aqui (26/09/2026). O monitor
        # continua rodando de 5 em 5 min so para o alerta, e publica um
        # kilauea.json ao lado deste index.html. A pagina busca esse arquivo de
        # mesma origem ao carregar, como o cambio faz, entao o vulcao fica
        # fresco mesmo entre as rodadas de 2 h do Honeymoon. Sem pagina dentro
        # de pagina: isto aqui e desenhado com o visual do proprio painel.
        h.append('<div class="kil" id="kil" hidden></div>')
    return "".join(h)


LEG = {
    "grade": "De 3 em 3 horas, sete dias, hora local. Azul e verde é calmo, amarelo e laranja é "
             "vento, vermelho é tempestade; violeta na última linha é visibilidade baixa. As datas "
             "em azul são dias do roteiro.",
    "estrada_bi": "Não há boletim como o da Caltrans. A estrada que fecha é a Mauna Kea Access Road, "
                  "até o Mauna Kea Summit, e fecha por gelo: a regra do cume, em Ir ou não ir, "
                  "antecipa isso pelo nível de congelamento.",
    "hist": {
        "go": "Médias de 12 a 18 de dezembro, 2000 a 2025: auge da estação das chuvas no Cerrado.",
        "ca": "Médias de 21 a 24 de dezembro, 1995 a 2025, e o pôr do sol na semana do solstício.",
        "oahu": "Médias de 26/12 a 05/01, 2000 a 2025, e o pôr do sol.",
        "bi": "Médias de 26/12 a 05/01, 2000 a 2025, e o pôr do sol. O Mauna Kea Summit fica "
              "abaixo de zero à noite nesta janela.",
    },
}


def _plural(n, um, varios):
    return str(n) + " " + (um if n == 1 else varios)


def _painel(d, reg, aberto):
    secoes = []

    def sec(titulo, dica, corpo, extra_cls="", attrs=""):
        secoes.append('<details class="' + ("sec " + extra_cls).strip() + '"' + attrs + "><summary>" + titulo
                      + ('<span class="dica">' + dica + "</span>" if dica else "")
                      + '</summary><div class="sec-corpo">' + corpo + "</div></details>")

    meus = [p for p in d["pontos"] if p["regiao"] == reg]
    abas = "".join('<button class="aba" role="tab" aria-selected="false" data-p="' + p["id"]
                   + '" title="' + _e(p["papel"]) + '">' + _e(p["nome"]) + "</button>" for p in meus)
    leg_vento = "".join('<span><i style="background:' + c + '"></i>' + t + "</span>"
                        for t, c in LEGENDA_VENTO)
    sec("Previsão em grade", "7 dias",
        '<p class="leg">' + _e(LEG["grade"]) + "</p>"
        '<div class="abas" role="tablist" data-reg="' + reg + '">' + abas + "</div>"
        '<div class="rolagem" id="grade-' + reg + '"></div>'
        '<div class="legenda"><span>vento e rajada, em nós:</span>' + leg_vento + "</div>",
        "sec-grade", ' data-reg="' + reg + '"')

    if reg == "ca":
        fech = sum(1 for v in d["estradas"] for i in v["itens"]
                   if i["na_rota"] and i["fechado"] and not i.get("livre"))
        sec("Estrada, Caltrans", _plural(fech, "fechamento", "fechamentos") if fech
            else ("sem fechamento" if d["estradas"] else "indisponível"),
            _bloco_estradas(d["estradas"]))
    if reg == "bi":
        sec("Estrada", "Mauna Kea Access Road", '<p class="vazio">' + _e(LEG["estrada_bi"]) + "</p>")

    avisos = [a for a in d["alertas"] if reg in a.get("regioes", [])]
    if reg != "go": sec("Avisos oficiais",
        _plural(len(avisos), "ativo", "ativos") if avisos
        else ("a partir de 13/12" if d.get("avisos_silenciados") else "nenhum"),
        _bloco_avisos(avisos) if avisos else
        '<p class="vazio">Os avisos do National Weather Service valem por horas ou poucos dias. '
        'Passam a aparecer aqui e no Telegram em 13/12, uma semana antes da viagem.</p>'
        if d.get("avisos_silenciados") else
        '<p class="vazio">Nenhum aviso ativo do National Weather Service nos pontos de '
        + _e(NOME_REG[reg]) + ".</p>")

    if reg == "ca":
        es = d.get("enso") or {}
        sec("El Niño", _e(es.get("status") or ""), _bloco_pacifico(es, None))
    if reg == "bi":
        k = d.get("kilauea") or {}
        sec("Kilauea", _e((k.get("cor", "") + " / " + k.get("nivel", "")) if k.get("cor") else ""),
            _bloco_pacifico(None, k))

    decs = [x for x in d["decisoes"] if x.get("regiao") == reg]
    if decs:
        cont = {}
        for x in decs:
            cont[x["veredito"]] = cont.get(x["veredito"], 0) + 1
        dica = ", ".join(str(cont[v]) + " " + (DICA_VER[v][0] if cont[v] == 1 else DICA_VER[v][1])
                         for v in ("ruim", "atencao", "bom", "espera") if cont.get(v))
        sec("Ir ou não ir", _e(dica), _bloco_decisoes(decs))

    linhas = []
    for p in meus:
        n = p["normal"]
        linhas.append("<tr><td>" + _e(p["nome"]) + "</td><td>" + f'{n["tmax"]:.1f}'
                      + "</td><td>" + f'{n["tmin"]:.1f}' + "</td><td>" + f'{n["mm"]:.1f}'
                      + "</td><td>" + str(n["pct"]) + "%</td><td>" + str(n["forte"])
                      + "%</td><td>" + (p.get("por_do_sol") or "-") + "</td></tr>")
    sec("Climatologia", "médias de 25 a 30 anos",
        '<p class="leg">' + _e(LEG["hist"][reg]) + "</p>"
        '<div class="tab-rola"><table class="hist"><thead><tr>'
        "<th>ponto</th><th>máx</th><th>mín</th><th>mm/dia</th><th>dias com chuva</th>"
        "<th>&gt;5 mm</th><th>pôr do sol</th></tr></thead><tbody>" + "".join(linhas)
        + "</tbody></table></div>")

    return ('<div class="painel r-' + reg + '" id="p-' + SLUG_REG[reg] + '" role="tabpanel" data-reg="'
            + reg + '" aria-labelledby="t-' + reg + '"' + ("" if aberto else " hidden") + ">"
            + "".join(secoes) + "</div>")


CAMPOS_GRADE = ("time", "wind_speed_10m", "wind_gusts_10m", "wind_direction_10m",
                "temperature_2m", "precipitation", "precipitation_probability",
                "cloud_cover", "visibility")


def _enxuga(hourly, dias, passo=3):
    """So o que a grade desenha: de 3 em 3 horas, os primeiros dias, numeros
    arredondados. A pagina injetava os 16 dias inteiros com 11 variaveis e
    passava de 700 KB."""
    n = dias * 24
    idx = list(range(0, min(n, len(hourly.get("time", []))), passo))
    out = {}
    for c in CAMPOS_GRADE:
        serie = hourly.get(c)
        if not serie:
            continue
        if c == "time":
            out[c] = [serie[i] for i in idx]
        elif c == "precipitation":
            out[c] = [None if serie[i] is None else round(serie[i], 1) for i in idx]
        elif c == "visibility":
            out[c] = [None if serie[i] is None else int(serie[i]) for i in idx]
        else:
            out[c] = [None if serie[i] is None else round(serie[i]) for i in idx]
    return out


def _gerado(txt):
    """'13/09/2026T05:15' vira ('13/09', '05:15')."""
    data, _, hora = txt.partition("T")
    return data[:5], hora


def monta(d):
    """Devolve (html, js) para o monitor validar o JS antes de publicar."""
    import _replano
    dias = _dias(d)
    dados = {
        "gerado": d["gerado"], "viagem": d["viagem"], "dias_grade": d["dias_grade"],
        "dias_viagem": d["dias_viagem"],
        "dias": [{"dia": x["dia"], "reg": x["reg"], "reg2": x["reg2"]} for x in dias],
        "pontos": [{"id": p["id"], "nome": p["nome"], "regiao": p["regiao"],
                    "hourly": _enxuga(p["hourly"], d["dias_grade"])}
                   for p in d["pontos"]],
        "wise": d.get("wise") or {"pares": {}},
        "kilauea": d.get("kilauea_resumo") or {},
        "dia_ponto": {x["dia"]: (x["etapa"]["pontos"][-1] if x["etapa"] else None) for x in dias},
        "cidade_dia": CIDADE_DIA, "avisos": AVISOS, "iphone": IPHONE, "mirante": _replano.MIRANTE,
        "icones": ICONES,
        "plano_vulcao": _replano.PLANO_VULCAO, "base_bi": _replano.BASE_BI,
        "plano_vulcao_dia": _replano.PLANO_VULCAO_DIA, "chance_bi": d.get("chance_bi"), "chance_noites": d.get("chance_noites") or {},
        "chance_curva": d.get("chance_curva") or [],
        "ritmo_dias": round(_replano.ritmo(_replano.EPISODIOS)[0], 1),
        "sim_hoje": __import__("os").environ.get("SIM_HOJE", ""),
    }
    js = JS.replace("DADOS", _j.dumps(dados, ensure_ascii=False, separators=(",", ":")), 1)

    regs_nav = "".join(
        '<button class="reg r-' + r + '" role="tab" id="t-' + r + '" data-reg="' + r
        + '" aria-controls="p-' + SLUG_REG[r] + '" aria-selected="' + ("true" if r == "go" else "false")
        + '">' + _e(NOME_REG[r]) + "</button>" for r in ("go", "ca", "oahu", "bi"))
    paineis = "".join(_painel(d, r, r == "go") for r in ("go", "ca", "oahu", "bi"))
    cartoes = "".join(_cartao_dia(x, d) for x in dias)
    g_data, g_hora = _gerado(d["gerado"])
    b_data, b_hora = _gerado(d["gerado_brt"])

    return (HTML
            .replace("{{CSS}}", CSS)
            .replace("{{FAVICON}}", FAVICON)
            .replace("{{COMPIDX}}", _comp_idx())
            .replace("{{FAIXA}}", _faixa(dias))
            .replace("{{CARTOES}}", cartoes)
            .replace("{{RESERVAS}}", _bloco_reservas(d) + _bloco_mala())
            .replace("{{MUDRES}}", _resumo_mudancas(d))
            .replace("{{GASTOS}}", _aba_gastos(d))
            .replace("{{REGS}}", regs_nav)
            .replace("{{PAINEIS}}", paineis)
            .replace("{{GERADO}}", g_data + " às " + g_hora)
            .replace("{{GERADO_BRT}}", (b_data + " " if b_data != g_data else "") + b_hora)
            .replace("{{JS}}", js)), js


def _comp_idx():
    """Indice dos comprovantes cifrados (app/comp.json, gerado por
    _comprovantes_app.py). Nao tem segredo: so nomes de arquivo, sal e teste."""
    import json, os
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "comp.json")
    try:
        d = json.load(open(f, encoding="utf-8"))
    except (OSError, ValueError):
        return "{}"
    d = {"sal": d["sal"], "iter": d["iter"], "teste": d["teste"], "arquivos": d["arquivos"],
         "docs": {k: v["p"] for k, v in d["docs"].items()}}
    return json.dumps(d, separators=(",", ":")).replace("</", "<\\/")


HTML = """<!DOCTYPE html>
<html lang="pt-BR" data-tema="">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>Honeymoon &middot; Rafael e Ana Cecília</title>
<link rel="icon" href="{{FAVICON}}">
<link rel="manifest" href="manifest.json">
<meta name="theme-color" content="#E8730F">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Honeymoon">
<link rel="apple-touch-icon" href="icon-192.png">
<script>document.documentElement.classList.add("js");try{var t=localStorage.getItem("cd-tema");if(t)document.documentElement.setAttribute("data-tema",t)}catch(e){}</script>
<style>{{CSS}}</style>
</head>
<body>
<header class="topo2"><div class="env">
  <div class="t-linha">
    <div>
      <p class="t-sup">Honeymoon · Rafael e Ana Cecília</p>
      <h1>Chapada, California &amp; Hawaii</h1>
      <p class="t-datas">12/12/2026 a 06/01/2027 · <span class="contagem" id="contagem"></span></p>
    </div>
    <button class="tema" id="bt-tema" aria-label="Alternar tema claro ou escuro" title="tema">&#9680;</button>
  </div>
  <nav class="abas-top" role="tablist" aria-label="Seções">
    <button role="tab" data-aba="roteiro" aria-selected="true"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h16v2H4zm0 6h16v2H4zm0 6h10v2H4z"/></svg>Roteiro</button>
    <button role="tab" data-aba="clima" aria-selected="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.5 19a4.5 4.5 0 0 1-.4-9A6 6 0 0 1 17.7 9a5 5 0 0 1-.2 10z"/></svg>Clima</button>
    <button role="tab" data-aba="gastos" aria-selected="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18v12H3zm2 2v8h14V8zm7 1.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5z"/></svg>Gastos</button>
    <button role="tab" data-aba="mais" aria-selected="false"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="5" cy="12" r="2"/><circle cx="12" cy="12" r="2"/><circle cx="19" cy="12" r="2"/></svg>Mais</button>
  </nav>
</div></header>
<div class="cambio-faixa"><div class="env"><div class="cambio" id="cambio" hidden></div></div></div>
<dialog id="fxd" aria-label="Gráfico do dólar"><div class="fx-in">
  <button class="fx-x" aria-label="Fechar">×</button>
  <p class="fx-k">1 dólar americano igual a</p>
  <p class="fx-v">R$ –</p>
  <p class="fx-d"></p>
  <p class="fx-f"></p>
  <div class="fx-ab" role="group" aria-label="Período">
    <button data-p="d">1 dia</button><button data-p="s">7 dias</button><button data-p="m" aria-pressed="true">1 mês</button><button data-p="a">1 ano</button>
  </div>
  <div class="fx-g"><svg viewBox="0 0 600 240" role="img" aria-label="Gráfico do dólar"></svg><div class="fx-tip" hidden></div></div>
  <div class="fx-conv">
    <label>US$ <input id="fx-usd" type="number" inputmode="decimal" value="1"></label>
    <label>R$ <input id="fx-brl" type="number" inputmode="decimal"></label>
  </div>
  <p class="fx-off" hidden></p>
</div></dialog>
<div class="relogios-faixa"><div class="env"><div class="relogios" id="relogios"></div></div></div>
<div class="kil-faixa"><div class="env"><div class="kilf" id="kilf" hidden></div></div></div>

<section class="aba-p" id="aba-roteiro">
<nav class="datas" aria-label="Dias da viagem"><div class="faixa-rola" id="faixa">{{FAIXA}}</div></nav>
<main class="env">
<div class="aviso-top" id="aviso-top" hidden></div>
<div class="vulcao-agora" id="vulcao-agora" hidden></div>
<div class="busca"><input id="busca-q" type="search" placeholder="Buscar lugar, evento ou restaurante" autocomplete="off" aria-label="Buscar no roteiro"><ul id="busca-r" hidden></ul></div>
<script>
/* Busca no roteiro (17/12/2026): em que dia vamos a cada lugar ou evento. */
(function(){
  const q = document.getElementById("busca-q"), ul = document.getElementById("busca-r");
  if (!q || !ul) return;
  function nz(s){
    return (s || "").normalize("NFD").split("").filter(function(c){
      const n = c.charCodeAt(0); return n < 768 || n > 879; }).join("").replace(/[ʻ’']/g, "").toLowerCase();
  }
  function tx(el, sel){ const x = el.querySelector(sel); return x ? x.textContent.trim() : ""; }
  let idx = null;
  function monta(){
    idx = [];
    document.querySelectorAll("article.dia").forEach(function(a){
      const dia = a.dataset.dia, rot = dia.slice(8) + "/" + dia.slice(5, 7), visto = {};
      function add(h, t, sub){
        if (!t) return;
        const ch = nz(t).slice(0, 28);
        if (visto[ch]) return;
        visto[ch] = 1;
        idx.push({dia: dia, rot: rot, h: h, t: t, sub: sub, k: nz(t + " " + sub)});
      }
      a.querySelectorAll("details.horas-d ol.trechos li").forEach(function(li){
        add(tx(li, ".h"), tx(li, "b"), tx(li, ".como")); });
      a.querySelectorAll("li.ref").forEach(function(li){
        add(tx(li, ".ref-q"), tx(li, "b"), tx(li, ".ref-l")); });
      a.querySelectorAll(".tl .it").forEach(function(it){
        const h = tx(it, ".it-h"); let t = tx(it, ".it-t");
        if (h && t.indexOf(h) === 0) t = t.slice(h.length).trim();
        add(h, t.slice(0, 70), ""); });
      add("", tx(a, ".dia-tit"), tx(a, ".dia-res"));
    });
  }
  function esc(s){ return s.replace(/&/g, "&amp;").replace(/</g, "&lt;"); }
  function busca(){
    const termos = nz(q.value).split(" ").filter(function(x){ return x.length > 1; });
    if (!termos.length){ ul.hidden = true; ul.innerHTML = ""; return; }
    if (!idx) monta();
    const r = idx.filter(function(e){ return termos.every(function(t){ return e.k.indexOf(t) >= 0; }); }).slice(0, 30);
    ul.innerHTML = r.length ? r.map(function(e){
      return '<li data-dia="' + e.dia + '"><span class="bd">' + e.rot + '</span><span>'
        + (e.h ? '<b>' + esc(e.h) + '</b> ' : "") + esc(e.t)
        + (e.sub ? '<small>' + esc(e.sub.slice(0, 90)) + '</small>' : "") + '</span></li>';
    }).join("") : '<li class="vz">Nada encontrado no roteiro.</li>';
    ul.hidden = false;
  }
  q.addEventListener("input", busca);
  q.addEventListener("focus", busca);
  ul.addEventListener("click", function(ev){
    const li = ev.target.closest("li[data-dia]");
    if (!li) return;
    const dia = li.dataset.dia, a = document.getElementById("d-" + dia);
    ul.hidden = true; q.blur();
    if (!a) return;
    if (a.classList.contains("passado") && window.mostraPassados) mostraPassados(true);
    if (window.selecionaDia) selecionaDia(dia, "toque");
    const hd = a.querySelector("details.horas-d");
    if (hd) hd.open = true;
    a.scrollIntoView();
  });
})();
</script>
<div class="clima-w" id="clima-w"></div>
{{MUDRES}}
<button class="bt-passados" id="bt-passados" hidden onclick="mostraPassados(!document.body.classList.contains('ver-passados'))">Mostrar dias anteriores</button>
<div class="cartoes">{{CARTOES}}</div>
</main>
</section>

<section class="aba-p" id="aba-clima" hidden>
<main class="env">
<section class="detalhes" id="detalhes">
  <h2>Previsão detalhada, por região</h2>
  <div class="regs" role="tablist" aria-label="Regiões">{{REGS}}</div>
  {{PAINEIS}}
</section>
</main>
</section>

<section class="aba-p" id="aba-gastos" hidden>
<main class="env">
{{GASTOS}}
</main>
</section>

<section class="aba-p" id="aba-mais" hidden>
<main class="env">
{{RESERVAS}}
<p class="meta">Atualizado {{GERADO}} na costa, {{GERADO_BRT}} em Brasília.</p>
<footer>
  <p>Rafael e Ana Cecília, 12/12/2026 a 06/01/2027. Golden Coast em PST
  <span class="nw">(UTC-8)</span>; Oʻahu e Hawaiʻi em HST <span class="nw">(UTC-10)</span>.</p>
  <p>Missas conferidas nos sites das paróquias e nos diretórios das dioceses de Los Angeles,
  Monterey e Honolulu em 13/09/2026. Tempo: <a href="https://open-meteo.com/">Open-Meteo</a>.
  Avisos: <a href="https://api.weather.gov/">National Weather Service</a>. Estradas:
  <a href="https://roads.dot.ca.gov/">Caltrans</a>. El Niño:
  <a href="https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso_advisory/ensodisc.shtml">CPC</a>.
  Vulcão: <a href="https://www.usgs.gov/observatories/hvo">USGS HVO</a>. Agenda: app Meu Agente
  (Elabora), lido em 30/11/2026.</p>
</footer>
</main>
</section>
<dialog id="ficha" aria-label="Detalhes">
  <div class="fi-foto" hidden><img alt=""><span class="fi-cred">Foto: Wikipedia</span></div>
  <button class="fi-x" aria-label="Fechar">×</button>
  <div class="fi-corpo">
    <p class="fi-k"></p><h2 class="fi-t"></h2><p class="fi-s"></p>
    <div class="fi-graf" hidden></div>
    <ul class="fi-n"></ul>
    <div class="fi-mapa" hidden><iframe loading="lazy" referrerpolicy="no-referrer-when-downgrade" title="Mapa"></iframe></div>
    <div class="fi-bts"></div>
  </div>
</dialog>
<script>{{JS}}</script>
<script id="comp-idx" type="application/json">{{COMPIDX}}</script>
<div id="comp-ver" hidden style="position:fixed;inset:0;z-index:10000;background:#111;overflow:auto;-webkit-overflow-scrolling:touch">
  <div style="position:sticky;top:0;display:flex;gap:8px;align-items:center;padding:10px 12px;background:#111;color:#fff;font:600 14px/1.3 system-ui,sans-serif">
    <span id="comp-tit" style="flex:1"></span>
    <a id="comp-drive" target="_blank" rel="noopener" style="color:#ffe3a1;font-weight:500">Drive</a>
    <button id="comp-x" aria-label="Fechar" style="font:700 22px/1 system-ui;background:none;border:0;color:#fff;padding:4px 8px">×</button>
  </div>
  <div id="comp-pgs" style="padding:0 6px 24px"></div>
  <form id="comp-form" hidden style="padding:24px 18px;color:#fff;font:15px/1.45 system-ui,sans-serif">
    <p style="margin:0 0 12px">Digite o código dos comprovantes. É pedido uma vez só em cada celular.</p>
    <input id="comp-cod" autocomplete="off" autocapitalize="none" spellcheck="false" style="width:100%;box-sizing:border-box;font:600 18px system-ui;padding:10px;border-radius:8px;border:0">
    <button style="margin-top:12px;font:600 16px system-ui;padding:10px 18px;border-radius:8px;border:0;background:#E8730F;color:#fff">Abrir</button>
    <p id="comp-err" style="color:#ffb4a1;margin:10px 0 0"></p>
  </form>
</div>
<script>
(function () {
  var idx = {};
  try { idx = JSON.parse(document.getElementById("comp-idx").textContent || "{}"); } catch (x) {}
  window.hmCompArquivos = idx.arquivos || [];
  if (!idx.docs || !window.crypto || !crypto.subtle) return;
  var ver = document.getElementById("comp-ver"), pgs = document.getElementById("comp-pgs"),
      form = document.getElementById("comp-form"), cod = document.getElementById("comp-cod"),
      err = document.getElementById("comp-err"), urls = [], chave = null, pendente = null, dlg = null;
  function b64(s) { s = s.replace(/-/g, "+").replace(/_/g, "/"); while (s.length % 4) s += "=";
    var b = atob(s), u = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }
  function deriva(c) {
    return crypto.subtle.importKey("raw", new TextEncoder().encode(c), "PBKDF2", false, ["deriveKey"])
      .then(function (k) { return crypto.subtle.deriveKey({name: "PBKDF2", salt: b64(idx.sal), iterations: idx.iter, hash: "SHA-256"},
        k, {name: "AES-GCM", length: 256}, false, ["decrypt"]); });
  }
  function abreBytes(k, buf) { var u = new Uint8Array(buf);
    return crypto.subtle.decrypt({name: "AES-GCM", iv: u.slice(0, 12)}, k, u.slice(12)); }
  function testa(c) {
    return deriva(c).then(function (k) { return abreBytes(k, b64(idx.teste).buffer).then(function () { return k; }); });
  }
  function fecha() { ver.hidden = true; urls.forEach(URL.revokeObjectURL); urls = []; pgs.innerHTML = "";
    document.documentElement.style.overflow = "";
    if (dlg) { try { dlg.showModal(); } catch (x) {} dlg = null; } }
  document.getElementById("comp-x").onclick = fecha;
  function mostra(id, titulo, href) {
    document.getElementById("comp-tit").textContent = titulo || "Comprovante";
    document.getElementById("comp-drive").href = href;
    dlg = document.querySelector("dialog[open]"); if (dlg) dlg.close();
    ver.hidden = false; document.documentElement.style.overflow = "hidden";
    pgs.innerHTML = ""; form.hidden = true;
    var c = null; try { c = localStorage.getItem("hm-comp"); } catch (x) {}
    if (!chave && !c) { pendente = [id, titulo, href]; form.hidden = false; err.textContent = ""; cod.value = ""; cod.focus(); return; }
    var pk = chave ? Promise.resolve(chave) : testa(c).then(function (k) { chave = k; return k; });
    pk.then(function (k) {
      return Promise.all(idx.docs[id].map(function (f) {
        return fetch(f).then(function (r) { if (!r.ok) throw new Error("http " + r.status); return r.arrayBuffer(); })
          .then(function (b) { return abreBytes(k, b); });
      }));
    }).then(function (imgs) {
      imgs.forEach(function (b) {
        var u = URL.createObjectURL(new Blob([b], {type: "image/jpeg"})); urls.push(u);
        var im = document.createElement("img"); im.src = u; im.alt = "";
        im.style.cssText = "display:block;width:100%;height:auto;margin:6px 0;background:#fff;border-radius:4px";
        pgs.appendChild(im);
      });
    }).catch(function () {
      pgs.innerHTML = '<p style="color:#ffb4a1;font:15px system-ui;padding:20px">Não deu para abrir esta cópia. ' +
        (navigator.onLine ? "Tente de novo." : "Ela ainda não foi guardada neste celular: abra o app uma vez com internet.") + "</p>";
    });
  }
  form.onsubmit = function (e) {
    e.preventDefault(); var c = cod.value.trim().toLowerCase();
    testa(c).then(function (k) { chave = k; try { localStorage.setItem("hm-comp", c); } catch (x) {}
      var p = pendente; pendente = null; if (p) mostra(p[0], p[1], p[2]); },
      function () { err.textContent = "Código não confere."; });
  };
  var h = location.hash.match(/[#&]comp=([a-z0-9-]+)/);
  if (h) { testa(h[1]).then(function (k) { chave = k; try { localStorage.setItem("hm-comp", h[1]); } catch (x) {}
    alert("Comprovantes liberados neste celular."); }, function () {});
    history.replaceState(null, "", location.pathname + location.search); }
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('a[href*="drive.google.com/file/d/"]');
    if (!a) return;
    var m = a.href.match(/\\/file\\/d\\/([^/?#]+)/);
    if (!m || !idx.docs[m[1]]) return;
    e.preventDefault(); e.stopPropagation();
    var card = a.closest("dialog, article, li");
    var t = card && card.querySelector("h2, h3, .fi-t, strong");
    mostra(m[1], t ? t.textContent.trim() : "", a.href);
  }, true);
})();
</script>
<div id="app-off" hidden style="position:fixed;left:0;right:0;bottom:0;z-index:9999;padding:8px 14px;font:600 13px/1.35 system-ui,sans-serif;text-align:center;background:#3a2a14;color:#ffe3a1"></div>
<script>
(function () {
  var faixa = document.getElementById("app-off");
  function quando() {
    var m = document.querySelector("p.meta");
    return m ? m.textContent.replace(/^Atualizado\\s*/, "").replace(/\\.$/, "") : "";
  }
  function rede() {
    if (navigator.onLine) { faixa.hidden = true; return; }
    faixa.textContent = "Sem internet: esta é a versão guardada no aparelho, de " + quando() + ".";
    faixa.hidden = false;
  }
  addEventListener("online", rede); addEventListener("offline", rede); rede();
  if (!("serviceWorker" in navigator)) return;
  function mapas() {
    var s = document.documentElement.innerHTML, r = /mapas\\/[A-Za-z0-9_.-]+\\.jpg(?:\\?v=[A-Za-z0-9]+)?/g, v = {}, m;
    while ((m = r.exec(s))) v[m[0]] = 1;
    return Object.keys(v);
  }
  navigator.serviceWorker.register("sw.js").then(function () {
    return navigator.serviceWorker.ready;
  }).then(function (reg) {
    if (navigator.onLine && reg.active) reg.active.postMessage({tipo: "guardar", urls: mapas().concat(window.hmCompArquivos || [])});
  }).catch(function () {});
  navigator.serviceWorker.addEventListener("message", function (e) {
    if (e.data && e.data.tipo === "guardado") {
      try { localStorage.setItem("hm-offline", JSON.stringify({em: Date.now(), mapas: e.data.total})); } catch (x) {}
    }
  });
})();
</script>
</body>
</html>
"""


CSS += r"""
details.reservas{background:var(--cartao);border:1px solid var(--linha);border-radius:12px;
  padding:10px 14px;margin:0 0 14px}
details.reservas>summary{cursor:pointer;font-weight:700;font-size:16px}
details.reservas .opcoes{margin-top:8px}
.tag.t-prazo{background:color-mix(in srgb, #E8730F 14%, transparent);color:var(--tinta)}
p.aviso-missa{margin:8px 0 0;padding:8px 10px;border-left:3px solid var(--laranja, #E8730F);
  background:color-mix(in srgb, #E8730F 9%, transparent);font-weight:600}
"""

# ---------------------------------------------------------------- layout 2: estilo e comportamento
# Paleta neutra e cartoes brancos, como o app Meu Agente. As variaveis do tema
# escuro do CSS original tem seletor mais especifico e continuam valendo.
CSS += r"""
:root{--fundo:#F2F4F7;--cartao:#FFFFFF;--tinta:#1D2733;--tinta2:#6B7785;--linha:#E3E7EC;
  --acento:#0E7C86;--verde:#0E9F6E;--faixa-dia:#E8ECF1}
@media (prefers-color-scheme:dark){:root:not([data-tema="claro"]){--faixa-dia:#1C2B36;--acento:#4FC1C9;--verde:#3DCB8F}}
:root[data-tema="escuro"]{--faixa-dia:#1C2B36;--acento:#4FC1C9;--verde:#3DCB8F}
body{font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.topo2{background:var(--cartao);border-bottom:1px solid var(--linha)}
.topo2 .env{padding-top:14px;padding-bottom:0}
.t-linha{display:flex;justify-content:space-between;align-items:flex-start;gap:12px}
.t-sup{margin:0;font-size:12px;letter-spacing:.04em;text-transform:uppercase;color:var(--tinta2)}
.topo2 h1{margin:2px 0 2px;font-size:24px;font-weight:700;letter-spacing:-.01em}
.t-datas{margin:0 0 10px;font-size:14px;color:var(--tinta2)}
.t-datas .contagem{color:var(--acento);font-weight:600}
.g-topo{background:var(--cartao);border:1px solid var(--linha);border-radius:16px;padding:16px;margin:12px 0}
.g-rot{margin:0;font-size:13px;color:var(--tinta2)}
.g-tot{margin:4px 0;font-size:32px;font-weight:750;font-variant-numeric:tabular-nums}
.g-brl{display:block;font-size:15px;font-weight:600;color:var(--tinta2)}
.g-sub{font-size:13px;color:var(--tinta2);margin:6px 0}
.g-folga{background:#F3F8F4;border:1px solid #CFE6D6;border-radius:16px;padding:14px 16px;margin:12px 0}
.g-folga h3,.g-cats h3{font-size:13px;font-weight:700;text-transform:uppercase;letter-spacing:.04em;margin:0 0 8px;color:var(--tinta2)}
.g-folga label{display:block;font-size:14px;margin:6px 0}
.g-folga input[type=number]{display:block;width:100%;max-width:240px;font-size:18px;padding:8px 10px;margin-top:4px;
border:1px solid var(--linha);border-radius:10px}
.g-res{font-size:15px;margin:10px 0 0}.g-res b{font-size:20px}
.g-res.ok b{color:#1E6B3A}.g-res.at b{color:#8A5A00}.g-res.ru b{color:#9B1C1C}
.g-cats{margin:14px 0}
.g-din{background:#FFF8EC;border:1px solid #F1DDB4;border-radius:16px;padding:14px 16px;margin:12px 0}
.g-din h3{font-size:13px;font-weight:700;text-transform:uppercase;letter-spacing:.04em;margin:0 0 6px;color:#8A5A00}
.g-din-v{margin:0;font-size:16px}.g-din-v b{font-size:24px}
.g-din ul{list-style:none;margin:8px 0 0;padding:0}
.g-din li{display:flex;gap:10px;padding:6px 0;border-top:1px solid #F1DDB4;font-size:14px}
.g-cat{background:var(--cartao);border:1px solid var(--linha);border-radius:14px;margin:6px 0;overflow:hidden}
.g-cat summary{display:flex;justify-content:space-between;padding:12px 14px;cursor:pointer;font-size:15px}
.g-cat ul,.g-dias{list-style:none;margin:0;padding:0}
.g-cat li{display:flex;gap:10px;padding:8px 14px;border-top:1px solid var(--linha);font-size:14px}
.g-d{flex:0 0 42px;color:var(--tinta2)}.g-i{flex:1}.g-i small{display:block;color:var(--tinta2);font-size:12px}
.g-cat li b{white-space:nowrap}.g-cat li em{font-style:normal;font-size:11px;color:var(--tinta2);margin-left:4px}
.g-dias{background:var(--cartao);border:1px solid var(--linha);border-radius:14px;columns:2;padding:6px 0}
.g-dias li{display:flex;justify-content:space-between;padding:4px 14px;font-size:14px;break-inside:avoid}
.abas-top{display:grid;grid-template-columns:repeat(4,1fr);margin:0 -6px}
.abas-top button{display:flex;flex-direction:column;align-items:center;gap:3px;padding:8px 4px 9px;
  background:none;border:0;border-bottom:2px solid transparent;color:var(--tinta2);font:inherit;
  font-size:11.5px;letter-spacing:.05em;text-transform:uppercase;cursor:pointer}
.abas-top button svg{width:22px;height:22px;fill:currentColor}
.abas-top button[aria-selected="true"]{color:var(--acento);border-bottom-color:var(--acento);font-weight:600}
nav.datas{border-bottom:1px solid var(--linha)}
.js .dia,.dia{display:block}
.cartoes{margin-top:6px}
article.dia{background:none;border:0;box-shadow:none;padding:0;margin:0 0 22px;scroll-margin-top:90px}
.dia-cab{display:flex;justify-content:space-between;align-items:center;gap:10px;background:var(--faixa-dia);
  border-radius:12px;padding:9px 14px;border-left:4px solid var(--rc)}
.dia-data{margin:0;font-size:17px;font-weight:650}
.dia-data .rel:not(:empty){white-space:nowrap;margin-left:8px;font-size:11px;font-weight:700;text-transform:uppercase;
  background:var(--acento);color:#fff;border-radius:999px;padding:2px 8px;vertical-align:2px}
.dia-sem{margin:1px 0 0;font-size:12.5px;color:var(--tinta2)}
.chip-tempo{display:inline-flex;align-items:center;gap:4px;font-size:13px;color:var(--tinta2);white-space:nowrap}
.chip-tempo svg{width:30px;height:30px}
.dia-tit{margin:12px 4px 2px;font-size:18px;font-weight:650}
.dia-res{margin:0 4px 10px;font-size:14px;color:var(--tinta2);line-height:1.45}
.tl{display:grid;gap:8px}
.comer{margin:14px 0 4px}.comer h3{font-size:13px;font-weight:700;text-transform:uppercase;
letter-spacing:.04em;color:var(--sub,#667);margin:0 0 6px}
.comer ul{list-style:none;margin:0;padding:0;border:1px solid var(--linha);border-radius:14px;
background:var(--cartao);overflow:hidden}
.ref{display:flex;gap:10px;align-items:flex-start;padding:10px 12px;border-top:1px solid var(--linha)}
.ref:first-child{border-top:0}
.ref-q{flex:0 0 74px;font-size:12px;font-weight:700;color:#C2417A;padding-top:2px}
.ref-t{flex:1;min-width:0;display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 6px;line-height:1.35}
.ref-t b{font-size:15px}
.ref-l,.ref-n,.ref-res{flex-basis:100%;font-size:13px;color:var(--sub,#667)}
.ref-pedir{flex-basis:100%;font-size:13px;line-height:1.4;margin-top:2px}
.ref-pedir b{font-weight:650;color:#C2417A}
.ref-res{color:#9B1C1C;font-weight:600}
.sel{font-size:11px;font-weight:700;border-radius:999px;padding:1px 8px}
.s-res{background:#FDE2E4;color:#9B1C1C}.s-plano{background:#E6F4EA;color:#1E6B3A}
.s-bom{background:#FFF1D6;color:#8A5A00}
.ref .it-rota{align-self:center}
.it{display:flex;align-items:center;gap:12px;background:var(--cartao);border:1px solid var(--linha);
  border-radius:14px;padding:11px 14px;box-shadow:0 1px 2px rgba(16,24,40,.05)}
.ic{flex:none;width:36px;height:36px;border-radius:50%;display:grid;place-items:center;
  background:color-mix(in srgb,var(--ic) 14%,transparent)}
.ic svg{width:20px;height:20px;fill:var(--ic)}
.it-t{display:flex;flex-direction:column;min-width:0;line-height:1.3}
.it-h{font-size:13px;font-weight:700;color:var(--verde)}
.it-t b{font-size:15px;font-weight:600}
.it-s{font-size:13px;color:var(--tinta2)}
a.it-rota{margin-left:auto;flex:none;font-size:12.5px;font-weight:600;color:var(--acento);text-decoration:none;
  border:1px solid var(--linha);border-radius:999px;padding:5px 11px}
.it-voo{display:block;padding:12px 16px}
.voo-lin{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:8px}
.voo-p{display:flex;flex-direction:column;line-height:1.15}
.voo-p.dir{text-align:right}
.voo-p .cid{font-size:13px;color:var(--tinta2)}
.voo-p .iata{font-size:30px;font-weight:800;letter-spacing:.01em}
.voo-p .hr{font-size:15px;font-weight:700;color:var(--verde)}
.voo-p .hr sup{font-size:10px;margin-left:2px}
.voo-m{display:flex;flex-direction:column;align-items:center;gap:2px}
.voo-m .ic svg{transform:rotate(90deg)}
.voo-m .dur{font-size:12px;color:var(--tinta2)}
.voo-rod{display:flex;justify-content:space-between;align-items:center;margin-top:10px;padding-top:8px;
  border-top:1px dashed var(--linha);font-size:13px;color:var(--tinta2)}
.mudres .mr-mot{display:block;font-size:12.5px;color:var(--tinta2);margin:2px 0 6px}
.voo-bag{list-style:none;margin:8px 0 0;padding:0;font-size:13px;line-height:1.4;color:var(--tinta2)}
.voo-bag li{padding:3px 0}
.voo-bag b{display:inline-block;min-width:74px;color:var(--tinta);font-weight:700}
.voo-bag .vb-ok b{color:#12A150}
.voo-bag .vb-comprar{color:#C2410C;font-weight:600}
.voo-bag .vb-comprar b{color:#C2410C}
.voo-rod .ok{background:#12A150;color:#fff;font-size:10.5px;font-weight:700;text-transform:uppercase;
  letter-spacing:.04em;border-radius:999px;padding:3px 10px}
details.dia-mais{margin:8px 2px 0}
.normas-l{list-style:none;margin:4px 0 0;padding:0}
.normas-l li{display:flex;gap:12px;padding:8px 0;border-top:1px solid var(--linha);font-size:14px;line-height:1.4}
.normas-l li:first-child{border-top:0}
.normas-l b{flex:0 0 46px;font-variant-numeric:tabular-nums;color:var(--acento)}
.normas-l strong{display:block;font-weight:600}.normas-l em{display:block;font-style:normal;color:var(--tinta2);font-size:13px}
.dia-rota{margin:10px 2px 0}
a.bt-rota{display:inline-block;margin:6px 0 0;padding:8px 14px;border-radius:999px;border:1px solid var(--acento);color:var(--acento);font-size:14px;font-weight:600;text-decoration:none}
.rota-l{margin:6px 2px 0;font-size:12.5px;line-height:1.45;color:var(--tinta2);overflow-wrap:anywhere}
details.dia-mais>summary{cursor:pointer;font-size:14px;font-weight:600;color:var(--acento);padding:6px 2px}
details.dia-mais[open]{background:var(--cartao);border:1px solid var(--linha);border-radius:14px;padding:4px 14px 12px}
.mud{display:flex;flex-direction:column;gap:3px;border-radius:12px;padding:10px 14px;margin:8px 0;font-size:14px;line-height:1.4}
.mud.m-troca{background:color-mix(in srgb,#D64545 11%,var(--cartao));border-left:4px solid #D64545}
.mud.m-dica{background:color-mix(in srgb,#2E9E5B 12%,var(--cartao));border-left:4px solid #2E9E5B}
.mud.m-ajuste{background:color-mix(in srgb,#E8A317 13%,var(--cartao));border-left:4px solid #E8A317}
.mud .plano{font-weight:600}
.mudres{background:var(--cartao);border:1px solid var(--linha);border-radius:14px;padding:11px 14px;
  margin:0 0 16px;font-size:14px;line-height:1.45}
.mudres.vazio{color:var(--tinta2)} .mudres.vazio b{color:var(--tinta)}
.mudres ul{margin:6px 0 0;padding-left:18px} .mudres a{color:var(--acento);font-weight:600}
.vulcao-agora{display:flex;flex-direction:column;gap:4px;border-radius:14px;padding:12px 14px;margin:12px 0;
  font-size:14px;line-height:1.45;background:color-mix(in srgb,#E0542E 12%,var(--cartao));border-left:4px solid #E0542E}
.vulcao-agora .plano{font-weight:600}
.vulcao-agora[hidden],.cambio[hidden]{display:none}
.clima-w{background:var(--cartao);border:1px solid var(--linha);border-radius:18px;padding:14px 16px;margin:14px 0 14px;
  box-shadow:0 1px 2px rgba(16,24,40,.05)}
.clima-w:empty{display:none}
.cw-top{display:flex;justify-content:space-between;align-items:center;gap:8px;font-size:13px;color:var(--tinta2)}
.cw-top select{font:inherit;font-size:14px;font-weight:600;color:var(--tinta);background:transparent;
  border:1px solid var(--linha);border-radius:999px;padding:5px 10px;max-width:62%}
.cw-main{display:flex;align-items:center;gap:14px;margin:8px 0 4px}
.cw-main svg{width:84px;height:84px;flex:none}
.cw-levar{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 10px}
.cw-lt{flex:1 0 100%;font-size:12px;color:var(--tinta2)}
.cw-lv{display:inline-flex;align-items:center;gap:6px;padding:5px 10px 5px 8px;border:1px solid var(--linha);border-radius:999px;font-size:13px;line-height:1.2}
.cw-lv svg{width:20px;height:20px;flex:none;fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
.cw-lv b{font-weight:600}
.cw-lv small{color:var(--tinta2);font-size:11.5px}
.cw-temp{font-size:54px;font-weight:300;line-height:1}
.cw-cond{display:flex;flex-direction:column;font-size:14px;color:var(--tinta2);line-height:1.4}
.cw-cond b{color:var(--tinta);font-size:16px;font-weight:600}
.cw-horas{display:flex;gap:4px;overflow-x:auto;padding:8px 0 6px;border-top:1px solid var(--linha);
  border-bottom:1px solid var(--linha);margin-top:8px;scrollbar-width:none}
.cw-h{flex:1 0 52px;display:flex;flex-direction:column;align-items:center;gap:2px;font-size:12.5px;color:var(--tinta2)}
.cw-h svg{width:30px;height:30px}
.cw-h b{font-size:14px;color:var(--tinta);font-weight:600}
.cw-h .pr{color:#2F86D6;font-size:11.5px;min-height:14px}
.cw-dias{display:grid;gap:2px;margin-top:6px}
.cw-d{display:grid;grid-template-columns:74px 30px 36px 1fr;align-items:center;gap:8px;font-size:13.5px}
.cw-d svg{width:28px;height:28px}
.cw-d .pr{color:#2F86D6;font-size:12px}
.cw-barra{display:flex;align-items:center;gap:6px;color:var(--tinta2);font-size:13px}
.cw-barra i{flex:1;height:5px;border-radius:3px;background:var(--linha);position:relative}
.cw-barra i b{position:absolute;top:0;bottom:0;border-radius:3px;background:linear-gradient(90deg,#7DB6E8,#F5B400)}
.cw-d>span:first-child{white-space:nowrap}
.cw-nota{margin:6px 0 0;font-size:12px;color:var(--tinta2)}
.caixa{background:var(--cartao);border:1px solid var(--linha);border-radius:14px;padding:12px 14px;margin:14px 0}
.caixa h2{margin:0 0 8px;font-size:15px}
.caixa .cambio,.caixa .relogios{margin:0}
#aba-mais .meta{font-size:13px;color:var(--tinta2)}
#aba-clima .detalhes{margin-top:14px}
"""

JS += r"""
/* ---------- layout 2 (30/11/2026): abas, clima de agora e vulcao ao vivo ---------- */
function calcFolga(){
  const inp = document.getElementById("g-saldo"), res = document.getElementById("g-res");
  if (!inp || !res || !window.GASTOS) return;
  const saldo = parseFloat(String(inp.value).replace(",", "."));
  if (!saldo){ return; }
  try { localStorage.setItem("g-saldo", inp.value); } catch(e){}
  const opc = document.getElementById("g-opc").checked;
  const hoje = new Date(Date.now() - 10 * 3600e3).toISOString().slice(0, 10);
  const falta = GASTOS.filter(function(g){ return g.d >= hoje && (opc || !g.o); })
    .reduce(function(a, g){ return a + g.v; }, 0);
  const folga = saldo - falta;
  const br = window.USDBRL ? " (R$ " + Math.round(folga * USDBRL).toLocaleString("pt-BR") + ")" : "";
  res.className = "g-res " + (folga < 0 ? "ru" : folga < 0.15 * falta ? "at" : "ok");
  res.innerHTML = "Falta pagar até a volta: US$ " + Math.round(falta).toLocaleString("pt-BR")
    + ".<br>Folga para gastar do bolso: <b>US$ " + Math.round(folga).toLocaleString("pt-BR") + br + "</b>"
    + (folga < 0 ? "<br>O saldo não cobre o previsto: hora de economizar." :
       folga < 0.15 * falta ? "<br>Folga curta: segurar compras." : "");
}
function mostraAba(nome){
  document.querySelectorAll(".aba-p").forEach(function(s){ s.hidden = s.id !== "aba-" + nome; });
  document.querySelectorAll(".abas-top button").forEach(function(b){
    b.setAttribute("aria-selected", b.dataset.aba === nome ? "true" : "false");
  });
  window.scrollTo(0, 0);
}
const TZ_REG = {go: -3, ca: -8, oahu: -10, bi: -10};
const NOME_R = {go: "Brasil", ca: "Golden Coast", oahu: "Oʻahu", bi: "Hawaiʻi"};
const COND = {sol: "Ensolarado", lua: "Céu limpo", parcial: "Parcialmente nublado",
  parcial_noite: "Parcialmente nublado", nublado: "Nublado", chuva: "Chuva"};
function iconeDe(c, pr, mm, noite){
  if ((mm || 0) >= 0.5 || (pr || 0) >= 60) return "chuva";
  if ((c || 0) >= 80) return "nublado";
  if ((c || 0) >= 35) return noite ? "parcial_noite" : "parcial";
  return noite ? "lua" : "sol";
}
let climaId = "";
/* O que levar (06/12/2026): desenho + rotulo curto, pelas proximas 12 horas do lugar escolhido */
const IC_LEVAR = {
  chuva: '<path d="M3 12a9 9 0 0 1 18 0z"/><path d="M12 12v6a2 2 0 0 0 4 0"/>',
  casaco: '<path d="M9 3 4 6v14h5v-9M15 3l5 3v14h-5v-9M9 3l3 4 3-4M12 7v13"/>',
  blusa: '<path d="M8 4 3 7l2 4 2-1v10h10V10l2 1 2-4-5-3a3 3 0 0 1-6 0z"/>',
  gorro: '<path d="M5 16a7 7 0 0 1 14 0z"/><path d="M4 16h16v3H4z"/><circle cx="12" cy="6" r="1.5"/>',
  vento: '<path d="M3 9h11a3 3 0 1 0-3-3M3 14h15a3 3 0 1 1-3 3M3 19h7"/>',
  sol: '<circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M19 5l-2 2M7 17l-2 2"/>',
  agua: '<path d="M12 3s6 7 6 11a6 6 0 0 1-12 0c0-4 6-11 6-11z"/>',
  farol: '<path d="M3 8h6l3 3v2l-3 3H3z"/><path d="M15 8h6M15 12h6M15 16h6"/>'
};
function oQueLevar(p, v, i0, n, hr){
  let tmin = 99, tmax = -99, pr = 0, mm = 0, raj = 0, sol = false, neb = false;
  for (let i = i0; i <= i0 + 4 && i < n; i++){
    const te = v("temperature_2m", i);
    if (te !== null){ tmin = Math.min(tmin, te); tmax = Math.max(tmax, te); }
    pr = Math.max(pr, v("precipitation_probability", i) || 0);
    mm += v("precipitation", i) || 0;
    raj = Math.max(raj, v("wind_gusts_10m", i) || 0, v("wind_speed_10m", i) || 0);
    const x = hr(i);
    if (x >= 9 && x <= 16 && (v("cloud_cover", i) || 0) < 80) sol = true;
    const vis = v("visibility", i);
    if (vis !== null && vis < 1000) neb = true;
  }
  const o = [];
  if (pr >= 50 || mm >= 2) o.push(["chuva", "Guarda-chuva", "chuva " + Math.round(pr) + "%"]);
  else if (pr >= 30) o.push(["chuva", "Guarda-chuva na bolsa", "chuva " + Math.round(pr) + "%"]);
  if (tmin < 8) o.push(["gorro", "Casaco, gorro e luvas", "mín " + Math.round(tmin) + "°"]);
  else if (tmin < 15) o.push(["casaco", "Casaco", "mín " + Math.round(tmin) + "°"]);
  else if (tmin < 20) o.push(["blusa", "Blusa leve", "mín " + Math.round(tmin) + "°"]);
  if (raj >= 22) o.push(["vento", "Corta-vento", "rajada " + Math.round(raj) + " nós"]);
  if (sol) o.push(["sol", p.regiao === "ca" ? "Protetor e óculos de sol" : "Protetor mineral e chapéu", "sol do dia"]);
  if (tmax >= 27) o.push(["agua", "Garrafa de água", "máx " + Math.round(tmax) + "°"]);
  if (neb) o.push(["farol", "Farol baixo na estrada", "neblina"]);
  if (!o.length) return "";
  return '<div class="cw-levar"><span class="cw-lt">Para as próximas 12 horas</span>'
    + o.map(function(x){
        return '<span class="cw-lv"><svg viewBox="0 0 24 24" aria-hidden="true">' + IC_LEVAR[x[0]]
          + "</svg><b>" + x[1] + "</b><small>" + x[2] + "</small></span>"; }).join("") + "</div>";
}

function pintaClima(id){
  const el = document.getElementById("clima-w");
  const p = D.pontos.find(function(x){ return x.id === id; }) || D.pontos[0];
  if (!el || !p || !p.hourly || !(p.hourly.time || []).length) return;
  climaId = p.id;
  const h = p.hourly, T = h.time, n = T.length;
  const v = function(k, i){ return h[k] ? h[k][i] : null; };
  const agora = new Date(Date.now() + TZ_REG[p.regiao] * 3600000).toISOString().slice(0, 16);
  let i0 = 0;
  for (let i = 0; i < n; i++) if (T[i] <= agora) i0 = i;
  const hr = function(i){ return parseInt(T[i].slice(11, 13), 10); };
  const ic = function(i){ const x = hr(i); return iconeDe(v("cloud_cover", i),
    v("precipitation_probability", i), v("precipitation", i), x < 6 || x >= 18); };
  const r = function(x){ return x === null || x === undefined ? "–" : Math.round(x); };
  const dia0 = T[i0].slice(0, 10);
  const porDia = {};
  T.forEach(function(t, i){
    const d = t.slice(0, 10);
    const o = porDia[d] || (porDia[d] = {min: 99, max: -99, pr: 0, nuv: [], mm: 0});
    const te = v("temperature_2m", i);
    if (te !== null){ o.min = Math.min(o.min, te); o.max = Math.max(o.max, te); }
    o.pr = Math.max(o.pr, v("precipitation_probability", i) || 0);
    o.mm += v("precipitation", i) || 0;
    if (hr(i) >= 9 && hr(i) <= 15) o.nuv.push(v("cloud_cover", i) || 0);
  });
  const hoje = porDia[dia0];
  const k0 = ic(i0);
  let html = '<div class="cw-top"><select id="clima-lugar" aria-label="Lugar">';
  ["go", "ca", "oahu", "bi"].forEach(function(reg){
    html += '<optgroup label="' + NOME_R[reg] + '">';
    D.pontos.filter(function(x){ return x.regiao === reg; }).forEach(function(x){
      html += '<option value="' + x.id + '"' + (x.id === p.id ? " selected" : "") + ">" + x.nome + "</option>";
    });
    html += "</optgroup>";
  });
  html += '</select><span>agora, ' + T[i0].slice(11, 16) + " local</span></div>";
  html += '<div class="cw-main">' + D.icones[k0] + '<span class="cw-temp">' + r(v("temperature_2m", i0))
       + '°</span><span class="cw-cond"><b>' + COND[k0] + "</b>"
       + "máx " + r(hoje.max) + "° · mín " + r(hoje.min) + "°<br>chuva " + r(v("precipitation_probability", i0))
       + "% · vento " + r(v("wind_speed_10m", i0)) + " nós</span></div>";
  html += oQueLevar(p, v, i0, n, hr);
  const cwAnt = el.querySelector(".cw-mais");
  const cwAberto = cwAnt ? cwAnt.open : window.innerWidth > 700;
  html += '<details class="cw-mais"' + (cwAberto ? " open" : "") + '><summary>Próximas horas e dias</summary>';
  html += '<div class="cw-horas">';
  for (let k = 0; k <= 8 && i0 + k < n; k++){
    const i = i0 + k, pr = v("precipitation_probability", i);
    html += '<div class="cw-h"><span>' + (k === 0 ? "Agora" : hr(i) + "h") + "</span>" + D.icones[ic(i)]
         + "<b>" + r(v("temperature_2m", i)) + '°</b><span class="pr">' + (pr >= 20 ? pr + "%" : "") + "</span></div>";
  }
  html += '</div><div class="cw-dias">';
  const dsem = Object.keys(porDia).filter(function(d){ return d >= dia0; }).slice(0, 6);
  /* a barra mostra onde a faixa do dia cai dentro da faixa da semana (17/12/2026) */
  let gMin = 99, gMax = -99;
  dsem.forEach(function(d){ gMin = Math.min(gMin, porDia[d].min); gMax = Math.max(gMax, porDia[d].max); });
  const gAmp = Math.max(1, gMax - gMin);
  dsem.forEach(function(d, j){
    const o = porDia[d];
    const bl = Math.round((o.min - gMin) / gAmp * 100), bw = Math.max(6, Math.round((o.max - o.min) / gAmp * 100));
    const nuv = o.nuv.length ? o.nuv.reduce(function(a, b){ return a + b; }, 0) / o.nuv.length : 0;
    const k = iconeDe(nuv, o.pr, o.mm >= 3 ? 1 : 0, false);
    html += '<div class="cw-d"><span>' + (j === 0 ? "Hoje" : rotuloDia(d)) + "</span>" + D.icones[k]
         + '<span class="pr">' + (o.pr >= 20 ? Math.round(o.pr) + "%" : "") + '</span><span class="cw-barra">'
         + r(o.min) + '°<i><b style="left:' + Math.min(bl, 100 - bw) + "%;width:" + bw + '%"></b></i>' + r(o.max) + "°</span></div>";
  });
  html += '</div><p class="cw-nota">Open-Meteo, de 3 em 3 horas. Escolha o lugar acima; os dias do roteiro '
       + "trocam o lugar sozinhos.</p></details>";
  el.innerHTML = html;
  const sel = document.getElementById("clima-lugar");
  if (sel) sel.addEventListener("change", function(){ pintaClima(sel.value); });
}

function hojeHST(){
  /* ?hoje=AAAA-MM-DD simula outro dia (teste do replanejamento) */
  const q = new URLSearchParams(location.search).get("hoje");
  if (q && /^\d{4}-\d{2}-\d{2}$/.test(q)) return q;
  if (typeof D !== "undefined" && D.sim_hoje) return D.sim_hoje;
  return new Date(Date.now() - 10 * 3600000).toISOString().slice(0, 10);
}
function pintaVulcaoAgora(k){
  const el = document.getElementById("vulcao-agora");
  if (!el) return;
  if (!k || (k.fase !== "fonte" && k.fase !== "precursor")){ el.hidden = true; return; }
  const esc = function(s){ const d = document.createElement("span"); d.textContent = s || ""; return d.innerHTML; };
  const hoje = hojeHST(), base = D.base_bi[hoje];
  const ep = k.episodio && k.episodio.n ? " (episódio " + k.episodio.n + ")" : "";
  let h = "<b>" + (k.fase === "fonte" ? "Kilauea em erupção agora" : "Kilauea: lava transbordando, a fonte pode vir em horas")
        + ep + "</b>";
  if (base) h += '<span class="plano">Mudar o roteiro de hoje. '
    + esc((D.plano_vulcao_dia || {})[hoje] || D.plano_vulcao[base]) + "</span>";
  else h += "<span>" + (hoje < "2026-12-28"
    ? "Vocês chegam à Big Island em 28/12. Se acontecer enquanto estiverem lá, o roteiro do dia muda aqui e o aviso vai para o Telegram."
    : "Fora dos dias de Big Island.") + "</span>";
  el.innerHTML = h;
  el.hidden = false;
}
const pintaKilaueaOriginal = pintaKilauea;
pintaKilauea = function(k){ pintaKilaueaOriginal(k); pintaVulcaoAgora(k); };

function hojeViagem(){
  if (typeof D !== "undefined" && D.sim_hoje) return D.sim_hoje;
  return hojeNaViagem(Date.now());
}
function pontoDoDia(dia){
  const l = (D.cidade_dia || {})[dia];
  if (!l) return D.dia_ponto[dia] || null;
  let p = l[0][1];
  const agora = D.sim_hoje ? Date.parse(D.sim_hoje + "T12:00:00-10:00") : Date.now();
  l.forEach(function(x){ if (x[0] && Date.parse(x[0]) <= agora) p = x[1]; });
  return p;
}
/* dias que ja passaram ficam ocultos; um botao mostra de novo */
function mostraPassados(sim){
  document.body.classList.toggle("ver-passados", !!sim);
  const b = document.getElementById("bt-passados");
  if (b) b.textContent = sim ? "Ocultar dias anteriores" : b.dataset.rot;
}
function marcaPassados(){
  /* em dia sem roteiro (18 e 19/12) hojeViagem() vem vazio: usar a data local para
     continuar ocultando o que ja passou */
  const agoraT = Date.now();
  const h = hojeViagem() || (agoraT >= INICIO && agoraT < FIM ? hojeLocal(agoraT) : "");
  let n = 0;
  document.querySelectorAll("article.dia").forEach(function(a){
    const p = !!h && a.dataset.dia < h;
    a.classList.toggle("passado", p);
    if (p) n++;
  });
  document.querySelectorAll("a.d").forEach(function(a){
    a.classList.toggle("passado", !!h && a.dataset.dia < h);
  });
  const b = document.getElementById("bt-passados");
  if (!b) return;
  b.hidden = n === 0;
  b.dataset.rot = "Mostrar dias anteriores (" + n + ")";
  if (!document.body.classList.contains("ver-passados")) b.textContent = b.dataset.rot;
}
function vaiAoDia(dia, suave){
  const c = document.getElementById("d-" + dia);
  if (!c) return;
  const nav = document.querySelector("nav.datas");
  const topo = c.getBoundingClientRect().top + window.pageYOffset - (nav ? nav.offsetHeight : 0) - 8;
  window.scrollTo({top: Math.max(0, topo), behavior: suave ? "smooth" : "auto"});
}
(function inicia2(){
  (function(){
    const inp = document.getElementById("g-saldo");
    if (!inp) return;
    try { const v = localStorage.getItem("g-saldo"); if (v) inp.value = v; } catch(e){}
    inp.addEventListener("input", calcFolga);
    document.getElementById("g-opc").addEventListener("change", calcFolga);
    calcFolga();
  })();
  document.querySelectorAll(".abas-top button").forEach(function(b){
    b.addEventListener("click", function(){ mostraAba(b.dataset.aba); });
  });
  document.querySelectorAll("a.d").forEach(function(b){
    b.addEventListener("click", function(){
      mostraAba("roteiro");
      vaiAoDia(b.dataset.dia, true);
      if (b.dataset.dia < hojeViagem()) mostraPassados(true);
      pintaClima(pontoDoDia(b.dataset.dia) || climaId);
    });
  });
  window.addEventListener("hashchange", function(){
    const d = diaDoEndereco();
    if (d){ mostraAba("roteiro"); vaiAoDia(d, true); }
  });
  marcaPassados();
  pintaClima(pontoDoDia(hojeViagem() || diaAtual) || "lax");
  document.addEventListener("visibilitychange", function(){
    if (document.visibilityState !== "visible") return;
    marcaPassados();
    const h = hojeViagem();
    if (h) pintaClima(pontoDoDia(h) || climaId);
  });
  pintaVulcaoAgora(D.kilauea);
  const d0 = diaDoEndereco() || hojeNaViagem(Date.now())
    || (Date.now() >= INICIO && Date.now() < FIM ? diaPadrao(Date.now()) : "");
  if (d0) setTimeout(function(){ vaiAoDia(d0, false); }, 50);
})();
"""

CSS += r"""
/* ---------- ficha ao tocar num evento (30/11/2026) ---------- */
[data-info]{cursor:pointer}
[data-info]:hover{background:color-mix(in srgb, var(--cartao) 90%, #2F6FD6)}
.it[data-info]::after,.ref[data-info]::after{content:"›";color:var(--tinta2);font-size:20px;margin-left:2px}
.it[data-info] .it-rota,.ref .it-rota{display:none}
ol.horas li.hp{display:flex;gap:8px;align-items:baseline;padding:6px 4px;border-radius:8px}
ol.horas li.hp .sig{margin-left:auto;color:var(--tinta2)}
#ficha{border:0;padding:0;margin:auto auto 0;width:100%;max-width:560px;max-height:88vh;border-radius:20px 20px 0 0;
background:var(--cartao,#fff);color:var(--tinta);box-shadow:0 -8px 30px rgba(0,0,0,.25);overflow:auto}
@media (min-width:700px){#ficha{margin:auto;border-radius:20px}}
#ficha::backdrop{background:rgba(10,15,25,.45)}
.fi-foto{position:relative;height:210px;background:#ddd}
.fi-foto img{width:100%;height:100%;object-fit:cover;display:block}
.fi-cred{position:absolute;right:8px;bottom:6px;font-size:11px;color:#fff;text-shadow:0 1px 3px #000}
.fi-x{position:sticky;top:8px;float:right;margin:8px 8px -44px 0;width:36px;height:36px;border-radius:50%;border:0;
background:rgba(0,0,0,.55);color:#fff;font-size:22px;line-height:1;cursor:pointer;z-index:2}
.fi-corpo{padding:16px 18px 22px}
.fi-k{margin:0;font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.05em}
.fi-t{margin:4px 0 2px;font-size:22px;line-height:1.2}
.fi-s{margin:0 0 8px;color:var(--tinta2);font-size:14px}
.fi-n{margin:8px 0;padding-left:18px;font-size:15px;line-height:1.45}.fi-n li{margin:5px 0}
.fi-mapa{margin:12px 0;border-radius:14px;overflow:hidden;border:1px solid var(--linha);height:220px}
.fi-mapa iframe{width:100%;height:100%;border:0}
.fi-bts{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.fi-bts a{flex:1 1 140px;text-align:center;padding:11px 12px;border-radius:12px;background:#2F6FD6;color:#fff;
text-decoration:none;font-weight:650;font-size:14px}
.fi-bts a.sec{background:transparent;color:#2F6FD6;border:1px solid #2F6FD6}
"""

JS += r"""
/* ---------- ficha ao tocar num evento ---------- */
(function(){
  const dlg = document.getElementById("ficha");
  if (!dlg || !dlg.showModal) return;
  const $ = function(c){ return dlg.querySelector(c); };
  document.querySelectorAll("img[data-w]").forEach(function(im){
    fetch("https://en.wikipedia.org/api/rest_v1/page/summary/"
        + encodeURIComponent(im.dataset.w.replace(/ /g, "_")))
      .then(function(r){ return r.ok ? r.json() : null; })
      .then(function(j){
        const t = j && j.thumbnail && j.thumbnail.source;
        if (!t) return;
        im.onload = function(){ im.hidden = false; };
        im.src = t.replace(/\/\d+px-/, "/960px-");
      }).catch(function(){});
  });
  const cacheFoto = {};
  function foto(w){
    const box = $(".fi-foto"), img = box.querySelector("img");
    box.hidden = true; img.removeAttribute("src");
    if (!w || w === "_") return;
    const pega = cacheFoto[w] || (cacheFoto[w] = fetch("https://en.wikipedia.org/api/rest_v1/page/summary/"
        + encodeURIComponent(w.replace(/ /g, "_")))
      .then(function(r){ return r.ok ? r.json() : null; })
      .then(function(j){
        const t = j && (j.originalimage || j.thumbnail);
        if (!t) return "";
        return (j.thumbnail && j.thumbnail.source || t.source).replace(/\/\d+px-/, "/960px-");
      }).catch(function(){ return ""; }));
    pega.then(function(src){
      if (!src || dlg.dataset.w !== w) return;
      img.onload = function(){ box.hidden = false; };
      img.onerror = function(){ box.hidden = true; };
      img.src = src;
    });
  }
  function fotoDireta(src){
    const box = $(".fi-foto"), img = box.querySelector("img");
    box.hidden = true;
    $(".fi-cred").textContent = /wikimedia/.test(src) ? "Foto: Wikimedia Commons" : "Imagem: site do lugar";
    img.onload = function(){ box.hidden = false; };
    img.onerror = function(){ box.hidden = true; };
    img.src = src;
  }
  function abre(d){
    $(".fi-cred").textContent = "Foto: Wikipedia";
    dlg.dataset.w = d.w || "";
    $(".fi-k").textContent = (d.k || "") + (d.h ? " · " + d.h : "");
    $(".fi-k").style.color = d.c || "var(--tinta2)";
    $(".fi-t").textContent = d.t || "";
    $(".fi-s").textContent = d.s || "";
    $(".fi-s").hidden = !d.s;
    const gr = $(".fi-graf");
    if (d.g === "curva" && window.desenhaCurva){ gr.innerHTML = desenhaCurva(); gr.hidden = false; ligaCurva(gr); }
    else { gr.hidden = true; gr.innerHTML = ""; }
    const ul = $(".fi-n"); ul.innerHTML = "";
    (d.n || []).forEach(function(x){ if (!x) return; const li = document.createElement("li"); li.textContent = x; ul.appendChild(li); });
    const mapa = $(".fi-mapa"), fr = mapa.querySelector("iframe"), bts = $(".fi-bts");
    bts.innerHTML = "";
    if (d.q){
      fr.src = "https://maps.google.com/maps?q=" + encodeURIComponent(d.q) + "&z=14&output=embed";
      mapa.hidden = false;
      bts.insertAdjacentHTML("beforeend",
        '<a target="_blank" rel="noopener" href="https://www.google.com/maps/dir/?api=1&destination='
        + encodeURIComponent(d.q) + '">Rota até lá</a>'
        + '<a class="sec" target="_blank" rel="noopener" href="https://www.google.com/maps/search/?api=1&query='
        + encodeURIComponent(d.q) + '">Abrir no Maps</a>');
    } else { mapa.hidden = true; fr.removeAttribute("src"); }
    if (d.v) bts.insertAdjacentHTML("afterbegin", '<a class="comp" target="_blank" rel="noopener" href="'
      + d.v + '">Abrir comprovante (PDF)</a>');
    (d.l || []).forEach(function(l){
      const a = document.createElement("a"); a.className = "sec"; a.target = "_blank"; a.rel = "noopener";
      a.href = l[1]; a.textContent = l[0]; bts.appendChild(a);
    });
    if (d.m){
      const b = document.createElement("a"); b.className = "sec"; b.href = "#";
      b.textContent = "Trocar por mercado: " + d.m.t + (d.m.p ? " (economia pequena)" : "");
      b.addEventListener("click", function(ev){ ev.preventDefault(); abre(d.m); });
      bts.appendChild(b);
    }
    if (d.f) fotoDireta(d.f); else foto(d.w);
    if (!dlg.open) dlg.showModal();
    dlg.scrollTop = 0;
  }
  document.addEventListener("click", function(ev){
    if (ev.target.closest("a, button, summary, input, select, label")) return;
    const el = ev.target.closest("[data-info]");
    if (!el || dlg.contains(el)) return;
    try { abre(JSON.parse(el.dataset.info)); } catch(e){}
  });
  document.addEventListener("keydown", function(ev){
    if (ev.key !== "Enter") return;
    const el = document.activeElement && document.activeElement.closest && document.activeElement.closest("[data-info]");
    if (el) { ev.preventDefault(); abre(JSON.parse(el.dataset.info)); }
  });
  $(".fi-x").addEventListener("click", function(){ dlg.close(); });
  dlg.addEventListener("click", function(ev){ if (ev.target === dlg) dlg.close(); });
  dlg.addEventListener("close", function(){ $(".fi-mapa iframe").removeAttribute("src"); });
})();
"""

CSS += r"""
.ref .it-menu{flex-basis:100%;font-size:13px;font-weight:650;color:#C2417A;text-decoration:none;margin-top:2px}
.ref .it-menu::after{content:" ›"}
"""

CSS += r"""
/* lista por dia da aba Gastos: grade de 2 colunas (outra regra a virava fileira) */
#aba-gastos ul.g-dias{display:grid;grid-template-columns:1fr 1fr;columns:auto;gap:0 8px}
#aba-gastos ul.g-dias li{min-width:0}
#aba-gastos{overflow-wrap:anywhere}
"""

CSS += r"""
.chip-snk{margin:8px 0 0;font-size:14px;padding:7px 11px;border-radius:10px;background:#E3F2FB;color:#0B3D5C;border-left:4px solid #1E88C8}
.mar-av{color:#1d1d1f;margin:8px 0;padding:8px 12px;border-radius:10px;font-size:14px;line-height:1.45;border-left:4px solid}
.mar-av .mar-q{display:block;font-size:12px;opacity:.75;margin-top:2px}
.mar-bom{background:#E8F6EE;border-color:#2E9E5B}
.mar-atencao{background:#FFF6E0;border-color:#D99A00}
.mar-ruim{background:#FDECEC;border-color:#D23B3B}
.chip-erup{margin:8px 0 0;font-size:13px;padding:6px 10px;border-radius:10px}
.chip-erup b{font-size:15px}
.ce-alta{background:#FDE2E4;color:#9B1C1C}.ce-media{background:#FFF1D6;color:#8A5A00}.ce-baixa{background:#EEF1F4;color:#4A5563}
"""

CSS += r"""
/* dias que ja passaram (30/11/2026) */
article.dia.passado{display:none !important}
body.ver-passados article.dia.passado{display:block !important;opacity:.75}
a.d.passado{opacity:.45}
.bt-passados{display:block;width:100%;margin:10px 0;padding:10px;border-radius:12px;border:1px dashed var(--linha);
background:transparent;color:var(--tinta2);font-size:14px;cursor:pointer}
.bt-passados[hidden]{display:none}
"""

CSS += r"""
.fi-bts a.comp{flex-basis:100%;background:#0E8F6E}
.it .tem-comp{font-size:11px;font-weight:700;color:#0E8F6E;border:1px solid #0E8F6E;border-radius:999px;padding:1px 7px;white-space:nowrap}
"""

CSS += r"""
.mala{margin:18px 0}.mala h2{font-size:20px;margin:0 0 4px}
.mala-l{list-style:none;margin:0;padding:0}
.mala-l li{border-top:1px solid var(--linha);display:block !important;padding:0 !important}
.mala-l label>span{min-width:0;flex:1 1 auto;overflow-wrap:anywhere}
.mala-l label b{white-space:normal !important}
.mala-l label{display:flex;gap:10px;align-items:flex-start;padding:9px 14px;cursor:pointer;font-size:14px}
.mala-l input{margin-top:3px;width:18px;height:18px;flex:0 0 18px}
.mala-l small{display:block;color:var(--tinta2);font-size:12px;font-weight:400}
.mala-l input:checked + span{opacity:.5;text-decoration:line-through}
.mala-cam{padding:0 14px 12px}
.mala-n{font-size:13px;color:var(--tinta2)}
.mala .g-cat li .g-i{padding:0}
"""

JS += r"""
/* bagagem: marcacao salva no aparelho */
(function(){
  const cx = document.querySelectorAll("#mala input[type=checkbox]");
  if (!cx.length) return;
  let salvo = {};
  try { salvo = JSON.parse(localStorage.getItem("mala") || "{}"); } catch(e){}
  function conta(){
    document.querySelectorAll("#mala .mala-n").forEach(function(b){
      const g = b.dataset.g, todos = document.querySelectorAll('#mala input[data-k^="' + g + ':"]');
      const ok = [].filter.call(todos, function(x){ return x.checked; }).length;
      b.textContent = ok + " de " + todos.length;
    });
  }
  cx.forEach(function(c){
    c.checked = !!salvo[c.dataset.k];
    c.addEventListener("change", function(){
      salvo[c.dataset.k] = c.checked;
      try { localStorage.setItem("mala", JSON.stringify(salvo)); } catch(e){}
      conta();
    });
  });
  conta();
})();
"""

CSS += r"""
.bt-mirante{display:block;margin:0 0 12px;padding:11px 12px;border-radius:12px;
background:#B42318;color:#fff;font-weight:650;font-size:14px;cursor:pointer}
.kf-n[data-info]{cursor:pointer;text-decoration:underline dotted}
.chip-erup[data-info] .sig{font-weight:600}
.mud[data-info]{cursor:pointer}
.cambio .iph:empty{display:none}
.cambio .iph{display:inline-flex;gap:6px;align-items:baseline;flex-wrap:wrap}
.cambio .iph a{color:inherit}
"""

# Revisao para celular (17/12/2026): hora a hora no alto, refeicoes e clima compactos.
CSS += r"""
details.dia-mais{margin:8px 0 0}
details.dia-mais>summary{display:flex;align-items:center;justify-content:space-between;min-height:44px;
font-size:15px;padding:0 14px;list-style:none;border:1px solid var(--linha);border-radius:12px;background:var(--cartao)}
details.dia-mais>summary::-webkit-details-marker{display:none}
details.dia-mais>summary::after{content:"›";font-size:20px;color:var(--tinta2);transform:rotate(90deg);transition:transform .15s}
details.dia-mais[open]>summary::after{transform:rotate(-90deg)}
details.dia-mais[open]{padding:0 14px 12px}
details.dia-mais[open]>summary{border:0;padding:0;background:transparent}
details.horas-d>summary{color:var(--tinta);font-weight:700}
details.horas-d .dia-cab2{margin:0 0 6px;font-size:14px;color:var(--tinta2)}
details.horas-d ol.trechos li{padding:8px 4px;border-radius:8px;font-size:15px;line-height:1.4}
details.horas-d ol.trechos .como,details.horas-d ol.trechos .dur{font-size:13.5px}
details.horas-d h4{margin:10px 0 4px;font-size:13px;text-transform:uppercase;letter-spacing:.04em;color:var(--tinta2)}
details.horas-d ul.obs{margin:0;padding-left:18px;font-size:14px;line-height:1.45}
details.horas-d ul.obs li{margin:4px 0}
.busca{margin:12px 0 0}
#busca-q{width:100%;box-sizing:border-box;min-height:44px;padding:0 14px;border:1px solid var(--linha);
border-radius:12px;background:var(--cartao);color:var(--tinta);font:inherit;font-size:16px}
#busca-r{list-style:none;margin:6px 0 0;padding:0;border:1px solid var(--linha);border-radius:12px;
background:var(--cartao);max-height:60vh;overflow:auto}
#busca-r[hidden]{display:none}
#busca-r li{display:flex;gap:10px;padding:10px 12px;border-top:1px solid var(--linha);cursor:pointer;font-size:14.5px;line-height:1.35}
#busca-r li:first-child{border-top:0}
#busca-r .bd{flex:0 0 44px;font-weight:700;color:var(--acento);font-variant-numeric:tabular-nums}
#busca-r b{color:var(--azul);font-variant-numeric:tabular-nums}
#busca-r small{display:block;color:var(--tinta2);font-size:12.5px}
#busca-r .vz{cursor:default;color:var(--tinta2)}
.sel.s-troca{background:transparent;border:1px dashed var(--tinta2);color:var(--tinta2)}
a.d.vendo:not([aria-current]){outline:2px solid var(--acento);outline-offset:-2px;border-radius:12px}
details.cw-mais>summary{display:flex;align-items:center;min-height:44px;font-size:14px;font-weight:600;
color:var(--acento);cursor:pointer;border-top:1px solid var(--linha)}
details.cw-mais[open] .cw-horas{border-top:0}
.t-linha>div{min-width:0}
@media (max-width:560px){
  .comer .ref-n,.comer .ref-res,.comer .it-menu{display:none}
  .ref-q{flex-basis:62px}
  .topo2 h1{font-size:19px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .t-sup{display:none}
  .t-datas{font-size:12.5px;margin-bottom:6px}
  .cw-main svg{width:60px;height:60px}
  .cw-temp{font-size:42px}
  .clima-w{padding:12px 14px}
}
"""

CSS += r"""
.aviso-top{margin:12px 0;padding:14px 16px;border-radius:16px;background:#FFF1D6;border:2px solid #E0A100;color:#4A3500}
.aviso-top[hidden]{display:none}
.aviso-top b{display:block;font-size:17px;margin-bottom:4px}
.aviso-top .quando{display:inline-block;font-weight:700;color:#9B1C1C;margin-bottom:4px}
.aviso-top a{display:inline-block;margin-top:10px;padding:10px 14px;border-radius:12px;background:#E0A100;color:#fff;
font-weight:700;text-decoration:none}
"""

JS += r"""
/* avisos em destaque, cada um na sua janela de tempo */
function pintaAvisos(){
  const el = document.getElementById("aviso-top");
  if (!el || !D.avisos) return;
  const agora = window.AGORA_SIM ? Date.parse(window.AGORA_SIM) : Date.now();
  const at = D.avisos.filter(function(a){ return agora >= Date.parse(a.de) && agora < Date.parse(a.ate); });
  if (!at.length){ el.hidden = true; return; }
  el.innerHTML = at.map(function(a){
    const h = Date.parse(a.hora), falta = h - agora;
    const hst = new Date(agora - 10 * 3600e3).toISOString().slice(0, 10);
    const hoje = hst === new Date(h - 10 * 3600e3).toISOString().slice(0, 10);
    let q;
    if (falta <= 0) q = "Abriu agora: comprar já";
    else if (falta < 3 * 3600e3) q = "Faltam " + Math.floor(falta / 3600e3) + "h" + String(Math.floor(falta % 3600e3 / 60e3)).padStart(2, "0");
    else q = (hoje ? "Hoje" : "Amanhã") + " às 7h, hora do Havaí";
    return '<span class="quando">' + q + "</span><b>" + a.titulo + "</b><span>" + a.texto
      + '</span><br><a href="' + a.link + '" target="_blank" rel="noopener">' + a.rotulo + "</a>";
  }).join("<hr>");
  el.hidden = false;
}
pintaAvisos();
setInterval(pintaAvisos, 60000);
document.addEventListener("visibilitychange", function(){ if (document.visibilityState === "visible") pintaAvisos(); });
"""

CSS += r"""
.prot-c{padding:4px 14px 14px;font-size:14px;line-height:1.45}
.prot-c p{margin:6px 0}
.prot-p{background:#E6F4EA;border-radius:12px;padding:10px 12px}
.prot-p b{display:block;font-size:16px}.prot-p small{display:block;color:var(--tinta2);font-size:13px;margin-top:3px}
.prot-h{font-weight:700;margin-top:12px !important;font-size:13px;text-transform:uppercase;letter-spacing:.03em;color:var(--tinta2)}
.prot-l{margin:4px 0;padding-left:18px}.prot-l li{margin:3px 0}
.prot-q{font-style:italic;font-size:15px}
"""

CSS += r"""
.g-cat .prot-l li{display:list-item;padding:0;border:0;font-size:14px;gap:0}
"""

CSS += r"""
.g-cat .prot-l b{white-space:normal}
.g-cat ul.prot-l{list-style:disc;padding-left:18px}
"""

CSS += r"""
/* grafico da chance de erupcao (30/11/2026) */
.fi-graf{margin:10px 0 4px}.fi-graf[hidden]{display:none}
svg.curva{width:100%;height:auto;display:block;touch-action:pan-y;--cv:#B42318}
:root[data-tema="escuro"] svg.curva{--cv:#F04438}
@media (prefers-color-scheme:dark){:root:not([data-tema="claro"]) svg.curva{--cv:#F04438}}
.cv-linha{fill:none;stroke:var(--cv);stroke-width:3.5;stroke-linejoin:round;stroke-linecap:round}
.cv-pt,.cv-hp{fill:var(--cv);stroke:var(--cartao,#fff);stroke-width:3}
.cv-bi{fill:var(--tinta2,#667);opacity:.12}
.cv-grid{stroke:var(--linha,#ddd);stroke-width:1}
.cv-ax{font-size:19px;fill:var(--tinta2,#667)}
.cv-lbl{font-size:19px;fill:var(--tinta2,#667);font-weight:600}
.cv-val{font-size:21px;fill:var(--tinta,#222);font-weight:700}
.cv-cross{stroke:var(--tinta2,#667);stroke-width:1.5;stroke-dasharray:4 4}
.cv-tip{font-size:13px;color:var(--tinta2);margin:4px 0 0;min-height:18px}
.kf-ch[data-info],.kf-ep[data-info]{cursor:pointer;text-decoration:underline dotted}
.bt-curva{display:block;margin:0 0 8px;padding:11px 12px;border-radius:12px;border:1.5px solid #B42318;
color:#B42318;font-weight:650;font-size:14px;cursor:pointer}
"""

# Tema escuro para os blocos que tinham cor clara fixa (gastos, avisos, selos).
_ESCURO = [
    ("", "color-scheme:dark"),
    (".g-folga", "background:#16281F;border-color:#2C4A3A"),
    (".g-folga input[type=number]", "background:#0E1820;color:var(--tinta)"),
    (".g-res.ok b", "color:#7FD6A0"), (".g-res.at b", "color:#F2BE6A"), (".g-res.ru b", "color:#EE8672"),
    (".g-din", "background:#2A2213;border-color:#5A4720"),
    (".g-din h3", "color:#F2BE6A"), (".g-din li", "border-top-color:#5A4720"),
    (".prot-p", "background:#16281F"),
    (".aviso-top", "background:#2E2408;border-color:#B98500;color:#F6E3B4"),
    (".kf-on,.s-res,.ce-alta", "background:#4A1D1F;color:#FFB4AB"),
    (".kf-pre,.s-bom,.ce-media", "background:#45340D;color:#F2BE6A"),
    (".kf-off,.ce-baixa", "background:#26333D;color:#C3CCD3"),
    (".s-plano", "background:#173A27;color:#8FDDAE"),
    (".opc-f,.fi-foto", "background:#26333D"),
]


def _css_escuro(raiz):
    return "".join(",".join((raiz + " " + s).strip() for s in sel.split(",")) + "{" + d + "}"
                   for sel, d in _ESCURO)


CSS += ("\n" + _css_escuro(':root[data-tema="escuro"]')
        + "\n@media (prefers-color-scheme:dark){" + _css_escuro(':root:not([data-tema="claro"])') + "}\n")

CSS += r"""
.cv-tilt{margin:12px 0 0}.cv-tilt img{width:100%;height:auto;display:block;border:1px solid var(--linha);border-radius:10px;background:#fff}
.cv-tilt figcaption{font-size:12px;color:var(--tinta2);margin-top:4px}
"""
