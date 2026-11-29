// Local SVG Gift Illustrations & Tactical UI Vector Icon Library (zero raw Unicode emojis)

import { ASSET_VER } from './catalog.js';

export const GIFT_ICON_PATHS = {
  rose: `./assets/icons/gift_rose.svg${ASSET_VER}`,
  ice_cream: `./assets/icons/gift_ice_cream.svg${ASSET_VER}`,
  finger_heart: `./assets/icons/gift_finger_heart.svg${ASSET_VER}`,
  gg_troll: `./assets/icons/gift_gg_troll.svg${ASSET_VER}`,
  doughnut: `./assets/icons/gift_doughnut.svg${ASSET_VER}`,
  cap_horde: `./assets/icons/gift_cap_horde.svg${ASSET_VER}`,
  corgi_supply: `./assets/icons/gift_corgi_supply.svg${ASSET_VER}`,
  storm_curse: `./assets/icons/gift_storm_curse.svg${ASSET_VER}`,
  sentry_turret: `./assets/icons/gift_sentry_turret.svg${ASSET_VER}`,
  bio_mortar: `./assets/icons/gift_bio_mortar.svg${ASSET_VER}`,
  money_gun: `./assets/icons/gift_money_gun.svg${ASSET_VER}`,
  galaxy_boss: `./assets/icons/gift_galaxy_boss.svg${ASSET_VER}`,
  orbital_laser: `./assets/icons/gift_orbital_laser.svg${ASSET_VER}`,
};

export function escapeHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

export function giftIconImg(giftId, sizePx = 28, cls = '') {
  const src = GIFT_ICON_PATHS[giftId] || GIFT_ICON_PATHS.rose;
  const classAttr = cls ? `gift-svg ${cls}` : 'gift-svg';
  return `<img class="${classAttr}" src="${src}" alt="${escapeHtml(giftId)}" width="${sizePx}" height="${sizePx}" draggable="false" />`;
}

export const UI_ICONS = {
  gift: '<path d="M20 12v9a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1v-9" fill="#334155" stroke="#f43f5e" stroke-width="1.8"/><rect x="3" y="8" width="18" height="4" rx="1" fill="#f43f5e"/><path d="M12 8v14" stroke="#facc15" stroke-width="2.2"/><path d="M12 8c-2.5 0-4.5-1.5-4.5-3.2C7.5 3.3 9 2.5 10.4 3.4 11.4 4 12 6 12 8Zm0 0c2.5 0 4.5-1.5 4.5-3.2C16.5 3.3 15 2.5 13.6 3.4 12.6 4 12 6 12 8Z" fill="#facc15"/>',
  dice: '<rect x="3" y="3" width="18" height="18" rx="4" fill="#1e293b" stroke="#38bdf8" stroke-width="1.8"/><circle cx="8.5" cy="8.5" r="1.4" fill="#e2e8f0"/><circle cx="15.5" cy="8.5" r="1.4" fill="#e2e8f0"/><circle cx="12" cy="12" r="1.4" fill="#38bdf8"/><circle cx="8.5" cy="15.5" r="1.4" fill="#e2e8f0"/><circle cx="15.5" cy="15.5" r="1.4" fill="#e2e8f0"/>',
  shield: '<path d="M12 2.5 4.5 5.8v5.9c0 4.9 3.2 9.4 7.5 10.8 4.3-1.4 7.5-5.9 7.5-10.8V5.8L12 2.5Z" fill="#16a34a" stroke="#bbf7d0" stroke-width="1.6" stroke-linejoin="round"/><path d="M9 12l2.1 2.1L15.4 9.8" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>',
  skull: '<path d="M12 3a8 8 0 0 0-8 8c0 2.9 1.5 5.1 3.5 6.4V20a1 1 0 0 0 1 1h7a1 1 0 0 0 1-1v-2.6c2-1.3 3.5-3.5 3.5-6.4a8 8 0 0 0-8-8Z" fill="#991b1b" stroke="#fecaca" stroke-width="1.5"/><circle cx="9" cy="11.5" r="1.8" fill="#fef2f2"/><circle cx="15" cy="11.5" r="1.8" fill="#fef2f2"/><path d="M10.5 17.5v2M13.5 17.5v2" stroke="#fecaca" stroke-width="1.5" stroke-linecap="round"/>',
  chat: '<path d="M4 5a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H8l-4 4V5Z" fill="#0284c7" stroke="#bae6fd" stroke-width="1.6" stroke-linejoin="round"/><path d="M8 8.5h8M8 12h5" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/>',
  heart: '<path d="M12 20.5s-7.5-4.7-9.2-9.5C1.5 7.4 4.1 4 7.6 4c2 0 3.6 1 4.4 2.4C12.8 5 14.4 4 16.4 4c3.5 0 6.1 3.4 4.8 7-1.7 4.8-9.2 9.5-9.2 9.5Z" fill="#f43f5e" stroke="#fecdd3" stroke-width="1.4"/>',
  flame: '<path d="M12.6 2.6c.4 3.4-2.1 5.2-3.4 6.8-.9-1.1-1.3-2.4-1.1-3.6C5.5 7.6 4 10.6 4 13.7A8 8 0 0 0 12 21.5a8 8 0 0 0 8-7.8c0-4.7-3.4-8.4-7.4-11.1Z" fill="#f97316" stroke="#fde047" stroke-width="1.4"/><path d="M12 20.2a3.6 3.6 0 0 1-3.6-3.6c0-2 1.8-3.4 3.2-5 1.3 1.4 3.4 3 3.4 5a3.6 3.6 0 0 1-3 3.6Z" fill="#fef08a"/>',
  fortress: '<path d="M4 21V9h3v3h3V9h4v3h3V9h3v12H4Z" fill="#334155" stroke="#94a3b8" stroke-width="1.5" stroke-linejoin="round"/><path d="M4 9V5h3v2h3V5h4v2h3V5h3v4" fill="#475569" stroke="#cbd5e1" stroke-width="1.4"/><path d="M9.5 21v-5.5a2.5 2.5 0 0 1 5 0V21" fill="#0f172a" stroke="#38bdf8" stroke-width="1.4"/>',
  missile: '<path d="M19.5 4.5c-4.5.3-8.3 2.5-11 5.2L5 10l-.8 3.2 2.8 1 2.8 2.8 1 2.8L14 19l.3-3.5c2.7-2.7 4.9-6.5 5.2-11Z" fill="#f59e0b" stroke="#fef08a" stroke-width="1.5" stroke-linejoin="round"/><circle cx="14" cy="10" r="1.6" fill="#ef4444"/><path d="M4.2 19.8 7 17" stroke="#ff5400" stroke-width="2.2" stroke-linecap="round"/>',
  boss: '<path d="M12 3c-4.8 0-8 3.4-8 8.2 0 3.2 1.8 5.4 4.2 6.6L9 21h6l.8-3.2c2.4-1.2 4.2-3.4 4.2-6.6C20 6.4 16.8 3 12 3Z" fill="#b91c1c" stroke="#fca5a5" stroke-width="1.5"/><path d="M6.5 5.5 4 3m13.5 2.5L20 3" stroke="#fca5a5" stroke-width="2" stroke-linecap="round"/><circle cx="9.2" cy="11.5" r="1.6" fill="#fef08a"/><circle cx="14.8" cy="11.5" r="1.6" fill="#fef08a"/>',
  crown: '<path d="M3 18h18l-1.5-9.5-4.5 4.2L12 5.5 9 12.7 4.5 8.5 3 18Z" fill="#facc15" stroke="#854d0e" stroke-width="1.5" stroke-linejoin="round"/><rect x="3.5" y="18.5" width="17" height="2.5" rx="1" fill="#eab308"/>',
  star: '<path d="M12 2.5 14.9 8.6l6.7.9-4.9 4.7 1.2 6.7-5.9-3.2-5.9 3.2 1.2-6.7-4.9-4.7 6.7-.9L12 2.5Z" fill="#facc15" stroke="#a16207" stroke-width="1.4" stroke-linejoin="round"/>',
  coin: '<circle cx="12" cy="12" r="9.5" fill="#facc15" stroke="#92400e" stroke-width="1.6"/><circle cx="12" cy="12" r="6.4" fill="none" stroke="#fef08a" stroke-width="1.4"/><path d="M12 8.2v7.6M10.2 10.2h3.6" stroke="#854d0e" stroke-width="1.7" stroke-linecap="round"/>',
  biohazard: '<circle cx="12" cy="12" r="9.5" fill="#1a2e05" stroke="#84cc16" stroke-width="1.6"/><circle cx="12" cy="12" r="2.1" fill="#bef264"/><path d="M12 5.2a3.8 3.8 0 0 1 3.3 1.9M6.2 15.2a3.8 3.8 0 0 1 .4-3.7M17.8 15.2a3.8 3.8 0 0 0-.4-3.7" stroke="#a3e635" stroke-width="2.2" stroke-linecap="round"/>',
  warning: '<path d="M12 3 2.5 19.5a1 1 0 0 0 .9 1.5h17.2a1 1 0 0 0 .9-1.5L12 3Z" fill="#f59e0b" stroke="#fef3c7" stroke-width="1.5" stroke-linejoin="round"/><path d="M12 9.5v4.8" stroke="#1e293b" stroke-width="2.2" stroke-linecap="round"/><circle cx="12" cy="17.2" r="1.2" fill="#1e293b"/>',
  trophy: '<path d="M7 4h10v5a5 5 0 0 1-10 0V4Z" fill="#facc15" stroke="#854d0e" stroke-width="1.5"/><path d="M7 6H4a2 2 0 0 0 0 4h3m10-4h3a2 2 0 0 1 0 4h-3M12 14v4m-4 3h8" stroke="#facc15" stroke-width="1.8" stroke-linecap="round"/>',
  target: '<circle cx="12" cy="12" r="8.5" fill="none" stroke="#38bdf8" stroke-width="1.8"/><circle cx="12" cy="12" r="4.5" fill="none" stroke="#7dd3fc" stroke-width="1.5"/><circle cx="12" cy="12" r="1.6" fill="#f43f5e"/><path d="M12 1.8v2.4M12 19.8v2.4M1.8 12h2.4M19.8 12h2.4" stroke="#38bdf8" stroke-width="1.8" stroke-linecap="round"/>',
  sliders: '<path d="M4 7h16M4 12h16M4 17h16" stroke="#64748b" stroke-width="1.8" stroke-linecap="round"/><circle cx="9" cy="7" r="2.2" fill="#38bdf8"/><circle cx="15" cy="12" r="2.2" fill="#22c55e"/><circle cx="10" cy="17" r="2.2" fill="#facc15"/>',
  bot: '<rect x="5" y="7" width="14" height="12" rx="3" fill="#0f172a" stroke="#38bdf8" stroke-width="1.7"/><path d="M12 3v4" stroke="#38bdf8" stroke-width="1.8" stroke-linecap="round"/><circle cx="9.2" cy="12.5" r="1.5" fill="#67e8f9"/><circle cx="14.8" cy="12.5" r="1.5" fill="#67e8f9"/><path d="M9.5 16h5" stroke="#94a3b8" stroke-width="1.6" stroke-linecap="round"/>',
  clapper: '<rect x="3" y="8" width="18" height="12" rx="2" fill="#1e293b" stroke="#f59e0b" stroke-width="1.6"/><path d="M3 8l18-3v4H3V8Z" fill="#f59e0b"/><path d="M7 5l2 4m4-4.5 2 4.5" stroke="#0f172a" stroke-width="1.6"/>',
  chart: '<rect x="4" y="12" width="3.5" height="8" rx="1" fill="#38bdf8"/><rect x="10.2" y="8" width="3.5" height="12" rx="1" fill="#4ade80"/><rect x="16.5" y="4" width="3.5" height="16" rx="1" fill="#facc15"/>',
  camera: '<rect x="2.5" y="6.5" width="14" height="11" rx="2" fill="#1e293b" stroke="#38bdf8" stroke-width="1.6"/><path d="M16.5 10l5-2.5v9l-5-2.5v-4Z" fill="#38bdf8"/>',
  diagCam: '<polygon points="12,3 20.5,7.8 20.5,16.2 12,21 3.5,16.2 3.5,7.8" fill="#1e293b" stroke="#94a3b8" stroke-width="1.6"/><path d="M12 12v9M12 12l8.5-4.2M12 12L3.5 7.8" stroke="#38bdf8" stroke-width="1.4"/>',
  wideCam: '<rect x="2.5" y="5" width="19" height="14" rx="2" fill="#0f172a" stroke="#94a3b8" stroke-width="1.6"/><path d="M6.5 9 4 12l2.5 3M17.5 9 20 12l-2.5 3" stroke="#38bdf8" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" fill="none"/>',
  topCam: '<circle cx="12" cy="12" r="8.5" fill="none" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="3 2"/><circle cx="12" cy="12" r="3.5" fill="#38bdf8"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3" stroke="#38bdf8" stroke-width="1.6" stroke-linecap="round"/>',
  zoom: '<circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="#38bdf8" stroke-width="2"/><path d="M15.5 15.5 21 21" stroke="#38bdf8" stroke-width="2.2" stroke-linecap="round"/>',
  pause: '<rect x="6" y="5" width="4" height="14" rx="1" fill="#e2e8f0"/><rect x="14" y="5" width="4" height="14" rx="1" fill="#e2e8f0"/>',
  play: '<polygon points="7,4.5 19.5,12 7,19.5" fill="#4ade80"/>',
  refresh: '<path d="M19.5 12a7.5 7.5 0 1 1-2.2-5.3L20 4v5.5h-5.5l2.1-2.1" fill="none" stroke="#bae6fd" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
  tv: '<rect x="3" y="6" width="18" height="12" rx="2.5" fill="#0f172a" stroke="#4ade80" stroke-width="1.7"/><path d="M8.5 21h7M9 3l3 3 3-3" stroke="#4ade80" stroke-width="1.6" stroke-linecap="round"/>',
  link: '<path d="M10 14a4.2 4.2 0 0 1 0-6l2-2a4.2 4.2 0 0 1 6 6l-1 1M14 10a4.2 4.2 0 0 1 0 6l-2 2a4.2 4.2 0 0 1-6-6l1-1" fill="none" stroke="#38bdf8" stroke-width="2" stroke-linecap="round"/>',
  medkit: '<rect x="3" y="6" width="18" height="14" rx="2.5" fill="#16a34a" stroke="#bbf7d0" stroke-width="1.5"/><path d="M9 6V4h6v2M12 10v6M9 13h6" stroke="#fff" stroke-width="2" stroke-linecap="round"/>',
  hourglass: '<path d="M6.5 3.5h11M6.5 20.5h11M8 3.5c0 4.5 4 5.5 4 8.5s-4 4-4 8.5m8-17c0 4.5-4 5.5-4 8.5s4 4 4 8.5" fill="none" stroke="#facc15" stroke-width="1.8" stroke-linecap="round"/>',
  bolt: '<polygon points="13.5,2.5 5.5,13 11.5,13 10.5,21.5 18.5,11 12.5,11" fill="#38bdf8" stroke="#f0f9ff" stroke-width="1.2" stroke-linejoin="round"/>',
  cross: '<circle cx="12" cy="12" r="9.5" fill="#dc2626"/><path d="M8.5 8.5l7 7M15.5 8.5l-7 7" stroke="#fff" stroke-width="2.2" stroke-linecap="round"/>',
  upArrow: '<path d="M12 4 5 11.5h4.5V20h5v-8.5H19L12 4Z" fill="#4ade80" stroke="#052e16" stroke-width="1.3" stroke-linejoin="round"/>',
  storm: '<path d="M6.5 16H17.5a3.5 3.5 0 0 0 .5-7A5.5 5.5 0 0 0 7.2 7.8 4.2 4.2 0 0 0 6.5 16Z" fill="#475569" stroke="#cbd5e1" stroke-width="1.4"/><polygon points="12.5,14 9.5,18.5 12,18.5 11,22 15,17 12.5,17" fill="#facc15"/>',
};

export function uiIconSvg(name, sizePx = 14, cls = '') {
  const body = UI_ICONS[name] || UI_ICONS.target;
  const classAttr = cls ? `ui-svg ${cls}` : 'ui-svg';
  return `<svg class="${classAttr}" viewBox="0 0 24 24" width="${sizePx}" height="${sizePx}" aria-hidden="true">${body}</svg>`;
}
